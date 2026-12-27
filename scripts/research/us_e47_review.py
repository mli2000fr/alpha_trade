"""Paired inference, allocation effects and E47 decision."""

import json
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.us_e7_report import bootstrap
from scripts.research.us_e47_essoufflement import ARMS, DOC, OUT, e
from scripts.research.us_e47_replay import prior, verify

BENCH = ("E44", "switch")


def comparisons(runs, nav):
    p = runs.pivot(index=["period", "start", "end_date", "bp"], columns="arm", values=["initial", "end", "ret"])
    if p.isna().any().any() or set(p.initial) != set(ARMS) or not p.initial.nunique(axis=1).eq(1).all():
        raise ValueError("Invalid paired starts")
    result = p.ret.copy()
    rows = []
    for arm in [a for a in ARMS if a != "E47"]:
        diff = p.end.E47 - p.end[arm]
        result[f"delta_{arm}"] = diff
        result[f"points_{arm}"] = 100 * (p.ret.E47 - p.ret[arm])
        for (window, bp), g in diff.groupby(level=["period", "bp"]):
            if window.startswith("q"):
                wins = (g > 0.01).sum()
                losses = (g < -0.01).sum()
                rows.append(
                    [
                        window,
                        bp,
                        arm,
                        len(g),
                        wins,
                        len(g) - wins - losses,
                        losses,
                        result.loc[g.index, f"points_{arm}"].median(),
                    ]
                )
    counts = pd.DataFrame(rows, columns=["period", "bp", "control", "n", "wins", "ties", "losses", "median_points"])
    samples = []
    for bp in prior.FEES:
        curve = nav[[f"main_{arm}_{bp}" for arm in ["E47", *BENCH]]].dropna(how="all")
        if len(curve) != 940 or curve.isna().any().any():
            raise ValueError("Missing daily value")
        ret = curve.pct_change(fill_method=None).iloc[1:]
        gap = pd.DataFrame({arm: ret[f"main_E47_{bp}"] - ret[f"main_{arm}_{bp}"] for arm in BENCH})
        samples.extend(bootstrap(gap, b).assign(bp=bp) for b in (10, 20, 40))
    return result.reset_index(), counts, pd.concat(samples, ignore_index=True).rename(columns={"arm": "control"})


def decision(runs, counts, stats):
    x = runs[~runs.period.str.startswith("q")].set_index(["period", "bp", "arm"], verify_integrity=True)
    checks = {}
    for bp in prior.FEES:
        r = x.loc[("main", bp, "E47")]
        for arm in BENCH:
            checks[f"capital_{bp}_{arm}"] = r.end > x.at[("main", bp, arm), "end"]
        checks[f"risk_{bp}"] = r.intraday_dd >= x.at[("main", bp, "E42"), "intraday_dd"] - 1e-12
        checks[f"winter_{bp}"] = x.at[("winter", bp, "E47"), "ret"] >= x.at[("winter", bp, "E44"), "ret"] - 0.005
        for period in ["rebound60", "cycle"]:
            checks[f"{period}_{bp}"] = x.at[(period, bp, "E47"), "ret"] > x.at[(period, bp, "E44"), "ret"]
    checks["winners"] = x.at[("main", 8, "E47"), "winner_share"] >= 0.95
    for arm in BENCH:
        row = counts.query("period=='q4' and bp==8 and control==@arm")
        checks[f"majority_{arm}"] = row.wins.item() > row.n.item() / 2
        checks[f"bootstrap_{arm}"] = stats.query("block==20 and bp==8 and control==@arm").passed.item()
    return {k: bool(v) for k, v in checks.items()}


def audit(runs, orders, z):
    """Report unfilled and unsold proposals separately. Outcomes never enter allocation."""
    rows = []
    cols = [
        "date",
        "entry",
        "symbol",
        "E44",
        "E47",
        "ret3",
        "eligible46",
        "phase",
        "fraction47",
        "last_return",
        "prior3",
    ]
    severe = z[z.date.ge(str(e.START.date())) & z.state.eq(2)]
    for bp in prior.FEES:
        x = severe[cols].set_index(["entry", "symbol"], verify_integrity=True)
        for arm in ("E44", "E47"):
            events = orders.query("period=='main' and bp==@bp and arm==@arm")
            row = runs.query("period=='main' and bp==@bp and arm==@arm").iloc[0]
            book = prior.lots(events, row)
            x = x.join(book[["qty", "price", "pnl", "big"]].add_suffix("_" + arm), validate="1:1")
        x["status"] = np.select([x.qty_E44.isna(), x.pnl_E44.isna()], ["unfilled", "open"], default="closed")
        x["net"] = x.pnl_E44 / (x.price_E44 * x.qty_E44)
        x["restored"] = x.E47.gt(x.E44)
        x["direct"] = x.pnl_E44 * (x.E47 / x.E44 - 1)
        x["difference"] = x.pnl_E47 - x.pnl_E44
        rows.append(x.assign(bp=bp))
    return pd.concat(rows).reset_index()


