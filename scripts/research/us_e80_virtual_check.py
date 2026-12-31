"""Verify E80 prospective selection against the sealed E49 replay, without publication."""

import numpy as np
import pandas as pd

from scripts.research.us_e80_train import DOC, KEY, p, src
from service.q051_paper import e80


def main():
    x = pd.read_csv(DOC / "predictions.csv", parse_dates=["trade_date", "available"], float_precision="round_trip")
    features = pd.read_parquet(src.OUT / "features.parquet")
    f = x.merge(features, on=KEY, validate="1:1", suffixes=("", "_ref"))
    np.testing.assert_allclose(e80.predict(f), f.C, atol=1e-12, rtol=0)
    plans = pd.read_csv(DOC / "selections.csv", parse_dates=["trade_date"])
    w = pd.read_csv(DOC / "reliability.csv").weight_C
    memory = {}
    ranks = src.ranks()
    cal = pd.read_parquet(p.BENCH).date
    for i, day in enumerate(sorted(x.trade_date.unique())):
        pool, k = e80.population(ranks[ranks.date == day], day.date())
        out = x[x.available.eq(day)].set_index("symbol").y.dropna()
        scores = x[x.trade_date.eq(day)].set_index("symbol").C.loc[pool.symbol].values
        slates, memory = e80.select(pool, k, cal[cal <= day].dt.date.tolist(), memory, scores, out.to_dict())
        np.testing.assert_allclose(memory["weight"], w[i], atol=1e-12, rtol=0)
        for arm, slate in slates.items():
            ref = plans[plans.trade_date.eq(day) & plans.arm.eq(arm)]
            if ref.symbol.tolist() != slate.symbol.tolist():
                raise ValueError((day, arm))
    print("Predictions", len(f), "slates", 2 * len(w))
    # Independently recompute live features with raw bars cut at the signal close.
    day = x.trade_date.max()
    ref = x[x.trade_date == day].set_index("symbol")
    benchmark = pd.read_parquet(p.BENCH)
    benchmark = benchmark[benchmark.date <= day]
    calendar = pd.DatetimeIndex(benchmark.date)
    splits = pd.read_csv(p.SPLITS, parse_dates=["event_ex_date"]).groupby("symbol").event_ex_date.unique().to_dict()
    events = e80.load_security_discontinuities()
    live = {}
    for path in sorted(p.ROOT.glob("chunks/*/bars.parquet")):
        bars = pd.read_parquet(path, filters=[("date", "<=", day), ("symbol", "in", ref.index.tolist())])
        for symbol, g in bars.groupby("symbol", observed=True):
            live[symbol], _ = e80.measure(g, benchmark, calendar, events.get(symbol, ()), splits.get(symbol, ()), True)
    check = pd.DataFrame.from_dict(live, orient="index").loc[ref.index]
    np.testing.assert_allclose(e80.predict(check), ref.C, atol=1e-10, rtol=0)
    print("Last day", len(check))


if __name__ == "__main__":
    main()
