"""Audit E77 with independent as-of reconstruction and the frozen E76 criteria."""

import json
from pathlib import Path
from shutil import copyfile

import numpy as np
import pandas as pd

from scripts.research import us_e76_review as parent
from scripts.research.us_e77_chart import draw
from scripts.research.us_e77_replay import CONTROLS, DOC, EPS, FILES, OUT, VARIANTS, cap, e76, inputs, skill


def reliability():
    for name in ("skill", "labels"):
        copyfile(OUT / f"{name}.csv", DOC / f"{name}.csv")
    q = pd.read_csv(DOC / "skill.csv", index_col="signal")
    x = pd.read_csv(DOC / "labels.csv")
    known = x[x.long.notna()].copy()
    if not q.index.is_unique or not q.index.is_monotonic_increasing or len(q) != 199:
        raise ValueError("Skill calendar")
    i = q.index.get_indexer(known.date)
    j = q.index.get_indexer(known.available)
    if (i < 0).any() or (j != i + 11).any():
        raise ValueError("Future result")
    np.testing.assert_allclose(known.gain, 0.25 - (known.long_probability - known.long) ** 2, atol=1e-12, rtol=0)
    # Use availability dates directly, independently of the shifted series in the replay.
    complete = known.groupby(["arm", "date"]).symbol.transform("size")
    total = x.groupby(["arm", "date"]).symbol.transform("size")
    z = known[complete == total.loc[known.index]]
    by_date = z.groupby(["available", "arm"]).gain.mean().unstack().reindex(q.index)
    for name in ("C5", "B5"):
        np.testing.assert_allclose(q[name], by_date[name].rolling(20, min_periods=10).mean(), atol=1e-12, rtol=0)
    grouped = known.groupby("arm").agg(
        n=("symbol", "size"),
        mean_score=("long_probability", "mean"),
        win_rate=("long", "mean"),
        brier_gain=("gain", "mean"),
    )
    grouped["available"] = q.iloc[:-1][["C5", "B5"]].count()
    grouped["positive"] = q.iloc[:-1][["C5", "B5"]].gt(EPS).sum()
    grouped.to_csv(DOC / "calibration.csv")
    return q


def verify_policy(paths, q):
    rows = []
    for key, g in paths.items():
        bp, period, offset, arm, month = key
        if arm not in VARIANTS:
            continue
        src = (bp, "whole", 0) if period == "fork" else key[:3]
        c, b = (paths[(*src, k, "all")] for k in ("C5", "B5"))
        if not c.index.equals(b.index) or not g.index.equals(c.index[-len(g) :]):
            raise ValueError("Misaligned dates")
        calendar = q.index.get_indexer(g.index)
        if (calendar < 1).any() or list(q.index[calendar - 1]) != list(g.signal):
            raise ValueError("Decision date")
        scores = q.loc[g.signal]
        np.testing.assert_allclose(g.skill_c, scores.C5, atol=1e-12)
        np.testing.assert_allclose(g.skill_b, scores.B5, atol=1e-12)
        for n in (1, 5, 10, 20):
            a = (c.prior / c.prior.shift(n)).loc[g.index]
            v = (b.prior / b.prior.shift(n)).loc[g.index]
            if n == 1:
                np.testing.assert_allclose(g.one_c, a - 1, atol=1e-12)
                np.testing.assert_allclose(g.one_b, v - 1, atol=1e-12)
            else:
                np.testing.assert_allclose(g[f"edge{n}"], a - v, atol=1e-12)
                np.testing.assert_allclose(g[f"rate{n}"], a ** (1 / n) - v ** (1 / n), atol=1e-12)
        diff = g.edge5 if arm in ("77A", "77B") else g.rate20
        sign = diff.lt(-EPS).astype(int) - diff.gt(EPS).astype(int)
        if arm == "77B":
            sign = sign.where(((g.one_c - g.one_b) * sign > EPS) & (np.where(sign > 0, g.one_c, g.one_b) > EPS), 0)
        elif arm in ("77C", "77D"):
            sign = sign.where(((g.rate10 - g.rate20) * sign > EPS) & ((g.rate5 - g.rate10) * sign > EPS), 0)
            if arm == "77D":
                sign = sign.where(np.where(sign > 0, g.skill_c, g.skill_b) > EPS, 0)
        np.testing.assert_array_equal(sign, g.tilt)
        previous = 50
        for day, dir_, observed in zip(g.index, sign, g.goal, strict=True):
            if day[:7] == month:
                previous = 50
            elif arm == "77A":
                previous = min(75, max(25, previous + dir_ * 5))
            else:
                wanted = 50 + dir_ * (25 if arm == "77B" else 20)
                previous += 5 * int(np.sign(wanted - previous))
            if abs(observed * 100 - previous) > 1e-8:
                raise ValueError("Weight path")
        if month == "all":
            rows.append(
                dict(
                    **dict(zip(parent.ID, key, strict=True)),
                    toward_c5=int(sign.gt(0).sum()),
                    toward_b5=int(sign.lt(0).sum()),
                    active=int(g.goal.ne(0.5).sum()),
                    min_weight=g.goal.min(),
                    max_weight=g.goal.max(),
                )
            )
    pd.DataFrame(rows).to_csv(DOC / "signals.csv", index=False)


