"""E42. Check predictions and independently reconcile account-level outcomes."""

import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score

from scripts.research.us_e7_report import bootstrap
from scripts.research.us_e41_review import KEY as ENTRY
from scripts.research.us_e41_review import lots
from scripts.research.us_e42_replay import ALL, verify
from scripts.research.us_e42_risque import DOC, KEY, OUT, REF, START, digest, e41, freeze


def calibration():
    p = pd.read_parquet(OUT / "panel.parquet", columns=[*KEY, "net", "large", "available"])
    scores, tiers = [], []
    for name in ("choices", "proposals"):
        c = pd.read_csv(DOC / f"{name}.csv", parse_dates=["date"])
        v = c.merge(p, on=KEY, validate="1:1")
        if len(v) != len(c):
            raise ValueError("Prediction without signal")
        v = v[v.net.notna()].copy()
        v["loss"] = v.net.lt(0)
        for label in ("loss", "large"):
            y = v[label].astype(float)
            prob = v[f"p_{label}"]
            scores.append(
                {
                    "sample": name,
                    "target": label,
                    "n": len(y),
                    "unavailable": len(c) - len(y),
                    "observed": y.mean(),
                    "predicted": prob.mean(),
                    "auc": roc_auc_score(y, prob),
                    "brier": ((prob - y) ** 2).mean(),
                    "prior_brier": ((v[f"{label}_prior"] - y) ** 2).mean(),
                }
            )
        for factor, g in v.groupby("E42"):
            tiers.append(
                {
                    "sample": name,
                    "factor": factor,
                    "n": len(g),
                    "loss": g.loss.mean(),
                    "large": g.large.mean(),
                    "net": g.net.mean(),
                    "predicted_loss": g.p_loss.mean(),
                    "predicted_large": g.p_large.mean(),
                }
            )
    pd.DataFrame(scores).to_csv(DOC / "calibration.csv", index=False)
    pd.DataFrame(tiers).to_csv(DOC / "tiers.csv", index=False)


def reconcile(nav):
    runs = pd.read_csv(DOC / "accounts.csv").set_index(["arm", "bp"], drop=False, verify_integrity=True)
    events = pd.read_csv(OUT / "orders.csv")
    z = pd.read_csv(DOC / "proposals.csv").set_index(ENTRY, verify_integrity=True)
    rows = []
    for bp in (8, 18):
        for arm in ALL:
            r = runs.loc[(arm, bp)]
            curve = nav[f"{arm}_{bp}"]
            np.testing.assert_allclose(
                [r.initial, r.end, r.close_dd, r.stress, r.mean_bp],
                [
                    curve.iloc[0],
                    curve.iloc[-1],
                    (curve / curve.cummax() - 1).min(),
                    curve[e41.LOW] / curve[e41.HIGH] - 1,
                    curve.pct_change(fill_method=None).mean() * 10000,
                ],
            )
            book = lots(events[events.arm.eq(arm) & events.bp.eq(bp)], r)
            if not book.index.isin(z.index).all():
                raise ValueError("Unexpected purchase")
            if arm == "B29":
                base = book
                big = base[base.big]
            part = book.reindex(big.index)
            losses = -book.pnl.clip(upper=0).sum()
            profit = book.pnl.clip(lower=0).sum()
            factor = z.loc[base.index, arm]
            fixed = base.pnl * (1 - factor)
            rows.append(
                dict(
                    **r.to_dict(),
                    same=book.index.isin(base.index).sum(),
                    kept=part.big.eq(True).sum(),
                    original=len(big),
                    winner_pnl=part.pnl.sum(),
                    winner_share=part.pnl.sum() / big.pnl.sum(),
                    adjusted_buys=factor.lt(1).sum(),
                    adjusted_winners=(factor.lt(1) & base.big).sum(),
                    losses=losses,
                    avoided=-base.pnl.clip(upper=0).sum() - losses,
                    profit=profit,
                    sacrificed=base.pnl.clip(lower=0).sum() - profit,
                    direct_saved=-fixed.clip(upper=0).sum(),
                    direct_missed=fixed.clip(lower=0).sum(),
                    delta=r.end - runs.loc[("B29", bp), "end"],
                )
            )
            if arm == "E42":
                paired = base.join(book, lsuffix="_B29", rsuffix="_E42", how="outer").join(z[["date", "E42", "risk"]])
                paired["fixed_effect"] = -fixed
                paired.to_csv(DOC / f"paired_{bp}.csv")
    summary = pd.DataFrame(rows).set_index(["arm", "bp"])
    summary.to_csv(DOC / "summary.csv")
    return summary


