"""Paired windows, realized trades, calendar controls and E44 decision."""

import json
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.us_e7_report import bootstrap
from scripts.research.us_e44_regime import ARMS, DOC, OUT, e, prior
from scripts.research.us_e44_replay import verify


def paired(runs):
    idx = ["period", "start", "end_date", "bp", "sessions"]
    p = runs.pivot(index=idx, columns="arm", values=["initial", "end", "ret"])
    if p.isna().any().any() or not p.initial.nunique(axis=1).eq(1).all() or set(p.initial) != set(ARMS):
        raise ValueError("Unpaired windows")
    result = p.ret.copy()
    rows = []
    for arm in prior.ARMS:
        diff = p.end.E44 - p.end[arm]
        result[f"delta_{arm}"] = diff
        result[f"points_{arm}"] = 100 * (p.ret.E44 - p.ret[arm])
        for (window, bp), g in diff.groupby(level=["period", "bp"]):
            if window not in ("q1", "q2", "q4"):
                continue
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
    return result.reset_index(), pd.DataFrame(
        rows, columns=["period", "bp", "control", "n", "wins", "ties", "losses", "median_points"]
    )


def tests(nav):
    samples = []
    for bp in prior.FEES:
        cols = [f"main_{arm}_{bp}" for arm in [*prior.ARMS, "E44"]]
        common = nav[cols].dropna(how="all")
        if common.isna().any().any() or len(common) != 940:
            raise ValueError("Incorrect comparison dates")
        ret = common.pct_change(fill_method=None).iloc[1:]
        gap = pd.DataFrame({arm: ret[f"main_E44_{bp}"] - ret[f"main_{arm}_{bp}"] for arm in prior.ARMS})
        samples.extend(bootstrap(gap, n).assign(bp=bp) for n in (10, 20, 40))
    return pd.concat(samples, ignore_index=True).rename(columns={"arm": "control"})


def decision(runs, counts, stats):
    x = runs[runs.period.isin(["main", "winter"])].set_index(["period", "bp", "arm"], verify_integrity=True)
    criteria = {}
    for bp in prior.FEES:
        r = x.loc[("main", bp, "E44")]
        for arm in prior.ARMS:
            criteria[f"capital_{bp}_{arm}"] = r.end > x.at[("main", bp, arm), "end"]
        criteria[f"risk_{bp}"] = r.intraday_dd >= x.at[("main", bp, "E42"), "intraday_dd"] - 1e-12
        criteria[f"winter_{bp}"] = x.at[("winter", bp, "E44"), "ret"] > x.at[("winter", bp, "E42"), "ret"]
    criteria["winners"] = x.at[("main", 8, "E44"), "winner_share"] >= 0.95
    for arm in prior.ARMS:
        row = counts.query("period=='q4' and bp==8 and control==@arm")
        criteria[f"majority_{arm}"] = row.wins.item() > row.n.item() / 2
        criteria[f"bootstrap_{arm}"] = stats.query("block==20 and bp==8 and control==@arm").passed.item()
    return {k: bool(v) for k, v in criteria.items()}


def attribution(runs, orders, z):
    rows = []
    for r in runs[runs.period.isin(["main", "winter"])].itertuples(index=False):
        events = orders[orders.arm.eq(r.arm) & orders.period.eq(r.period) & orders.bp.eq(r.bp)]
        book = prior.lots(events, r)
        book = book.join(z.set_index(["entry", "symbol"], verify_integrity=True)[["regime", "date"]], validate="1:1")
        if book.regime.isna().any():
            raise ValueError("Buy without state")
        for regime, g in book.groupby("regime"):
            rows.append(
                [
                    r.period,
                    r.bp,
                    r.arm,
                    regime,
                    len(g),
                    g.pnl.count(),
                    g.big.sum(),
                    g.loc[g.big, "pnl"].sum(),
                    g.pnl.clip(lower=0).sum(),
                    -g.pnl.clip(upper=0).sum(),
                    g.pnl.sum(),
                ]
            )
        if r.period == "main" and r.bp == 8 and r.arm in ("switch", "E44"):
            book.to_csv(DOC / f"trades_{r.arm}.csv")
    return pd.DataFrame(
        rows, columns=["period", "bp", "arm", "regime", "buys", "closed", "big", "big_pnl", "profit", "losses", "net"]
    )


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
            raise ValueError("Inconsistent window")
        np.testing.assert_allclose(
            [r.initial, r.end, r.close_dd], [curve.iloc[0], curve.iloc[-1], (curve / curve.cummax() - 1).min()]
        )
    windows, counts = paired(runs)
    windows.to_csv(DOC / "windows.csv", index=False)
    counts.to_csv(DOC / "stability.csv", index=False)
    stats = tests(nav)
    stats.to_csv(DOC / "tests.csv", index=False)
    attribution(runs, pd.read_csv(OUT / "orders.csv"), pd.read_csv(DOC / "proposals.csv")).to_csv(
        DOC / "attribution.csv", index=False
    )
    controls = []
    for bp, g in pd.read_csv(DOC / "shifts.csv").groupby("bp"):
        assert g.offset.nunique() == len(g) == 99 and g.offset.between(1, 938).all()
        row = runs.query("period=='main' and arm=='E44' and bp==@bp").iloc[0]
        controls.append(
            [
                bp,
                g.end.median(),
                g.dd.median(),
                g.end.ge(row.end).sum(),
                g.dd.ge(row.intraday_dd).sum(),
                (g.end.ge(row.end) & g.dd.ge(row.intraday_dd)).sum(),
            ]
        )
    pd.DataFrame(controls, columns=["bp", "median_end", "median_dd", "capital", "risk", "both"]).to_csv(
        DOC / "controls.csv", index=False
    )
    return runs, decision(runs, counts, stats)


def main():
    from scripts.research.us_e44_chart import chart

    runs, checks = review()
    chart(runs)
    files = [
        *sorted(Path("scripts/research").glob("us_e44_*.py")),
        Path("tests/test_us_e44_regime.py"),
        DOC / "protocole.md",
        DOC / "e44.png",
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
