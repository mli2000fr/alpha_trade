"""E127 · Rejouer les 32 comptes dans des dossiers indépendants du service."""
import sys
from unittest.mock import patch

import lightgbm as lgb
import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from scripts.research import us_e126_replay as e126
from scripts.research import us_virtual30_overlays as overlays
from scripts.research.us_e127_data import DATES, EXCLUDED, KEY, ROOTS, WORK, data, read
from scripts.research.us_virtual30_slates import form_slates
from service.q051_paper import virtual_p2

sim = e126.sim
COLS = ["e26", "cap33", "pct126", "E42", "E43"]


def inputs(arm, *, allocation_root=None, benchmark=None):
    folder, root = WORK / arm, ROOTS[arm]
    x = pd.read_parquet(folder / "top.parquet").sort_values(["date", "oracle_rank"])
    ranks = pd.read_parquet(folder / "ranks.parquet", columns=KEY + ["oracle_rank"])
    assert not x.symbol.isin(EXCLUDED).any()
    # E53 utilise le même ancien modèle P2 dans les deux bras, sur chaque nouvelle sélection.
    weights = virtual_p2.resolve_model(data.ROOTS["2320eb"], DATES[0].date())
    virtual_p2.predict(pd.DataFrame(), DATES[0].date(), weights=weights)
    legacy = read(weights[0])
    assert pd.Timestamp(legacy["known"]) < x.date.min()
    z = x.loc[x.selected, data.BASE + ["oracle_rank"]]
    preds = pd.DataFrame(index=z.index)
    for h, weights in legacy["models"].items():
        m = lgb.Booster(model_str=weights)
        assert m.feature_name() == z.columns.tolist()
        preds[h] = m.predict(z, num_threads=1)
    x["p2_score"] = np.nan
    for _, g in preds.groupby(x.date):
        x.loc[g.index, "p2_score"] = virtual_p2.joint_score(g)
    x = data.annual(x.copy(), 2026, root_2026=allocation_root or root)
    x[COLS] = np.nan
    x.to_parquet(folder / "scores.parquet", index=False)
    reference = pd.read_parquet(data.OUT / "scores.parquet",
                                filters=[("date", ">=", pd.Timestamp("2025-09-01")),
                                         ("date", "<", DATES[0])])
    history = pd.concat([reference, x], ignore_index=True)
    slates = form_slates(history, pd.read_parquet(folder / "close.parquet", columns=["SPY"]).index)
    slates = slates[slates.date >= DATES[0]]
    base = slates[slates.signal == "base"]
    assert base.old_score.notna().all()
    assert set(map(tuple, base[KEY].values)) == set(map(tuple, x.loc[x.selected, KEY].values))
    previous = pd.read_parquet(data.OUT / "slates.parquet", filters=[("date", "<", DATES[0])])
    previous = previous[~previous.symbol.isin(EXCLUDED)]
    pd.concat([previous, slates], ignore_index=True).to_parquet(folder / "slates.parquet", index=False)

    p = sim.b.Prices({c: pd.read_parquet(folder / f"{c}.parquet") for c in ("open", "low", "close")})
    sec = overlays.accounts(x)
    overlays.update_sec(x, p, sec)
    with patch.object(overlays, "OUT", folder), patch.object(overlays, "ROOT", root):
        updated = overlays.new_year(x, sec, ranks=ranks, panel_root=ROOTS["candidat"], benchmark=benchmark or WORK / "spy.parquet")
    x = x.set_index(KEY)
    x.update(updated.set_index(KEY))
    assert x.loc[x.selected, ["e26", "cap33", "E42", "E43"]].notna().all().all()
    old = pd.read_parquet(data.OUT / "enhanced.parquet", columns=KEY + COLS, filters=[("date", "<", DATES[0])])
    all_inputs = pd.concat([old, x.reset_index()[KEY + COLS]], ignore_index=True)
    assert not all_inputs.duplicated(KEY).any()
    all_inputs.to_parquet(folder / "enhanced.parquet", index=False)
    print("Indicateurs", arm, len(base), len(slates), flush=True)


def replay(arm, case):
    folder = WORK / arm
    start = "2026-01-02" if case == "depart2026" else "2021-01-04"
    assert case in {"principal", "depart2026", "daily", "sans_snex"}
    origin = sim.get_slates
    last = pd.read_parquet(folder / "scores.parquet", columns=["date"]).date.max()

    def signals(prices):
        days = origin(prices)
        for day in list(days):
            if day < pd.Timestamp(start):
                del days[day]
            elif case == "sans_snex" and day >= pd.Timestamp("2026-06-09"):
                for name, rows in days[day].items():
                    days[day][name] = [r for r in rows if r.symbol != "SNEX"]
        return days

    with (sim.profile_scope("q051_b_witness_v1"), patch.object(sim, "OUT", folder),
          patch.object(e126, "CACHE", folder), patch.object(sim, "get_slates", signals)):
        if case == "daily":
            with patch.object(sim, "tapes", lambda *args: {}):
                sim.run(case, start)
                e126.extra(case, start=start, last=last)
        else:
            sim.run(case, start)
            e126.extra(case, start=start, last=last)


if __name__ == "__main__":
    with threadpool_limits(limits=1):
        if sys.argv[2] == "inputs":
            inputs(sys.argv[1])
        else:
            replay(sys.argv[1], sys.argv[2])
