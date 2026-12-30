"""E58. Compare same-day confirmation and native sizing on the E49 universe."""

import gzip
import hashlib
import json
from collections import defaultdict
from copy import copy
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research import us_e57_pilots as e57
from scripts.research.us_e57_inputs import DOC as DOC57
from scripts.research.us_e57_inputs import prev
from scripts.research.us_e58_inputs import DOC, OUT, e50, e52
from service.q051_paper import pilot, virtual_p2

KEY = ["date", "symbol"]


def load_choices():
    def read(path):
        return (
            pd.read_csv(path, parse_dates=["date"], float_precision="round_trip")
            .set_index(KEY, verify_integrity=True)
            .sort_index()
        )

    for file, folder in (("choices.csv", e50.DOC), ("risk.csv", e50.e49.OUT)):
        frame, reference = read(OUT / file), read(folder / file)
        pd.testing.assert_frame_equal(frame.loc[: pd.Timestamp(e50.e49.LAST)], reference, atol=1e-9, rtol=0)
        if file == "choices.csv":
            choices = frame
        else:
            pd.testing.assert_index_equal(choices.index, frame.index)
            choices = choices.join(frame[["E42", "training", "train_last"]])
    quarter = choices.index.get_level_values("date").to_period("Q").start_time
    if not (pd.to_datetime(choices.train_last) < quarter).all():
        raise ValueError("Future E42 label")
    if not choices.E42.isin([0.5, 0.75, 1]).all() or not choices.e33.isin([0.25, 0.5, 0.75, 1]).all():
        raise ValueError("Invalid sizing")
    choices.to_csv(DOC / "choices.csv")
    return choices.to_dict("index")


def guide(days, changes, choices, rare=True):
    """E54 pre-open accounting with E37 reranking before the pilot fills its slots."""
    book = pilot.restore()
    history = []
    proposals = []
    for d in days:
        prices = copy(d.prices)
        for key in ("dates", "open", "close", "ret", "low", "split"):
            setattr(prices, key, getattr(prices, key)[: d.i])
        values = changes.get(d.signal, {s: r.p2_score for s, r in d.lookup.items()})
        if set(values) != set(d.lookup):
            raise ValueError("P2 eligibility")
        scores = {s: {"score": float(v)} for s, v in values.items() if pd.notna(v)}
        slate = d.slate[d.slate.symbol.isin(scores)]
        rarity = {s: v for s in scores if pd.notna(v := choices[d.signal, s]["rarity"])}
        plan = pilot.forecast(
            book, d.j, prices, d.day, slate, history, p2_scores=scores, rarity=rarity if rare else None
        )
        virtual_p2.adjust(plan, scores)
        proposals.append(
            {
                t["symbol"]: [
                    t["weight"] * t["coeff"]["P2"] * d.p4[t["symbol"]]["p4_factor"],
                    plan["ranking"].index(t["symbol"]) + 1,
                ]
                for t in plan["targets"]
            }
        )
        bought = book.settle(*d.inputs, {t["symbol"]: t["weight"] for t in plan["targets"]})
        history.extend((d.day, t["raw"]) for t in plan["targets"] if t["symbol"] in bought)
        book.orders.clear()
    return proposals


def blend(day, base, rare, choices):
    """The two size caps never introduce a new candidate or displace one."""
    plans = {"E37": {s: w for s, (w, _) in rare.items()}}
    for mode in ("E49", "half", "fixed75", "E33", "E42", "caps", "confirm", "E58"):
        plans[mode] = {}
    audit = []
    for s, (w, _) in base.items():
        info = choices[day, s]
        a, b, vote = info["e33"], info["E42"], int(s in rare)
        scale = (a + b + vote) / 3
        for mode, factor in {
            "E49": 1,
            "half": 0.5,
            "fixed75": 0.75,
            "E33": a,
            "E42": b,
            "caps": (a + b) / 2,
            "confirm": (1 + vote) / 2,
            "E58": scale,
        }.items():
            plans[mode][s] = w * factor
        audit.append(
            {
                "signal": day,
                "symbol": s,
                "weight": w,
                "e33": a,
                "e42": b,
                "confirmed": vote,
                "factor": scale,
                "rarity": info["rarity"],
                "reason33": info["reason33"],
            }
        )
    # E33 and E42 propose precisely the E49 list. Counting them as separate
    # ballots is a diagnostic of duplicated information, not the E58 rule.
    plans["duplicate"] = e57.combine([base, base, rare, base], 4)[0]
    return plans, audit


