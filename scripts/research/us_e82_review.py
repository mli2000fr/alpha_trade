"""Audit E82 point-in-time vote counts, price paths and individual allocations."""

import json
from itertools import combinations
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score

from scripts.research import us_e79_review as baseline
from scripts.research import us_e80_review as check
from scripts.research.us_e82_chart import draw
from scripts.research.us_e82_replay import CONTROLS, provenance, runner
from scripts.research.us_e82_selection import ARMS, DOC, KEY, OUT, SOLO, choose, digest, old


def verify(x, s):
    if len(x) != 31079 or x.duplicated(KEY).any() or not x.groupby("t").trade_date.nunique().eq(1).all():
        raise ValueError("Invalid forecasts")
    cols = list(SOLO)
    raw = x[cols].to_numpy()
    np.testing.assert_allclose(x.B, raw.mean(axis=1), rtol=0, atol=1e-12)
    np.testing.assert_allclose(x.C, np.sort(raw, axis=1)[:, 2], rtol=0, atol=1e-12)
    history = []
    dependence = []
    for i, g in x.groupby("t"):
        if i != len(history):
            raise ValueError("Calendar gap")
        limit = (len(g) + 4) // 5
        votes = pd.Series(0, index=g.symbol)
        for k in cols:
            names = g.sort_values([k, "oracle_rank", "symbol"], ascending=[False, True, True]).head(limit).symbol
            votes.loc[names] += 1
        np.testing.assert_array_equal(votes.values, g.votes)
        current = votes / 5
        rank = g.set_index("symbol").B.rank(pct=True)
        np.testing.assert_allclose((current + rank) / 2, g.D, rtol=0, atol=1e-12)
        change = pd.Series(0.0, index=current.index)
        for n in (5, 10, 20):
            past = pd.Series(np.nan, index=current.index)
            if i >= n:
                previous = pd.concat(history[-n:], axis=1).reindex(current.index)
                past = previous.mean(axis=1).where(previous.count(axis=1) * 2 >= n)
            np.testing.assert_allclose(g[f"past{n}"], past, rtol=0, atol=1e-12, equal_nan=True)
            change += (current - past).fillna(0) / 3
        np.testing.assert_allclose(change, g.trend, rtol=0, atol=1e-12)
        np.testing.assert_allclose(g.D + change.to_numpy() / 4, g.E, rtol=0, atol=1e-12)
        history.append(current)
        corr = g[cols].corr(method="spearman")
        for a, b in combinations(cols, 2):
            dependence.append((i, a, b, corr.loc[a, b]))
    pd.testing.assert_frame_equal(s, choose(x, pd.read_csv(old.DOC / "selections.csv")))
    return pd.DataFrame(dependence, columns=["t", "left", "right", "correlation"])


def skill(x, s, correlations):
    keys = {a: set(map(tuple, g[KEY].to_numpy())) for a, g in s.groupby("arm")}
    shared = pd.DataFrame({a: {b: len(keys[a] & keys[b]) for b in ARMS} for a in ARMS})
    shared.to_csv(DOC / "shared.csv")
    corr = correlations.groupby(["left", "right"]).correlation.mean().reset_index()
    corr["shared"] = [shared.loc[a, b] for a, b in zip(corr.left, corr.right, strict=True)]
    corr.to_csv(DOC / "dependence.csv", index=False)
    print("Pairwise", corr[["correlation", "shared"]].agg(["min", "mean", "max"]))
    good = x[x.y.notna()]
    records = []
    for day, g in good.groupby("trade_date"):
        for arm in ARMS:
            records.append(
                (day, arm, roc_auc_score(g.y, g[arm]), np.nan if arm in ("D", "E") else ((g[arm] - g.y) ** 2).mean())
            )
    scores = pd.DataFrame(records, columns=["date", "arm", "auc", "brier"])
    scores.to_csv(DOC / "skill_daily.csv", index=False)
    stats = scores.groupby("arm").mean(numeric_only=True)
    stats.to_csv(DOC / "skill.csv")
    z = s.merge(x, on=KEY, validate="m:1")
    if len(z) != len(s):
        raise ValueError("Missing signal")
    z.groupby("arm").agg(
        known=("net", "count"),
        positive=("y", "mean"),
        mean_net=("net", "mean"),
        large=("net", lambda v: (v >= 0.2).sum()),
        symbols=("symbol", "nunique"),
        votes=("votes", "mean"),
        unanimous=("votes", lambda v: (v == 5).sum()),
        new=("new", "sum"),
    ).to_csv(DOC / "signals.csv")
    x.groupby("votes").agg(
        total=("symbol", "size"),
        known=("net", "count"),
        positive=("y", "mean"),
        mean_net=("net", "mean"),
        win=("net", lambda v: v[v > 0].mean()),
        loss=("net", lambda v: v[v <= 0].mean()),
        large=("net", lambda v: (v >= 0.20).sum()),
    ).to_csv(DOC / "votes.csv")
    # Descriptive comparison conditional on today's votes, excluding cold starts.
    mature = x.dropna(subset=["past5", "past10", "past20", "net"]).copy()
    mature["direction"] = np.sign(mature.trend.round(10)).astype(int)
    mature.groupby(["votes", "direction"]).agg(
        known=("net", "count"), positive=("y", "mean"), mean_net=("net", "mean")
    ).to_csv(DOC / "progression.csv")
    return stats


