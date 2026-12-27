"""E41. Trade matching and attribution after freezing all portfolio proposals."""

import json
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.us_e7_report import bootstrap
from scripts.research.us_e41_tailles import ARMS, DOC, HIGH, LOW, OUT, e40, seal

KEY = ["entry", "symbol"]


def lots(g, row):
    entries = g[g.reason.eq("OPEN")][["day", "symbol", "qty", "price"]].rename(columns={"day": "entry"})
    exits = g[g.pnl.notna()][[*KEY, "day", "pnl", "reason"]]
    result = entries.merge(exits, on=KEY, how="left", validate="1:1").set_index(KEY)
    result["big"] = result.pnl.ge(0.15 * result.price * result.qty)
    if (len(result), result.pnl.count(), result.big.sum()) != (row.buys, row.closed, row.large):
        raise ValueError(f"Unmatched transactions {row.arm}")
    return result


def compare(base, book, trigger, size):
    """Distinguish final-account results from fixed-trade proportional estimates."""
    big = base[base.big]
    part = book.reindex(big.index)
    common = book.index.intersection(base.index)
    alerts = base.index.intersection(trigger)
    if len(book.index.difference(base.index).get_level_values("entry").intersection(trigger.get_level_values("entry"))):
        raise ValueError("Extra buy on intervention date")
    if size == 0 and len(book.index.intersection(trigger)):
        raise ValueError("Unfilled slot replaced")
    fixed = base.loc[alerts].pnl * (1 - size / 100)
    losses = -book.pnl.clip(upper=0).sum()
    avoided = -base.pnl.clip(upper=0).sum() - losses
    profit = book.pnl.clip(lower=0).sum()
    sacrificed = base.pnl.clip(lower=0).sum() - profit
    return {
        "same": len(common),
        "added": len(book) - len(common),
        "missing": len(base) - len(common),
        "triggered_buys": len(alerts),
        "triggered_winners": base.loc[alerts].big.sum(),
        "kept": part.big.eq(True).sum(),
        "original": len(big),
        "winner_pnl": part.pnl.sum(),
        "winner_share": part.pnl.sum() / big.pnl.sum(),
        "losses": losses,
        "avoided": avoided,
        "profit": profit,
        "sacrificed": sacrificed,
        "direct_saved": -fixed.clip(upper=0).sum(),
        "direct_missed": fixed.clip(lower=0).sum(),
    }


def decision(summary, annual, tests):
    result = {}
    for arm in ARMS:
        b = summary.loc[("B29", 8)]
        r = summary.loc[(arm, 8)]
        criteria = {
            "statistics": bool(tests.query("bp==8 and block==20 and arm==@arm").passed.item()),
            "years": bool((annual[f"{arm}_8"] > annual.B29_8 + 1e-12).sum() >= 3),
            "count": bool(r.kept >= 0.9 * r.original),
            "dollars": bool(r.winner_share >= 0.95),
            "winter": bool(r.same_start > b.same_start + 1e-12),
        }
        for bp in (8, 18):
            r, b = summary.loc[(arm, bp)], summary.loc[("B29", bp)]
            criteria[f"capital_{bp}"] = bool(r.end > b.end)
            criteria[f"risk_{bp}"] = bool(r.intraday_dd >= b.intraday_dd - 1e-12)
            criteria[f"losses_{bp}"] = bool(r.losses < b.losses)
        result[arm] = criteria
    return result


def review():
    seal()
    e40.freeze(OUT / "decisions.json", [OUT / "protocol.json", DOC / "proposals.csv"])
    runs = pd.read_csv(DOC / "accounts.csv")
    events = pd.read_csv(OUT / "orders.csv")
    nav = pd.read_csv(OUT / "equity.csv", index_col=0, parse_dates=True)
    ref = pd.read_csv(e40.REF, index_col=0, parse_dates=True)
    pd.testing.assert_frame_equal(nav[["B29_8", "B29_18"]], ref[["B29_8", "B29_18"]], atol=1e-6, rtol=0)
    z = pd.read_csv(DOC / "proposals.csv").set_index(KEY, verify_integrity=True)
    rows = []
    for bp in (8, 18):
        for r in runs[runs.bp.eq(bp)].itertuples(index=False):
            curve = nav[f"{r.arm}_{bp}"]
            np.testing.assert_allclose(
                [r.initial, r.end, r.close_dd, r.stress, r.mean_bp],
                [
                    curve.iloc[0],
                    curve.iloc[-1],
                    (curve / curve.cummax() - 1).min(),
                    curve[LOW] / curve[HIGH] - 1,
                    curve.pct_change(fill_method=None).mean() * 10000,
                ],
            )
            book = lots(events[events.arm.eq(r.arm) & events.bp.eq(bp)], r)
            if r.arm == "B29":
                base = book
                z.join(base).reset_index().to_csv(DOC / f"baseline_{bp}.csv", index=False)
            trigger = z.index[z[r.rule]] if r.arm != "B29" else z.index[:0]
            m = compare(base, book, trigger, r.size)
            delta = r.end - ref[f"B29_{bp}"].iloc[-1]
            rows.append({**r._asdict(), **m, "delta": delta, "residual": delta - m["avoided"] + m["sacrificed"]})
    summary = pd.DataFrame(rows).set_index(["arm", "bp"])
    summary.to_csv(DOC / "summary.csv")
    returns = nav.pct_change(fill_method=None).iloc[1:]
    annual = (returns + 1).groupby(returns.index.year).prod() - 1
    annual.to_csv(DOC / "annual.csv", index_label="year")
    samples = []
    for bp in (8, 18):
        gaps = pd.DataFrame({arm: returns[f"{arm}_{bp}"] - returns[f"B29_{bp}"] for arm in ARMS})
        samples.extend(bootstrap(gaps, n).assign(bp=bp) for n in (10, 20, 40))
    tests = pd.concat(samples, ignore_index=True)
    tests.to_csv(DOC / "tests.csv", index=False)
    criteria = decision(summary, annual, tests)
    from scripts.research.us_e41_chart import main as chart

    chart()
    files = [
        *sorted(Path("scripts/research").glob("us_e41_*.py")),
        Path("tests/test_us_e41_tailles.py"),
        *sorted(DOC.glob("*.csv")),
        DOC / "protocole.md",
        DOC / "e41.png",
        *sorted(OUT.glob("*.*")),
    ]
    report = {
        "criteria": criteria,
        "eligible": {a: all(v.values()) for a, v in criteria.items()},
        "hashes": {f.as_posix(): e40.digest(f) for f in files},
    }
    (DOC / "manifest.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print("Eligible:", [a for a, v in report["eligible"].items() if v])


if __name__ == "__main__":
    review()
