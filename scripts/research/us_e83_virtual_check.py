"""Offline parity of the five prospective pilots with archived E82, E83 and E87 decisions."""

import numpy as np
import pandas as pd

from scripts.research import us_e82_selection as src
from scripts.research import us_e83_replay as a
from scripts.research import us_e87_replay as b
from service.q051_paper import e80, e83


def main():
    def read(folder, name):
        return pd.read_csv(folder / (name + ".csv"), float_precision="round_trip")

    x = read(src.DOC, "predictions")
    x["trade_date"] = pd.to_datetime(x.trade_date)
    features = pd.read_parquet(src.old.base.src.OUT / "features.parquet")
    f = x.merge(features[[*src.KEY, *e80.BASE]], on=src.KEY, validate="1:1")
    if len(f) != len(x) or len(f) != 31079:
        raise ValueError("Incomplete features")
    names = list(e83.NAMES)
    scores = e83.predict(f.set_index("symbol"))
    np.testing.assert_allclose(scores, f[names], atol=1e-12, rtol=0)
    plans = read(src.DOC, "selections")
    ranks = src.old.base.src.ranks()
    for day, frame in f.groupby("trade_date"):
        pool, k = e80.population(ranks[ranks.date == day], day.date())
        slates = e83.select(pool, k, frame.set_index("symbol").loc[pool.symbol, names])
        for name, slate in slates.items():
            ref = plans[plans.trade_date.eq(str(day.date())) & plans.arm.eq(name)]
            if ref.symbol.tolist() != slate.symbol.tolist():
                raise ValueError((day, name, ref.symbol.tolist(), slate.symbol.tolist()))
    print("Predictions", len(f) * 5, "slates", 5 * f.trade_date.nunique())
    marks = [[20000] * 5]
    sleeves = read(a.DOC, "sleeves").query("period=='continuous' and bp==8 and arm=='A'")
    voices = read(a.DOC, "voices").query("period=='continuous' and bp==8 and arm=='D'")
    if len(voices) != 198:
        raise ValueError("Missing signals")
    for nav, target in zip(sleeves[names].values, voices[names].values, strict=True):
        np.testing.assert_allclose(e83.voices(marks), target, atol=1e-12, rtol=0)
        marks.append(nav)
    pilots = read(b.DOC, "pilots").query("offset==20 and bp==8")
    marks = [[20000] * 5]
    levels = [0] * 5
    if len(pilots) != 178:
        raise ValueError("Missing pilots")
    for nav, target in zip(pilots[names].values, pilots[["penalty_" + n for n in names]].values, strict=True):
        np.testing.assert_array_equal(np.array(levels) / 4, target)
        marks.append(nav)
        levels = e83.penalty(marks, levels)
    print("Voices", len(voices) * 5, "penalties", len(pilots) * 5)


if __name__ == "__main__":
    main()
