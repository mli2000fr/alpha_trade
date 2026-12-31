"""Audit model selection, input chronology, trades and data quality."""

import json
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score

from scripts.research import us_e79_review as baseline
from scripts.research.us_e80_chart import draw
from scripts.research.us_e80_replay import ARMS, DOC, OUT, engine, p, provenance
from scripts.research.us_e80_train import KEY, labels, prior, select


def reliability(x):
    metrics = pd.read_csv(DOC / "reliability.csv", index_col="t")
    history = []
    for i, g in x.groupby("t"):
        live = x[x.y.notna() & x.available.le(g.trade_date.iloc[0])]
        past = metrics.loc[sorted(live.t.unique())]
        means = []
        for n in (20, 60):
            q = past[past.index > i - 11 - n]
            means.append((q.C - q.A).mean() if len(q) >= 10 else 0)
        w = np.clip(0.5 + 3 * np.mean(means), 0.2, 0.8)
        np.testing.assert_allclose(w, metrics.loc[i, "weight_C"], atol=1e-10, rtol=0)
        np.testing.assert_allclose(g.D, (1 - w) * g.A.rank(pct=True) + w * g.C.rank(pct=True), atol=1e-10, rtol=0)
        good = g[g.y.notna()]
        if good.empty:
            continue
        for arm in "ABCD":
            auc = roc_auc_score(good.y, good[arm])
            np.testing.assert_allclose(auc, metrics.loc[i, arm], atol=1e-10, rtol=0)
            history.append(
                {
                    "arm": arm,
                    "day": g.trade_date.iloc[0],
                    "auc": auc,
                    "brier": ((good[arm] - good.y) ** 2).mean() if arm != "D" else np.nan,
                    "avg_score": good[arm].mean() if arm != "D" else np.nan,
                    "hit": good.y.mean(),
                    "n": len(good),
                }
            )
    hist = pd.DataFrame(history)
    hist.to_csv(DOC / "skill_daily.csv", index=False)
    return hist.groupby("arm").agg(
        auc=("auc", "mean"),
        brier=("brier", "mean"),
        score=("avg_score", "mean"),
        hit=("hit", "mean"),
        sessions=("day", "size"),
        n=("n", "sum"),
    )


def fixed_weight_diagnostic(x, roster):
    """Post hoc check on the ranking only. Keep it outside the portfolio screen."""
    rows = []
    for day, group in x.groupby("trade_date"):
        dynamic = set(roster.loc[roster.trade_date == day, "symbol"])
        z = group.assign(fixed=group[["A", "C"]].rank(pct=True).mean(axis=1))
        fixed = z.sort_values(["fixed", "oracle_rank", "symbol"], ascending=[False, True, True]).head(len(dynamic))
        valid = z.dropna(subset=["y"])
        rows.append(
            {
                "date": day,
                "different": len(dynamic - set(fixed.symbol)),
                "fixed_auc": roc_auc_score(valid.y, valid.fixed) if len(valid) else np.nan,
                "dynamic_auc": roc_auc_score(valid.y, valid.D) if len(valid) else np.nan,
            }
        )
    pd.DataFrame(rows).to_csv(DOC / "fixed_weight.csv", index=False)


def coverage(daily, orders):
    methods = pd.read_csv(OUT / "quality.csv").set_index(["entry", "symbol"]).method
    rows = []
    for arm in ARMS:
        book = daily[(daily.period == "continuous") & (daily.bp == 8) & (daily.arm == arm)]
        trades = orders[
            (orders.arm == arm) & (orders.period == "continuous") & (orders.bp == 8) & (orders.reason == "OPEN")
        ]
        for d in book.itertuples():
            new = set(trades[trades.day == d.date].symbol)
            held = set(str(d.previous).split()) - {"nan"}
            for symbol in sorted(new | held):
                method = methods.loc[(d.date, symbol)]
                if method == "MISSING":
                    raise ValueError("Missing position mark")
                rows.append({"arm": arm, "date": d.date, "symbol": symbol, "method": method, "entry": symbol in new})
    detail = pd.DataFrame(rows)
    detail.to_csv(DOC / "coverage.csv", index=False)
    bought = orders[orders.reason == "OPEN"]
    q = methods.reindex(pd.MultiIndex.from_frame(bought[["day", "symbol"]]))
    if q.isna().any() or q.eq("MISSING").any():
        raise ValueError("Unavailable trade")
    print(pd.crosstab(detail.arm, detail.method))


