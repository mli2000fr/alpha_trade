"""E109. Measure price action before the open and count unique prior replacement events."""

import json
from pathlib import Path

import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from scripts.research import us_e108_replay as prior
from scripts.research.us_e108_replay import e, old

DOC = Path("doc/backtesting/us_e109_rebond_20261230")
ARMS = tuple("TRABCD")
FLAGS = {"A": "correction", "B": "turn", "C": "relative", "D": "combined"}
FEATURES = [
    "anchor",
    "available_price",
    "absence",
    "eve",
    "today",
    "spy_absence",
    "spy_today",
    "rel_before",
    "rel_today",
    "recovery",
    *FLAGS.values(),
]
KEYS = ["entry", "signal", "symbol", "gap"]


def read(name, folder=DOC):
    return prior.read(name, folder)


def returns(prices, i, gap, symbol):
    col = prices.cols[symbol]
    closes = prices.close[i - gap - 2 : i, col]
    split = prices.split[i - gap - 1 : i, col]
    if len(closes) != gap + 2 or len(split) != gap + 1:
        raise ValueError("Incomplete price window")
    if not np.isfinite(closes).all() or not np.isfinite(split).all() or min(closes) <= 0 or min(split) <= 0:
        return None
    return closes[1:] / closes[:-1] * split


def describe(prices, entry, signal, symbol, gap):
    i = prices.dates.get_loc(pd.Timestamp(entry))
    if gap not in range(2, 6) or i < gap + 2 or str(prices.dates[i - 1].date()) != signal:
        raise ValueError("Invalid signal calendar")
    row = {
        "anchor": str(prices.dates[i - gap - 2].date()),
        "available_price": False,
        **dict.fromkeys(FLAGS.values(), False),
    }
    stock = returns(prices, i, gap, symbol)
    spy = returns(prices, i, gap, "SPY")
    if stock is None or spy is None:
        return row
    before = stock[:-1].prod()
    market = spy[:-1].prod()
    relative = (before / market) ** (1 / gap)
    last = stock[-1] / spy[-1]
    tol = 1e-12
    correction = before < 1 - tol
    turn = stock[-2] <= 1 + tol and stock[-1] > 1 + tol
    stronger = last > max(1, relative) + tol
    row.update(
        available_price=True,
        absence=before - 1,
        eve=stock[-2] - 1,
        today=stock[-1] - 1,
        spy_absence=market - 1,
        spy_today=spy[-1] - 1,
        rel_before=relative - 1,
        rel_today=last - 1,
        recovery=before * (stock[-1] - 1) / (1 - before) if correction else np.nan,
        correction=correction,
        turn=turn,
        relative=stronger,
        combined=correction and turn and stronger,
    )
    return row


def enrich(prices, req):
    keys = req.loc[req.back, KEYS].drop_duplicates()
    records = []
    for row in keys.itertuples(index=False):
        records.append(describe(prices, row.entry, row.signal, row.symbol, int(row.gap)))
    detail = keys.reset_index(drop=True).join(pd.DataFrame(records))
    r = req.merge(detail.assign(back=True), on=[*KEYS, "back"], how="left", validate="many_to_one")
    if not r.anchor.notna().equals(r.back):
        raise ValueError("Return history mismatch")
    for col in ["available_price", *FLAGS.values()]:
        r[col] = r[col].eq(True)
    r["T"] = r["R"] = r.A
    r["scale_T"] = 1.0
    r["scale_R"] = r.size_B
    for arm, flag in FLAGS.items():
        r["scale_" + arm] = np.where((r.observed < 7) | (r.back & r[flag]), 1.0, 0.75)
    return r


def events(req):
    buys = (
        read("replacements", prior.DOC)
        .query("arm=='A' and filled and back")
        .rename(columns={"entry": "origin_entry", "date": "entry"})
    )
    keys = ["bp", "offset", "entry", "symbol"]
    lots = read("lots", prior.DOC).query("arm=='A'")
    frame = buys.merge(lots[keys + ["buy"]], on=keys, validate="one_to_one").merge(
        req[keys + FEATURES], on=keys, validate="one_to_one"
    )
    if len(frame) != len(buys) or not frame.anchor.notna().all():
        raise ValueError("Unmatched original buys")
    frame["net_return"] = frame.pnl / (frame.shares * frame.buy)
    frame["closed"] = frame.pnl.notna()
    group = ["bp", "entry", "symbol"]
    if frame.groupby(group)[["gap", *FLAGS.values()]].nunique().gt(1).any().any():
        raise ValueError("Conflicting pre-entry features")
    frame["occurrences"] = frame.groupby(group).symbol.transform("size")
    return frame.sort_values(["closed", "offset"], ascending=[False, True]).drop_duplicates(group).sort_values(group)


def summarize(frame):
    rows = []
    for bp, g in frame.groupby("bp"):
        for trial, z in [("all", g), ("symbols", g[~g.symbol.isin(["INTU", "TSEM"])])]:
            for name, col in {"R": None, **FLAGS}.items():
                for selected in [True, False] if col else [True]:
                    subset = z if col is None else z[z[col] == selected]
                    r = subset.net_return.dropna()
                    rows.append(
                        {
                            "bp": bp,
                            "trial": trial,
                            "arm": name,
                            "selected": selected,
                            "events": len(subset),
                            "closed": len(r),
                            "wins": int(r.gt(0).sum()),
                            "mean": r.mean(),
                            "median": r.median(),
                        }
                    )
    return pd.DataFrame(rows)


def main():
    manifest = prior.DOC / "manifest.json"
    files = [
        manifest,
        DOC / "protocole.md",
        Path("scripts/research/us_e109_signals.py"),
        Path("scripts/research/us_e108_replay.py"),
    ]
    for name, value in json.loads(manifest.read_bytes())["sha256"].items():
        if e.digest(Path(name)) != value:
            raise ValueError(name)
    with threadpool_limits(limits=1):
        m, _ = old.r.inputs()
        req = enrich(m.prices, read("requests", prior.DOC))
    selected = events(req)
    summary = summarize(selected)
    for name, frame in {
        "requests": req,
        "signals": read("signals", prior.DOC),
        "events": selected,
        "frequency": summary,
    }.items():
        path = DOC / f"{name}.csv"
        frame.to_csv(path, index=False)
        files.append(path)
    report = {
        "missing": int((req.back & ~req.available_price).sum()),
        "sha256": {p.as_posix(): e.digest(p) for p in files},
    }
    (DOC / "signals.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(report["missing"], summary.query("selected and bp==8").round(5).to_string(index=False))


if __name__ == "__main__":
    main()