def evaluate(data):
    # Apply the original two-challenger audit twice, with the same four controls.
    tables = []
    stats = []
    paths = {}
    for pair in (VARIANTS[:2], VARIANTS[2:]):
        names = dict(zip(pair, ("B", "C"), strict=True))
        subset = {name: x[x.arm.isin((*CONTROLS, *pair))].copy() for name, x in data.items()}
        paths.update(parent.audit(**subset))
        accounts = subset["accounts"]
        comp, result = parent.evaluate(accounts.assign(arm=accounts.arm.replace(names)))
        for frame in (comp, result):
            frame["arm"] = frame.arm.replace({v: k for k, v in names.items()})
        tables.append(comp if not tables else comp[comp.arm.isin(pair)])
        stats.append(result)
    if len(paths) != 322 or sum(map(len, tables)) != 338:
        raise ValueError("Incomplete E77")
    return paths, pd.concat(tables, ignore_index=True), pd.concat(stats, ignore_index=True)


def accounting(data):
    orders = data["orders"]
    chosen = orders[(orders.period == "fork") & (orders.month == "all") & orders.pnl.notna()]
    closed = chosen.pivot(index=["bp", "entry", "sleeve", "symbol"], columns="arm", values="pnl").fillna(0.0)
    for arm in VARIANTS:
        closed[arm + "_gap"] = closed[arm] - closed.A
    closed.to_csv(DOC / "closed_lots.csv")
    closed.groupby(["bp", "entry"]).sum().to_csv(DOC / "cohorts.csv")
    # Days on which D blocked a new instruction, distinct from days with different holdings.
    days = data["daily"]
    part = days[(days.month == "all") & days.arm.isin(["77C", "77D"])]
    panel = part.pivot(index=[*parent.KEY, "date"], columns="arm", values="tilt")
    if panel.isna().any().any() or not (panel["77D"].eq(0) | panel["77D"].eq(panel["77C"])).all():
        raise ValueError("Unexpected filter decision")
    flags = pd.DataFrame(
        {"candidate": panel["77C"].ne(0), "blocked": panel["77C"].ne(panel["77D"]), "kept": panel["77D"].ne(0)}
    )
    flags.groupby(level=parent.KEY).sum().to_csv(DOC / "filter.csv")


def main():
    if inputs() != json.loads((OUT / "inputs.json").read_bytes()):
        raise ValueError("Changed inputs")
    data = {}
    for name in FILES:
        frame = pd.concat([pd.read_csv(OUT / f"{bp}_{name}.csv") for bp in (8, 18)], ignore_index=True)
        frame.to_csv(DOC / f"{name}.csv", index=False)
        data[name] = frame
    q = reliability()
    paths, comparison, summary = evaluate(data)
    verify_policy(paths, q)
    accounting(data)
    comparison.to_csv(DOC / "comparisons.csv", index=False)
    summary.to_csv(DOC / "summary.csv", index=False)
    draw(comparison, DOC / "e77.png")
    old = json.loads((e76.DOC / "manifest.json").read_bytes())
    files = [
        *(Path(k) for k in old["sha256"]),
        e76.DOC / "manifest.json",
        *skill.FILES,
        OUT / "inputs.json",
        *OUT.glob("*.csv"),
        *Path("scripts/research").glob("us_e77_*.py"),
        Path("tests/test_us_e77_retournements.py"),
        *DOC.glob("*.md"),
        *DOC.glob("*.png"),
        *DOC.glob("*.csv"),
    ]
    counts = {name: len(df) for name, df in data.items()}
    counts["paths"] = len(paths)
    counts["eligible"] = summary.loc[summary.eligible, "arm"].unique().tolist()
    manifest = {"batch": old["batch"], "checks": counts, "sha256": {f.as_posix(): cap.source.digest(f) for f in files}}
    (DOC / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(counts)


if __name__ == "__main__":
    main()
