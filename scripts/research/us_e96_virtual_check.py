"""Compare live sizing with all archived requests, truncating prices at each signal."""

from types import SimpleNamespace

import numpy as np
import pandas as pd

from scripts.research.us_e96_replay import DAY, GROUP, e, old, prior, read, source
from service.q051_paper import e96


def main():
    m, _ = old.r.inputs()
    p = m.prices
    groups = dict(tuple(read("pilots", source.DOC).groupby(GROUP)))
    r = read("requests")
    frozen = read("requests", prior.DOC)
    np.testing.assert_array_equal(r[DAY + ["symbol"]], frozen[DAY + ["symbol"]])
    r["normal"] = frozen.normal
    plans = dict(tuple(r.sort_values("rank").groupby(DAY)))
    n = targets = 0
    for key, signals in read("signals").groupby(GROUP):
        marks = [[20000.0] * 5]
        for row, nav in zip(signals.itertuples(), groups[key][list(e.SOLO)].values, strict=True):
            i = p.dates.get_loc(pd.Timestamp(row.signal)) + 1
            if str(p.dates[i].date()) != row.entry:
                raise ValueError("Wrong date")
            prices = SimpleNamespace(cols=p.cols, close=p.close[:i], split=p.split[:i])
            frame = plans.get((*key, row.entry), r.iloc[:0]).set_index("symbol")
            sizes, status = e96.adjust(prices, marks, frame.R.to_dict(), frame.normal.to_dict())
            if status["alert"] != row.widening or list(sizes) != list(frame.index):
                raise ValueError("Unexpected alert or ranking")
            np.testing.assert_allclose(list(sizes.values()), frame.C, rtol=0, atol=1.0e-13)
            marks.append(nav.tolist())
            n += 1
            targets += len(sizes)
    if targets != len(r):
        raise ValueError("Incomplete coverage")
    print("Signals", n, "sizes", targets)


if __name__ == "__main__":
    main()