def decision(summary, annual, tests):
    b, r = summary.loc[("B29", 8)], summary.loc[("E42", 8)]
    checks = {
        "statistics": tests.query("bp==8 and block==20").passed.item(),
        "years": (annual.E42_8 > annual.B29_8 + 1e-12).sum() >= 3,
        "count": r.kept >= 0.90 * r.original,
        "dollars": r.winner_share >= 0.95,
        "winter": r.same_start > b.same_start,
    }
    for bp in (8, 18):
        b, r = summary.loc[("B29", bp)], summary.loc[("E42", bp)]
        checks[f"capital_{bp}"] = r.end > b.end
        checks[f"losses_{bp}"] = r.losses < b.losses
        checks[f"risk_{bp}"] = r.intraday_dd >= b.intraday_dd - 1e-12
    return {k: bool(v) for k, v in checks.items()}


def review():
    verify()
    freeze(OUT / "allocation.json", [OUT / "replay.json", DOC / "proposals.csv"])
    nav = pd.read_csv(OUT / "equity.csv", index_col=0, parse_dates=True)
    ref = pd.read_csv(REF, index_col=0, parse_dates=True).loc[START:]
    cols = ["B29_8", "B29_18"]
    pd.testing.assert_frame_equal(nav[cols], ref[cols], atol=1e-6, rtol=0)
    calibration()
    summary = reconcile(nav)
    ret = nav.pct_change(fill_method=None).iloc[1:]
    annual = (ret + 1).groupby(ret.index.year).prod() - 1
    annual.to_csv(DOC / "annual.csv", index_label="year")
    samples = []
    controls = []
    for bp, g in pd.read_csv(DOC / "random.csv").groupby("bp"):
        assert g.trial.nunique() == len(g) == 99
        gaps = pd.DataFrame({"E42": ret[f"E42_{bp}"] - ret[f"B29_{bp}"]})
        samples.extend(bootstrap(gaps, n).assign(bp=bp) for n in (10, 20, 40))
        r = summary.loc[("E42", bp)]
        controls.append(
            {
                "bp": bp,
                "n": len(g),
                "median": g.end.median(),
                "q95": g.end.quantile(0.95),
                "above": (g.end >= r.end).sum(),
                "both": ((g.end >= r.end) & (g.dd >= r.intraday_dd)).sum(),
            }
        )
    pd.DataFrame(controls).to_csv(DOC / "controls.csv", index=False)
    tests = pd.concat(samples, ignore_index=True)
    tests.to_csv(DOC / "tests.csv", index=False)
    checks = decision(summary, annual, tests)
    from scripts.research.us_e42_chart import chart

    chart(nav, summary)
    files = [
        *sorted(Path("scripts/research").glob("us_e42_*.py")),
        Path("scripts/research/us_e7_report.py"),
        Path("tests/test_us_e42_risque.py"),
        *sorted(DOC.glob("*.csv")),
        DOC / "protocole.md",
        DOC / "e42.png",
        *sorted(OUT.glob("*.*")),
    ]
    report = {"criteria": checks, "eligible": all(checks.values()), "hashes": {f.as_posix(): digest(f) for f in files}}
    (DOC / "manifest.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(checks)


if __name__ == "__main__":
    review()