def compare(accounts):
    out, a = baseline.evaluate(accounts)
    other, f = baseline.evaluate(accounts.replace({"arm": {"A": "F", "F": "A"}}))
    f = f.replace({"arm": {"A": "F", "F": "A"}})
    if not other.replace({"arm": {"A": "F", "F": "A"}})[baseline.ID].equals(accounts[baseline.ID]):
        raise ValueError("Pairing")
    summary = a.rename(columns={"passed": "pass_A", "both_fees": "both_A"}).merge(
        f[["arm", "bp", "median_A", "passed", "both_fees"]].rename(
            columns={"median_A": "median_F", "passed": "pass_F", "both_fees": "both_F"}
        ),
        on=["arm", "bp"],
        validate="1:1",
    )
    summary["eligible"] = summary.arm.isin(list("BCDE")) & summary.both_A & summary.both_F
    return out, summary


def review(data, s):
    # The inherited E79 audit requires six arms, with the same two references.
    with patch.object(baseline, "DOC", DOC), patch.object(baseline.e62, "DOC", OUT):
        for group in [list("ABCDEF"), ["A", "F", *SOLO[:4]], ["A", "F", "B", "C", "D", SOLO[-1]]]:
            subset = {k: v[v.arm.isin(group)] for k, v in data.items()}
            baseline.audit(**subset, slate=s[s.arm.isin(group)])
    daily = data["daily"]
    with patch.multiple(check, OUT=OUT, DOC=DOC, ARMS=ARMS):
        check.coverage(daily, data["orders"])

    def reference(df):
        df = df[df.period.isin(["continuous", "fresh", "window"]) & df.arm.isin(CONTROLS)]
        return df.set_index([*baseline.ID, "date"], verify_integrity=True).sort_index()[["nav", "fees", "buys"]]

    archived = pd.read_csv(old.DOC / "daily.csv")
    archived = archived[archived.arm.isin(CONTROLS.values())].replace({"arm": {v: k for k, v in CONTROLS.items()}})
    pd.testing.assert_frame_equal(reference(daily), reference(archived), atol=1e-6, rtol=0)
    out, summary = compare(data["accounts"])
    out.to_csv(DOC / "comparisons.csv", index=False)
    summary.to_csv(DOC / "summary.csv", index=False)
    deltas = []
    for bp, g in out.groupby("bp"):
        pivot = g.pivot(index=["period", "offset"], columns="arm", values="end")
        for a, b in (("D", "B"), ("E", "D"), ("C", "B")):
            z = pivot[a] - pivot[b]
            w = z.loc["window"]
            deltas.append(
                {
                    "arm": a,
                    "vs": b,
                    "bp": bp,
                    "wins": int(w.gt(1e-6).sum()),
                    "median": w.median(),
                    **{k: z.loc[k].item() for k in ("continuous", "fork", "fresh", "omit")},
                }
            )
    pd.DataFrame(deltas).to_csv(DOC / "effects.csv", index=False)
    trades = data["orders"].query("period=='continuous' and bp==8 and reason=='OPEN'")
    dates = daily.query("period=='continuous' and arm=='A' and bp==8").set_index("date").signal
    names = {a: set(map(tuple, z[KEY].to_numpy())) for a, z in s.groupby("arm")}
    changes = []
    for arm, ref in [("D", "B"), ("E", "D"), ("C", "B"), ("B", "A")]:
        fresh = names[arm] - names[ref]
        bought = {(dates.loc[r.day], r.symbol) for r in trades[trades.arm == arm].itertuples()}
        changes.append(
            {"arm": arm, "vs": ref, "added": len(fresh), "new_buys": len(fresh & bought), "buys": len(bought)}
        )
    pd.DataFrame(changes).to_csv(DOC / "turnover.csv", index=False)
    return summary


def main():
    if provenance() != json.loads((OUT / "replay.json").read_bytes()):
        raise ValueError("Stale replay")
    x = pd.read_csv(DOC / "predictions.csv", float_precision="round_trip")
    s = pd.read_csv(DOC / "selections.csv")
    stats = skill(x, s, verify(x, s))
    data = {}
    for name in runner.engine.FILES:
        data[name] = pd.concat([pd.read_csv(OUT / f"{arm}_{name}.csv") for arm in ARMS], ignore_index=True)
        data[name].to_csv(DOC / f"{name}.csv", index=False)
    summary = review(data, s)
    draw(data["daily"], stats, DOC / "e82.png")
    files = set()
    for name in ("train", "replay"):
        f = OUT / f"{name}.json"
        files.add(f)
        for key, sha in json.loads(f.read_bytes()).items():
            if digest(Path(key)) != sha:
                raise ValueError(key)
            files.add(Path(key))
    for root, pattern in ((DOC, "*.csv"), (DOC, "*.md"), (OUT, "*.csv"), (Path("scripts/research"), "us_e82_*.py")):
        files.update(root.glob(pattern))
    files.update(
        [
            DOC / "e82.png",
            Path("tests/test_us_e82_consensus.py"),
            Path("scripts/research/us_e79_review.py"),
            Path("scripts/research/us_e80_review.py"),
            Path("scripts/research/us_e81_sensitivity.py"),
        ]
    )
    checks = {
        "runs": data["daily"].groupby(baseline.ID).ngroups,
        "eligible": summary[summary.eligible].arm.unique().tolist(),
    }
    (DOC / "manifest.json").write_text(
        json.dumps({"checks": checks, "sha256": {f.as_posix(): digest(f) for f in sorted(files)}}, indent=2)
    )
    print(checks)


if __name__ == "__main__":
    main()
