"""E25. Reconstruct as-reported comparisons from cached SEC companyfacts only."""

from collections import defaultdict
from datetime import date
from hashlib import sha256
from pathlib import Path

import orjson
import pandas as pd

from modelFactory.oracle.security_continuity import load_security_discontinuities
from scripts.research import us_e24_horizons as h

DOC = Path("doc/backtesting/us_e25_fondamentaux_20261226")
OUT = h.OUT.parents[1] / "us_e25_fondamentaux/20261226-v1"
CACHE = Path("artifacts/sec_cache")
SALES = (
    "RevenueFromContractWithCustomerExcludingAssessedTax",
    "Revenues",
    "SalesRevenueNet",
    "RevenueFromContractWithCustomerIncludingAssessedTax",
)
INCOME = "OperatingIncomeLoss"


def comparisons(facts, floor="1900-01-01"):
    reports = defaultdict(lambda: defaultdict(lambda: defaultdict(set)))
    for tag in (*SALES, INCOME):
        for f in facts.get(tag, {}).get("units", {}).get("USD", []):
            if f["form"] not in ("10-K", "10-Q") or f["filed"] < "2020-01-01" or "start" not in f:
                continue
            key = f["filed"], f["form"], f["accn"]
            start, end = date.fromisoformat(f["start"]), date.fromisoformat(f["end"])
            if f["start"] >= floor and end <= date.fromisoformat(f["filed"]):
                reports[key][tag][start, end].add(f["val"])
    for (filed, form, accn), data in reports.items():
        report = {"filed": filed, "form": form, "accn": accn}
        last = max(e for tag in data.values() for _, e in tag)
        length = 91 if form == "10-Q" else 365

        def usable(pair, tag, data=data, length=length):
            a, b = pair
            return abs((b - a).days + 1 - length) <= 15 and len(data[tag][pair]) == 1

        if (date.fromisoformat(filed) - last).days <= 120:
            for tag in SALES:
                pairs = [p for p in data[tag].keys() & data[INCOME].keys() if usable(p, tag) and usable(p, INCOME)]
                matches = [
                    (p, q)
                    for p in pairs
                    for q in pairs
                    if p[1] == last
                    and all(350 <= (i - j).days <= 380 for i, j in zip(p, q, strict=True))
                    and abs((p[1] - p[0] - (q[1] - q[0])).days) <= 8
                ]
                if len(matches) != 1:
                    continue
                p, q = matches[0]
                s, s0, i, i0 = [next(iter(data[t][k])) for t in (tag, INCOME) for k in (p, q)]
                if min(s, s0) <= 0:
                    continue
                report.update(
                    start=p[0],
                    end=p[1],
                    prior_start=q[0],
                    prior_end=q[1],
                    tag=tag,
                    sales=s,
                    prior_sales=s0,
                    income=i,
                    prior_income=i0,
                    sales_yoy=s / s0 - 1,
                    margin=i / s,
                    margin_delta=i / s - i0 / s0,
                )
                break
        yield report


def extract():
    DOC.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    symbols = sorted(h.prev.inputs().symbol.unique())
    ciks = defaultdict(set)
    for r in orjson.loads((CACHE / "company_tickers.json").read_bytes()).values():
        ciks[r["ticker"]].add(int(r["cik_str"]))
    breaks = load_security_discontinuities()
    rows, log = [], []
    for n, s in enumerate(symbols):
        if n % 100 == 0:
            print(n, len(symbols), flush=True)
        record = {"symbol": s, "status": "mapping"}
        log.append(record)
        if len(ciks[s]) != 1:
            continue
        cik = next(iter(ciks[s]))
        file = CACHE / f"companyfacts/CIK{cik:010d}.json"
        record.update(cik=str(cik), status="absent")
        if not file.exists():
            continue
        raw = file.read_bytes()
        payload = orjson.loads(raw)
        if int(payload["cik"]) != cik:
            raise ValueError(s)
        floor = breaks[s][-1].first_successor_date.date().isoformat() if s in breaks else "1900-01-01"
        record.update(status="read", sha256=sha256(raw).hexdigest(), floor=floor)
        rows.extend(dict(symbol=s, **r) for r in comparisons(payload["facts"].get("us-gaap", {}), floor))
    sources = pd.DataFrame(log)
    snapshot = OUT / "sources.csv"
    if snapshot.exists():
        pd.testing.assert_frame_equal(
            sources.fillna(""), pd.read_csv(snapshot, dtype=str, keep_default_na=False).reindex(columns=sources.columns)
        )
    else:
        sources.to_csv(snapshot, index=False)
    reports = pd.DataFrame(rows).sort_values(["filed", "symbol", "accn"])
    reports["filed"] = pd.to_datetime(reports.filed)
    reports.to_parquet(OUT / "reports.parquet", index=False)
    print(OUT, len(reports), reports.margin.count(), reports.symbol.nunique())


if __name__ == "__main__":
    extract()