def replay():
    prev.verify_sources()
    for path, digest in json.loads((DOC57 / "manifest.json").read_bytes())["sha256"].items():
        if hashlib.sha256(Path(path).read_bytes()).hexdigest() != digest:
            raise ValueError(f"E57 source changed: {path}")
    choices = load_choices()
    m = prev.market()
    dates, cut = e57.calendar(m)
    raw = json.loads(gzip.decompress((e57.OUT / "E49.json.gz").read_bytes()))
    if raw["arm"] != "E49" or raw["dates"] != [str(d.date()) for d in dates]:
        raise ValueError("Incompatible pilot paths")
    paths = {i: raw["paths"][str(d.date())] for i, d in enumerate(dates[1:]) if str(d.date()) in raw["paths"]}
    eligibility = pd.read_csv(prev.DOC / "eligibility.csv", parse_dates=["trade_date"], float_precision="round_trip")
    changes = {
        day: g.set_index("symbol").adjusted.to_dict()
        for day, g in eligibility[eligibility.arm == "E49"].groupby("trade_date")
    }
    rows, equity, events, omissions = [], [], [], []
    n = len(dates) - 1
    for first in [0, cut, *range(1, 25)]:
        days = prev.days_for(m, "E49", dates[first], dates[-1])
        for d in days:
            d.spy_open = d.prices.close[d.i - 1, d.prices.cols["SPY"]]
        base = paths[first]
        if first in (0, cut) and guide(days, changes, choices, rare=False) != base:
            raise ValueError("E49 proposals differ from E57")
        rare = guide(days, changes, choices)
        policies, _ = e57.plans_at(paths, first, n, prev.e53.OFFSETS)
        plans = defaultdict(list, E55=policies["split"], E56=policies["rising"])
        for d, p, q in zip(days, base, rare, strict=True):
            daily, detail = blend(d.signal, p, q, choices)
            if first == 0:
                events.extend(detail)
            for mode, plan in daily.items():
                plans[mode].append(plan)
        spans = (
            [("continuous", n), ("reference", cut)]
            if first == 0
            else [("fresh" if first == cut else "offset", len(days))]
        )
        for period, size in spans:
            span = days[:size]
            edges = np.cumsum([0] + [d.inputs[4] for d in span])
            for bp in (8,) if period == "offset" else (8, 18):
                for mode, seq in plans.items():
                    bars, orders = prev.simulate(span, seq[:size], prev.TOTAL, bp)
                    buys = [t for t in orders if t["reason"] == "OPEN"]
                    rows.append(
                        dict(
                            period=period,
                            offset=first,
                            start=span[0].day,
                            last=span[-1].day,
                            bp=bp,
                            mode=mode,
                            buys=len(buys),
                            **prev.metrics(bars, edges, size),
                        )
                    )
                    if period == "continuous" and bp == 8:
                        equity.extend(
                            {"mode": mode, "date": d.day, "nav": v}
                            for d, v in zip(span, bars[edges[1:] - 1, 0], strict=True)
                        )
                        if mode == "E58":
                            pnl = defaultdict(float)
                            for o in orders:
                                if "pnl" in o:
                                    pnl[o["symbol"]] += o["pnl"]
                            omit = sorted((s for s, v in pnl.items() if v > 0), key=lambda s: (-pnl[s], s))[:3]
                if period == "continuous" and bp == 8:
                    for mode, seq in plans.items():
                        without = [{s: w for s, w in p.items() if s not in omit} for p in seq]
                        marks, _ = prev.simulate(span, without, prev.TOTAL, 8)
                        omissions.append({"mode": mode, "removed": " ".join(omit), "end": marks[-1, 0]})
            print(period, first, flush=True)
    results = pd.DataFrame(rows)
    check_controls(results)
    for name, data in (("runs", results), ("equity", equity), ("proposals", events), ("omissions", omissions)):
        pd.DataFrame(data).to_csv(DOC / (name + ".csv"), index=False)
    from scripts.research.us_e58_review import review

    review()
    seal()


def check_controls(results):
    for folder, label, mode in ((prev.DOC, "single", "E49"), (DOC57, "split", "E55"), (DOC57, "rising", "E56")):
        ref = pd.read_csv(folder / "runs.csv")
        if "schedule" in ref:
            ref = ref[ref.schedule.eq("original4")]
        ref = ref[ref.arm.eq("E49") & ref["mode"].eq(label)]
        test = results[results["mode"].eq(mode) & results.period.ne("offset")]
        cols = ["period", "bp"]
        compare = test.merge(ref[ref.period.isin(test.period)], on=cols, how="left", validate="1:1")
        for key in ("end", "dd", "exposure", "buys"):
            np.testing.assert_allclose(compare[key + "_x"], compare[key + "_y"], rtol=0, atol=1e-7)


def seal():
    files = [
        Path(__file__),
        Path(__file__).with_name("us_e58_inputs.py"),
        Path(__file__).with_name("us_e58_review.py"),
        DOC / "e58.png",
        DOC / "protocole.md",
        prev.DOC / "eligibility.csv",
        e57.OUT / "E49.json.gz",
        e52.OUT / "ranks.parquet",
        prev.E52 / "manifest.json",
        DOC57 / "manifest.json",
        e50.DOC / "choices.csv",
        e50.e49.OUT / "risk.csv",
        *OUT.glob("*.csv"),
        *DOC.glob("*.csv"),
    ]
    hashes = {f.resolve().relative_to(Path.cwd()).as_posix(): hashlib.sha256(f.read_bytes()).hexdigest() for f in files}
    (DOC / "manifest.json").write_text(json.dumps({"sha256": hashes}, indent=2), encoding="utf-8")


if __name__ == "__main__":
    replay()
