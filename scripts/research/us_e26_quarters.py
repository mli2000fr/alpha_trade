"""E26. Isolate current and comparative quarters from the SEC filings used by E25."""

import json
from collections import defaultdict
from datetime import date, timedelta
from pathlib import Path

import orjson
import pandas as pd

from scripts.research import us_e25_sec as old

DOC = Path("doc/backtesting/us_e26_trimestres_20261226")
OUT = old.OUT.parents[1] / "us_e26_trimestres/20261226-v1"
CFO = "NetCashProvidedByUsedInOperatingActivities"
KEYS = ["symbol", "filed", "accn"]
FIELDS = ["growth", "op_margin", "op_change", "cash_margin", "cash_change"]
LAGS = [f"{k}_lag{i}" for i in [1, 2] for k in FIELDS]
DELTAS = ["acceleration", "margin_trend", "cash_trend"]


def verify():
    hashes = json.loads((old.DOC / "manifest.json").read_bytes())["hashes"]
    for name in ("sources.csv", "reports.parquet", "scores.parquet", "equity.csv", "purchases.parquet"):
        path = old.OUT / name
        if old.h.digest(path) != hashes[str(path)]:
            raise ValueError(f"Changed E25 file {name}")


def cumulative(facts, rows, floor):
    # A unique pair of year-to-date windows, with identical boundaries across all three tags.
    values = defaultdict(lambda: defaultdict(set))
    for tag in (*old.SALES, old.INCOME, CFO):
        for x in facts.get(tag, {}).get("units", {}).get("USD", []):
            if x["form"] not in ("10-K", "10-Q") or x["filed"] < "2020-01-01" or x.get("start", "") < floor:
                continue
            key = x["accn"], x["filed"], x["form"]
            values[key][tag, x["start"], x["end"]].add((x["val"], x.get("fp")))
    for r in rows:
        if pd.isna(r.tag):
            continue
        data = values[r.accn, str(r.filed.date()), r.form]

        def find(end, data=data, r=r):
            options = []
            for tag, a, b in data:
                if tag != CFO or b != str(end):
                    continue
                triples = [data.get((k, a, b), set()) for k in (r.tag, old.INCOME, CFO)]
                if any(len(x) != 1 for x in triples):
                    continue
                vals, fp = zip(*(next(iter(x)) for x in triples), strict=True)
                q = {"Q1": 1, "Q2": 2, "Q3": 3, "FY": 4}.get(fp[0])
                start = date.fromisoformat(a)
                if (
                    q
                    and len(set(fp)) == 1
                    and (q == 4) == (r.form == "10-K")
                    and abs((end - start).days + 1 - q * 91) <= 15
                ):
                    options.append((q, start, *vals))
            return options[0] if len(options) == 1 else None

        a, b = find(r.end), find(r.prior_end)
        if a and b and a[0] == b[0] and 350 <= (a[1] - b[1]).days <= 380:
            yield r.accn, (a, b)


def isolate(r, prev, totals):
    if r.accn not in totals:
        return None
    a, b = totals[r.accn]
    q = a[0]
    if q != 1:
        if prev is None or prev.accn not in totals or prev.filed >= r.filed or prev.tag != r.tag:
            return None
        c, d = totals[prev.accn]
        if c[0] != q - 1 or (a[1], b[1]) != (c[1], d[1]):
            return None
        start, prior = prev.end + timedelta(days=1), prev.prior_end + timedelta(days=1)
    else:
        c = d = (None, None, 0, 0, 0)
        start, prior = a[1], b[1]
    if not all(76 <= (e - s).days + 1 <= 106 for e, s in [(r.end, start), (r.prior_end, prior)]):
        return None
    if abs((r.end - start).days - (r.prior_end - prior).days) > 8:
        return None
    sales, op, cash = [a[i] - c[i] for i in (2, 3, 4)]
    s0, o0, f0 = [b[i] - d[i] for i in (2, 3, 4)]
    if min(sales, s0) <= 0:
        return None
    if q != 4:
        if (start, prior) != (r.start, r.prior_start):
            return None
        # Reject changes of vintage or rounding beyond 0.1% of sales.
        if any(
            abs(x - y) > 0.001 * scale
            for x, y, scale in [
                (sales, r.sales, sales),
                (s0, r.prior_sales, s0),
                (op, r.income, sales),
                (o0, r.prior_income, s0),
            ]
        ):
            return None
        sales, s0, op, o0 = r.sales, r.prior_sales, r.income, r.prior_income
    return {
        "q": q,
        "start": start,
        "end": r.end,
        "prior_start": prior,
        "prior_end": r.prior_end,
        "tag": r.tag,
        "sales": sales,
        "op": op,
        "cash": cash,
        "prior_sales": s0,
        "prior_op": o0,
        "prior_cash": f0,
        "growth": sales / s0 - 1,
        "op_margin": op / sales,
        "op_change": op / sales - o0 / s0,
        "cash_margin": cash / sales,
        "cash_change": cash / sales - f0 / s0,
    }


def trajectories(rows, totals):
    history = []
    prev = None
    for r in rows:
        z = None if r.duplicate else isolate(r, prev, totals)
        prev = None if r.duplicate else r
        if not z:
            history.clear()
            continue
        z.update(symbol=r.symbol, filed=r.filed, accn=r.accn)
        if history:
            last = history[-1]
            if (
                r.filed <= last["filed"]
                or z["q"] != last["q"] % 4 + 1
                or z["tag"] != last["tag"]
                or any(z[k + "start"] != last[k + "end"] + timedelta(days=1) for k in ("", "prior_"))
            ):
                history.clear()
        if len(history) >= 2:
            for i in (1, 2):
                for k in (*FIELDS, "accn", "filed"):
                    z[f"{k}_lag{i}"] = history[-i][k]
            for k, feature in zip(DELTAS, ["growth", "op_change", "cash_change"], strict=True):
                z[k] = z[feature] - z[feature + "_lag1"]
        history.append(z)
        yield z


def extract():
    verify()
    DOC.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    reports = pd.read_parquet(old.OUT / "reports.parquet")
    reports["duplicate"] = reports.duplicated(["symbol", "filed"], keep=False)
    sources = pd.read_csv(old.OUT / "sources.csv", dtype=str).set_index("symbol")
    result = []
    for symbol, group in reports.groupby("symbol"):
        src = sources.loc[symbol]
        file = old.CACHE / f"companyfacts/CIK{int(src.cik):010d}.json"
        raw = file.read_bytes()
        if old.sha256(raw).hexdigest() != src.sha256:
            raise ValueError(f"Different SEC vintage {symbol}")
        facts = orjson.loads(raw)["facts"]["us-gaap"]
        rows = list(group.sort_values("filed").itertuples())
        totals = dict(cumulative(facts, rows, src.floor))
        result.extend(trajectories(rows, totals))
    table = pd.DataFrame(result)
    valid = table.dropna(subset=LAGS)
    print(len(table), len(valid), valid.symbol.nunique(), valid.q.value_counts())
    table.to_parquet(OUT / "quarters.parquet", index=False)


if __name__ == "__main__":
    extract()