def main():
    if provenance() != json.loads((OUT / "replay.json").read_bytes()):
        raise ValueError("Replay changed")
    x = pd.read_csv(DOC / "predictions.csv", float_precision="round_trip")
    s = pd.read_csv(DOC / "selections.csv")
    pd.testing.assert_frame_equal(s, select(x, pd.read_csv(prior.DOC / "selections.csv")))
    skills = reliability(x)
    fixed_weight_diagnostic(x, s[s.arm == "D"])
    skills.to_csv(DOC / "skill.csv")
    detail = s.merge(x, on=KEY, validate="m:1")
    if len(detail) != len(s) or detail[detail.arm.isin(list("XYZ"))].restricted.eq(False).any():
        raise ValueError("Roster")
    signals = detail.groupby("arm").agg(
        candidates=("symbol", "size"),
        symbols=("symbol", "nunique"),
        new=("new", "sum"),
        known=("y", "count"),
        positive=("y", "mean"),
        mean_net=("net", "mean"),
        large=("net", lambda v: (v >= 0.2).sum()),
    )
    data = {}
    for k in engine.FILES:
        data[k] = pd.concat([pd.read_csv(OUT / f"{a}_{k}.csv") for a in ARMS], ignore_index=True)
        data[k].to_csv(DOC / f"{k}.csv", index=False)
    # The existing E79 audit expects six variants, including A and F.
    with patch.object(baseline, "DOC", DOC):
        for arms in ("ABCDXF", "ABCYZF"):
            subset = {k: v[v.arm.isin(list(arms))] for k, v in data.items()}
            baseline.audit(**subset, slate=s[s.arm.isin(list(arms))])
    comp, summary = baseline.evaluate(data["accounts"])
    comp.to_csv(DOC / "comparisons.csv", index=False)
    summary.to_csv(DOC / "summary.csv", index=False)
    orders = data["orders"]
    daily = data["daily"]
    coverage(daily, orders)
    buys = orders[(orders.reason == "OPEN") & (orders.bp == 8) & (orders.period == "continuous")]
    dates = daily[(daily.arm == "A") & (daily.bp == 8) & (daily.period == "continuous")].set_index("date").signal
    matched = buys.assign(trade_date=buys.day.map(dates)).merge(s, on=["arm", *KEY], how="left", validate="1:1")
    if matched.priority.isna().any():
        raise ValueError("Unexpected purchase")
    signals["buys"] = matched.groupby("arm").size()
    signals["new_buys"] = matched.groupby("arm").new.sum()
    signals.to_csv(DOC / "signals.csv")
    draw(daily, skills, DOC / "e80.png")
    files = set()
    for name in ("panel", "train", "replay"):
        f = OUT / f"{name}.json"
        files.add(f)
        for path, sha in json.loads(f.read_bytes()).items():
            if p.digest(Path(path)) != sha:
                raise ValueError(path)
            files.add(Path(path))
    for root, pattern in ((DOC, "*.csv"), (DOC, "*.md"), (OUT, "*.csv"), (Path("scripts/research"), "us_e80_*.py")):
        files.update(root.glob(pattern))
    files.update(
        [
            DOC / "e80.png",
            Path("tests/test_us_e80_mutualisation.py"),
            Path("scripts/research/us_e79_review.py"),
            labels.DOC / "manifest.json",
        ]
    )
    checks = {"runs": daily.groupby(baseline.ID).ngroups, "eligible": summary[summary.both_fees].arm.unique().tolist()}
    (DOC / "manifest.json").write_text(
        json.dumps({"checks": checks, "sha256": {f.as_posix(): p.digest(f) for f in sorted(files)}}, indent=2)
    )
    print(checks)


if __name__ == "__main__":
    main()
