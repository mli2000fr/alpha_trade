"""E133 · Contrôle croisé sans ajustement des quatre changements de lot."""
import itertools
import shutil
import sys
from unittest.mock import patch

import joblib
import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from scripts.research.us_e133_scores import E131, ev, p2, predict, save, ROOTS, KEY, digest
from scripts.research.us_e133_report import load, shapley, B29
from scripts.research.us_e133_replay import SOURCE, DOC, WORK, replay, daily_slates

# M changes the Oracle and the individual heads together. S shortens the list.
# V switches expected value. P switches all three P2 heads.
AXES = ("M", "S", "V", "P")


def folder(subset):
    if "M" not in subset:
        if subset in ("", "S"):
            return E131, "temoin163" if subset == "S" else "reference"
        return WORK, "ref_" + subset
    return {"M": (SOURCE, "T"), "MV": (SOURCE,"EV"), "MP": (SOURCE,"P2"),
            "MVP": (SOURCE, "C"), "MS": (WORK,"oldEV_old163"), "MSP": (WORK,"oldEV_new163"),
            "MSV": (WORK,"old163"), "MSVP": (E131,"candidat")}[subset]


def prepare(subset):
    directory, name = folder(subset)
    assert name.startswith("ref_")
    src = E131 / ("temoin163" if "S" in subset else "reference")
    target = directory / name
    target.mkdir(parents=True, exist_ok=True)
    slates = daily_slates(src)
    top = pd.read_parquet(src / "top.parquet")
    for label in ("reference", "candidat"):
        root = ROOTS[label]
        manifest = ev.load_manifest(root)
        row = next(m for m in manifest["models"] if m["year"] == 2026)
        weights = root / row["file"]
        assert digest(weights) == row["sha256"] and pd.Timestamp(row["available"]) < top.date.min()
        scores = predict(root, top)
        scores["ev"] = ev.score(joblib.load(weights), top).ev
        scores = slates[KEY].merge(scores,on=KEY,validate="m:1")
        cols = ["ev", *p2.HEADS]
        assert scores[cols].notna().all().all()
        if root == ROOTS["reference"]:
            np.testing.assert_allclose(slates[cols],scores[cols],rtol=0,atol=1e-12)
    if "V" in subset:
        slates["ev"] = scores.ev.to_numpy()
    if "P" in subset:
        slates[list(p2.HEADS)] = scores[list(p2.HEADS)].to_numpy()
    slates.to_parquet(target/"slates.parquet",index=False)
    for field in ("open","low","close","enhanced"):
        shutil.copyfile(src/f"{field}.parquet", target/f"{field}.parquet")
    with patch.object(replay,"WORK",WORK):
        for case in replay.CASES:
            replay.run(name,case)


def report():
    views, attribution, marginal = [], [], []
    for case, capital in replay.CASES.items():
        values = {}
        for n in range(5):
            for subset in itertools.combinations(AXES,n):
                code = "".join(subset)
                root, name = folder(code)
                _, stats, _ = load(root, name, case, capital)
                values[code or "old"] = stats.final
        frame = pd.DataFrame(values)
        effects = shapley(frame, codes=AXES)
        effects["total"] = frame.MSVP - frame.old
        views.append(frame.assign(scenario=case).reset_index())
        attribution.append(effects.assign(scenario=case).reset_index())
        for component in AXES:
            for n in range(4):
                for rest in itertools.combinations([c for c in AXES if c != component],n):
                    before = "".join(rest) or "old"
                    after = "".join(k for k in AXES if k == component or k in rest)
                    gap = values[after]-values[before]
                    marginal.append(dict(scenario=case,composante=component,avant=before,apres=after,
                        b29_avant=values[before][B29],b29_apres=values[after][B29],ecart_b29=gap[B29],
                        mediane=gap.median(),mieux=(gap>.005).sum(),pire=(gap<-.005).sum()))
        print(case, effects.loc[B29].round(2).to_dict())
    save(pd.concat(views),"lots_16")
    save(pd.concat(attribution),"attribution_lots")
    save(pd.DataFrame(marginal),"effets_conditionnels")


if __name__ == "__main__":
    with threadpool_limits(limits=1):
        for item in sys.argv[1:]:
            if item == "report":
                report()
            else:
                prepare(item)
