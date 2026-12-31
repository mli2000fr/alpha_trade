"""Symmetric perturbations around frozen rules, no parameter selection."""

import json
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from scripts.research import us_e105_replay as base
from scripts.research.us_e105_review import check
from scripts.research.us_e110_audit import DOC, digest

LABELS = {"A": "E98-B", "B": "E105-B", "C": "stop97", "D": "stop98", "U": "size45", "R": "size55"}
ORIGINAL = base.revised


def revised(arm, price, close, stop):
    if arm in ("U", "R"):
        return stop
    if arm in ("A", "B"):
        return ORIGINAL(arm, price, close, stop)
    if close <= price:
        return stop
    return max(stop, round(float(price * {"C": 0.97, "D": 0.98}[arm]), 2))


def perturb(req):
    weak = req.widening & req.votes.isin([1, 2])
    np.testing.assert_allclose(req.A[weak], req.normal[weak] * 0.5, atol=1e-12, rtol=0)
    return req.assign(U=req.A.mask(weak, req.normal * 0.45), R=req.A.mask(weak, req.normal * 0.55), C=req.A, D=req.A)


def main():
    hashes = {}
    for file in ("signals.csv", "requests.csv", "daily.csv", "orders.csv", "sensitivity.csv"):
        key = (base.DOC / file).as_posix()
        if digest(Path(key)) != json.loads((base.DOC / "manifest.json").read_bytes())["sha256"][key]:
            raise ValueError(key)
        hashes[key] = digest(Path(key))
    req = perturb(base.read("requests"))
    with threadpool_limits(limits=1), patch.multiple(base, ARMS=tuple(LABELS), revised=revised):
        m, raw = base.old.r.inputs()
        data = base.replay(m, raw, base.read("signals"), req)
        daily = pd.DataFrame(data["daily"])
        for name in ("daily", "orders"):

            def controls(df):
                return df.loc[df.arm.isin(["A", "B"])].reset_index(drop=True).fillna({"previous": "", "held": ""})

            ref = controls(base.read(name))
            pd.testing.assert_frame_equal(controls(pd.DataFrame(data[name]))[ref.columns], ref, rtol=0, atol=1e-7)
        frame = check.prior.base.prefixes(daily)
    frame["label"] = frame.arm.map(LABELS)
    rows = []
    for bp, g in frame.groupby("bp"):
        short = g[g.sessions == 40].pivot(index="offset", columns="arm", values="end")
        long = g[g.sessions == 178].set_index("arm")
        if len(short) != 139 or short.isna().any().any():
            raise ValueError("Missing launches")
        for arm, label in LABELS.items():
            ref = "A" if arm in "AUR" else "B"
            gap = short[arm] - short[ref]
            rows.append(
                {
                    "bp": bp,
                    "label": label,
                    "ref": LABELS[ref],
                    "end": long.loc[arm, "end"],
                    "dd": long.loc[arm, "dd"],
                    "gap": long.loc[arm, "end"] - long.loc[ref, "end"],
                    "wins": int(gap.gt(0).sum()),
                    "ties": int(gap.eq(0).sum()),
                    "losses": int(gap.lt(0).sum()),
                    "median": gap.median(),
                    "median_abs": gap.abs().median(),
                    "p90_abs": gap.abs().quantile(0.9),
                }
            )
    summary = pd.DataFrame(rows)
    print(summary.round(3).to_string(index=False))
    for name, table in (("stress_horizons", frame), ("stress", summary)):
        path = DOC / f"{name}.csv"
        table.to_csv(path, index=False)
        hashes[path.as_posix()] = digest(path)
    for path in (DOC / "sensibilite.md", Path("scripts/research/us_e110_stress.py")):
        hashes[path.as_posix()] = digest(path)
    (DOC / "stress.json").write_text(json.dumps(hashes, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
