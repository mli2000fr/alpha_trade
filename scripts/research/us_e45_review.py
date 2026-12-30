"""Paired inference, allocation effects and E45 decision."""

import json
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.us_e7_report import bootstrap
from scripts.research.us_e45_rebond import ARMS, DOC, OUT, e
from scripts.research.us_e45_replay import prior, verify

BENCH = ("E44", "switch")


def comparisons(runs, nav):
    p = runs.pivot(index=["period", "start", "end_date", "bp"], columns="arm", values=["initial", "end", "ret"])
    if p.isna().any().any() or set(p.initial) != set(ARMS) or not p.initial.nunique(axis=1).eq(1).all():
        raise ValueError("Invalid paired starts")
    result = p.ret.copy()
    rows = []
    for arm in [*prior.ARMS, *BENCH]:
        diff = p.end.E45 - p.end[arm]
        result[f"delta_{arm}"] = diff
        result[f"points_{arm}"] = 100 * (p.ret.E45 - p.ret[arm])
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
        curve = nav[[f"main_{arm}_{bp}" for arm in ["E45", *BENCH]]].dropna(how="all")
        if len(curve) != 940 or curve.isna().any().any():
            raise ValueError("Missing daily value")
        ret = curve.pct_change(fill_method=None).iloc[1:]
        gap = pd.DataFrame({arm: ret[f"main_E45_{bp}"] - ret[f"main_{arm}_{bp}"] for arm in BENCH})
        samples.extend(bootstrap(gap, b).assign(bp=bp) for b in (10, 20, 40))
    return result.reset_index(), counts, pd.concat(samples, ignore_index=True).rename(columns={"arm": "control"})


def decision(runs, counts, stats):
    x = runs[~runs.period.str.startswith("q")].set_index(["period", "bp", "arm"], verify_integrity=True)
    checks = {}
    for bp in prior.FEES:
        r = x.loc[("main", bp, "E45")]
        for arm in BENCH:
            checks[f"capital_{bp}_{arm}"] = r.end > x.at[("main", bp, arm), "end"]
        checks[f"risk_{bp}"] = r.intraday_dd >= x.at[("main", bp, "E42"), "intraday_dd"] - 1e-12
        checks[f"winter_{bp}"] = x.at[("winter", bp, "E45"), "ret"] >= x.at[("winter", bp, "E44"), "ret"] - 0.005
        for period in ["rebound60", "cycle"]:
            checks[f"{period}_{bp}"] = x.at[(period, bp, "E45"), "ret"] > x.at[(period, bp, "E44"), "ret"]
    checks["winners"] = x.at[("main", 8, "E45"), "winner_share"] >= 0.95
    for arm in BENCH:
        row = counts.query("period=='q4' and bp==8 and control==@arm")
        checks[f"majority_{arm}"] = row.wins.item() > row.n.item() / 2
        checks[f"bootstrap_{arm}"] = stats.query("block==20 and bp==8 and control==@arm").passed.item()
    return {k: bool(v) for k, v in checks.items()}


def trades(runs, orders, z):
    rows = []
    for bp in prior.FEES:
        x = z[z.date.ge(str(e.START.date())) & z.E45.gt(z.E44)].set_index(["entry", "symbol"])[["date", "E44", "E45"]]
        for arm in ("E44", "E45"):
            events = orders.query("period=='main' and bp==@bp and arm==@arm")
            row = runs.query("period=='main' and bp==@bp and arm==@arm").iloc[0]
            book = prior.lots(events, row)
            x = x.join(book[["qty", "price", "pnl", "big"]].add_suffix("_" + arm), validate="1:1")
        x["direct"] = x.pnl_E44 * (x.E45 / x.E44 - 1)
        x["difference"] = x.pnl_E45 - x.pnl_E44
        rows.append(x.assign(bp=bp))
    return pd.concat(rows).reset_index()


def severe_audit(runs, orders, signals, z):
    """Post-replay diagnostic. Never use realized returns to select purchases."""
    events = orders.query("period=='main' and bp==8 and arm=='E44'")
    row = runs.query("period=='main' and bp==8 and arm=='E44'").iloc[0]
    book = prior.lots(events, row)
    closed = book.loc[book.pnl.notna(), ["pnl", "big"]].reset_index()
    closed["net"] = (book.pnl / (book.qty * book.price)).dropna().to_numpy()
    severe = z[z.date.ge(str(e.START.date())) & z.state.eq(2)]
    x = severe[["date", "entry", "symbol", "E44", "E45"]].merge(closed, on=["entry", "symbol"], validate="1:1")
    x = x.merge(signals[["date", "ret3", "price", "confirmations"]], on="date", validate="m:1")
    x["restored"] = x.E45.gt(x.E44)
    return x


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
    changes = trades(runs, orders, z)
    severe_audit(runs, orders, pd.read_csv(DOC / "signals.csv"), z).to_csv(DOC / "severe.csv", index=False)
    changes.to_csv(DOC / "trades.csv", index=False)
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
                random.end.ge(r.at["E45", "end"]).sum(),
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
    from scripts.research.us_e45_chart import chart

    _, checks = review()
    chart()
    files = [
        *sorted(Path("scripts/research").glob("us_e45_*.py")),
        Path("tests/test_us_e45_rebond.py"),
        DOC / "protocole.md",
        DOC / "e45.png",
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
