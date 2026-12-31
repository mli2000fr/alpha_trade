"""Generate one causal proposal stream per pilot start, shared across E57 scenarios."""

import gzip
import json
from hashlib import sha256
from pathlib import Path

import pandas as pd

from scripts.research import us_e56_collective as e56
from scripts.research.us_e56_collective import prev

DOC = Path("doc/backtesting/us_e57_pilotes_20261227")
OUT = Path("artifacts/research/us_e57_pilotes/20261227-v1")
WARM_STARTS = 25
SPAN = 19


def calendar(m):
    windows = prev.intervals(pd.read_csv(prev.E52 / "coverage.csv", index_col="date", parse_dates=["date"]))
    a, b = windows["continuous"]
    dates = m.dates[(m.dates >= a) & (m.dates <= b)]
    return dates, dates.get_loc(windows["fresh"][0])


def generate(m, arm):
    dates, cut = calendar(m)
    eligibility = pd.read_csv(prev.DOC / "eligibility.csv", parse_dates=["trade_date"], float_precision="round_trip")
    changes = {
        day: g.set_index("symbol").adjusted.to_dict()
        for day, g in eligibility[eligibility.arm == arm].groupby("trade_date")
    }
    n = len(dates) - 1
    paths = {}
    for i in range(n - prev.HORIZON + 1 + SPAN):
        if i < WARM_STARTS + SPAN or cut <= i <= cut + SPAN:
            end = n
        elif i <= cut - prev.HORIZON + SPAN:
            end = min(i + prev.HORIZON, cut)
        elif i >= cut:
            end = min(i + prev.HORIZON, n)
        else:
            continue
        days = prev.days_for(m, arm, dates[i], dates[end])
        if [d.signal for d in days] != list(dates[i:end]):
            raise ValueError("Pilot calendar")
        paths[str(days[0].day)] = prev.guides(days, changes)
        if i % 20 == 0:
            print(arm, i, flush=True)
    data = {"arm": arm, "dates": [str(d.date()) for d in dates], "paths": paths}
    target = OUT / f"{arm}.json.gz"
    target.write_bytes(gzip.compress(json.dumps(data, allow_nan=False).encode(), mtime=0))
    print(arm, len(paths), sha256(target.read_bytes()).hexdigest(), flush=True)


def main():
    prev.verify_sources()
    for folder in (prev.DOC, e56.e55.DOC, e56.DOC):
        for path, digest in json.loads((folder / "manifest.json").read_bytes())["sha256"].items():
            if sha256(Path(path).read_bytes()).hexdigest() != digest:
                raise ValueError(f"Source changed: {path}")
    OUT.mkdir(parents=True, exist_ok=True)
    m = prev.market()
    for arm in ("E49", "hybrid"):
        generate(m, arm)


if __name__ == "__main__":
    main()