def phase_summary(severe):
    rows = []
    for (bp, phase), g in severe[severe.eligible46].groupby(["bp", "phase"]):
        closed = g[g.status.eq("closed")]
        if not closed.pnl_E47.notna().all():
            raise ValueError("Missing paired close")
        rows.append(
            {
                "bp": bp,
                "phase": phase,
                "signals": g.date.nunique(),
                "proposals": len(g),
                "unfilled": g.status.eq("unfilled").sum(),
                "open": g.status.eq("open").sum(),
                "closed": len(closed),
                "losses": closed.net.lt(0).sum(),
                "large": closed.net.ge(0.15).sum(),
                "extra_profit": closed.pnl_E47.clip(lower=0).sum() - closed.pnl_E44.clip(lower=0).sum(),
                "extra_loss": closed.pnl_E44.clip(upper=0).sum() - closed.pnl_E47.clip(upper=0).sum(),
                "net_difference": closed.difference.sum(),
                "proportional": closed.direct.sum(),
                "median": closed.net.median(),
            }
        )
    return pd.DataFrame(rows)


def review():
    verify()
    runs = pd.read_csv(DOC / "accounts.csv")
    nav = pd.read_csv(OUT / "equity.csv", index_col=0, parse_dates=True)
    for r in runs[~runs.period.str.startswith("q")].itertuples():
        curve = nav[f"{r.period}_{r.arm}_{r.bp}"].dropna()
        if (
            len(curve) != r.sessions + 1
            or curve.index[0] != pd.Timestamp(r.start)
            or curve.index[-1] != pd.Timestamp(r.end_date)
        ):
            raise ValueError("Invalid dates")
        np.testing.assert_allclose(
            [r.initial, r.end, r.close_dd], [curve.iloc[0], curve.iloc[-1], (curve / curve.cummax() - 1).min()]
        )
    windows, counts, stats = comparisons(runs, nav)
    windows.to_csv(DOC / "windows.csv", index=False)
    counts.to_csv(DOC / "stability.csv", index=False)
    stats.to_csv(DOC / "tests.csv", index=False)
    z = pd.read_csv(DOC / "proposals.csv")
    orders = pd.read_csv(OUT / "orders.csv")
    severe = audit(runs, orders, z)
    severe.to_csv(DOC / "severe.csv", index=False)
    severe[severe.restored].to_csv(DOC / "trades.csv", index=False)
    phase_summary(severe).to_csv(DOC / "phases.csv", index=False)
    checks = decision(runs, counts, stats)
    rows = []
    for bp, g in pd.read_csv(DOC / "controls.csv").groupby("bp"):
        random = g[g["mode"].eq("random")]
        omit = g[g["mode"].eq("omit")]
        assert len(random) == random["item"].nunique() == 99
        r = runs.query("period=='main' and bp==@bp").set_index("arm")
        rows.append(
            [
                bp,
                random.end.median(),
                random.end.ge(r.at["E47", "end"]).sum(),
                random.changed.median(),
                len(omit),
                omit.end.gt(r.at["E44", "end"]).sum(),
                omit.end.min(),
                omit.end.max(),
            ]
        )
    pd.DataFrame(rows, columns=["bp", "median", "above", "median_adjusted", "omissions", "ahead", "min", "max"]).to_csv(
        DOC / "sensitivity.csv", index=False
    )
    return nav, checks


def main():
    from scripts.research.us_e47_chart import chart

    _, checks = review()
    chart()
    files = [
        *sorted(Path("scripts/research").glob("us_e47_*.py")),
        Path("tests/test_us_e47_essoufflement.py"),
        DOC / "protocole.md",
        DOC / "e47.png",
        *sorted(DOC.glob("*.csv")),
        *sorted(OUT.glob("*.*")),
    ]
    report = {
        "criteria": checks,
        "historical_pass": all(checks.values()),
        "hashes": {f.as_posix(): e.digest(f) for f in files},
    }
    (DOC / "manifest.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(checks)


if __name__ == "__main__":
    main()
