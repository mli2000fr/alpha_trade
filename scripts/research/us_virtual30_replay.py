"""Private, chronological replay using the same settlement and voting rules as the virtual accounts."""

import json
import sys
from collections import Counter, defaultdict
from copy import copy

import numpy as np
import pandas as pd

from backtesting import winner_pilot_data as b
from backtesting.winner_pilot_book import priority, sizes
from common.q051_paper import profile_scope
from common.virtual_portfolios import MIXED
from modelFactory.oracle.security_continuity import load_security_discontinuities
from scripts.research.us_virtual30_train import OUT
from service.q051_paper import e37, e53, e55, e56, e74, e83, e96, e98, pilot, virtual_b, virtual_p2
from service.q051_paper.e110_panel import LEGACY_MEMBERS as MEMBERS

CAPITAL = 5000.0
PLAIN = ("T3", "P1-A", "P1-B", "P2", "P4", "P1-A-P3B", "P2-P4")
SLEEVES = {"E53": 4, "E83-A": 5}


def preview(book):
    # Copy the mutable state touched by settle, without copying years of expired trades.
    other = copy(book)
    other.held = {s: lot.copy() for s, lot in book.held.items()}
    other.orders = []
    other.count = copy(book.count)
    other.count._history = book.count._history.copy()  # allow_entry first replaces the list
    other.loss = copy(book.loss)
    other.loss._streak = book.loss._streak.copy()
    other.loss._blacklist = book.loss._blacklist.copy()
    assert book.pilot and not book.mixed
    return other


class Guide:
    def __init__(self):
        self.book = pilot.restore()
        self.history = []
        self.memory = {}

    def plan(self, ctx, slate, p2=True, rare=False, legacy=False, p3=False, early=False):
        day, j, entry, close, returns, raw = ctx
        book = self.book
        decay = {}
        for r in slate:
            s = r.symbol
            identity = (day.year, r.fold_start, r.long_model_sha256)
            prev = self.memory.get(s)
            reduce = (
                prev
                and j - prev[0] <= 5
                and identity == prev[1]
                and r.long_probability < prev[2]
                and r.oracle_rank > prev[3]
            )
            decay[s] = 0.5 if reduce else 1.0
            self.memory[s] = (j, identity, r.long_probability, r.oracle_rank)
        rows = [r for r in slate if r.symbol in raw]
        ev = {r.symbol: (r.old_ev if legacy else r.ev / (1 + r.lost) if p3 and r.ev > 0 else r.ev) for r in rows}
        names = [r.symbol for r in sorted(rows, key=lambda r: (-ev[r.symbol], r.oracle_rank, r.symbol))]
        weights = {s: close[s] * lot["qty"] / book.nav for s, lot in book.held.items()}
        ranking = priority(names, ev, returns, weights)
        if p2 and names:
            scores = {
                r.symbol: {"score": r.old_score if legacy and np.isfinite(r.old_score) else r.joint} for r in rows
            }
            ranking = virtual_p2.order(ranking, scores)
        if rare:
            ranking = e37.prioritize(ranking, {r.symbol: r.pct126 for r in rows if np.isfinite(r.pct126)})
        buys = {}
        if ranking:
            marks = {s: np.array([[close[s]] * 3]) for s in set(names) | set(weights)}
            buys = preview(book).settle(entry, j + 1 + int(early), close, marks, 1, [], dict.fromkeys(ranking, 0.2))
        self.history = [(k, v) for k, v in self.history if k >= j - 251]
        past = [v for _, v in self.history]
        targets = []
        for s, w in buys.items():
            coef = sizes(raw[s], past)
            if p2:
                coef["P2"] = virtual_p2.coefficient(coef["P1-A"], scores[s]["score"])
            targets.append({"symbol": s, "weight": min(0.2, w), "coeff": coef, "close": close[s], "raw": raw[s]})
        return {"ranking": ranking, "targets": targets, "decay": decay}


def scale(plan, mode="P2-P4"):
    key = {"P4": "P1-A", "P2-P4": "P2"}.get(mode, mode)
    return {
        t["symbol"]: t["weight"] * t["coeff"][key] * (plan["decay"][t["symbol"]] if mode in ("P4", "P2-P4") else 1.0)
        for t in plan["targets"]
    }


def accounts():
    books = {}
    for m in MEMBERS:
        if m in SLEEVES:
            n = SLEEVES[m]
            for k in range(n):
                books[m, k] = pilot.restore(simulation=MIXED, capital=CAPITAL / n)
        else:
            books[m] = pilot.restore(witness=m == "B", simulation=m if m in PLAIN else MIXED, capital=CAPITAL)
    for k in range(5):
        books["cold", k] = pilot.restore(simulation=MIXED, capital=CAPITAL / 5)
    return books


def get_slates(p):
    data = pd.read_parquet(OUT / "slates.parquet")
    features = ["E42", "E43", "pct126", "cap33", "e26"]
    keys = ["date", "symbol"]
    enhanced = pd.read_parquet(OUT / "enhanced.parquet", columns=keys + features)
    data = data.drop(columns=features).merge(enhanced, on=keys, how="left", validate="m:1")
    fields = ["win", "tail", "early"]
    group = data.groupby(["date", "signal"])
    z = group[fields].rank()
    n = group.symbol.transform("size")
    data["joint"] = (z.win + z["tail"] - z.early - (n + 1) / 2) * 2 / 3 / (n - 1).clip(lower=1)
    data["e26"] = data.e26.fillna(1)
    data["cap33"] = np.minimum(data.e26, data.cap33.fillna(1))
    data[["E42", "E43"]] = data[["E42", "E43"]].fillna(1)
    days = defaultdict(lambda: defaultdict(list))
    for r in data.itertuples(index=False):
        days[r.date][r.signal].append(r)
    return days


def view(p, i):
    v = copy(p)
    for key in ["dates", "close", "open", "low", "split", "ret"]:
        setattr(v, key, getattr(p, key)[:i])
    return v


def inspect(p, i, names, held, stats):
    raw, close, returns = {}, {}, {}
    for s in sorted(names | held):
        k = p.cols[s]
        close[s] = float(p.close[i - 1, k])
        r = p.ret[i - 60 : i, k]
        if np.isfinite(r).all() and np.abs(r).max() <= 0.45:
            if s in names:
                try:
                    raw[s] = p.risk(i, s)
                except ValueError:
                    stats["excluded_risk"] += 1
        elif s in names:
            stats["excluded_returns"] += 1
        returns[s] = np.nan_to_num(r).clip(-0.45, 0.45)
    return close, returns, raw


def tapes(start, active):
    result = defaultdict(dict)
    if active:
        index = next(b.RESEARCH.glob("us_e1_b29/*/index.parquet"))
        src = np.load(index.with_name("tapes.npy"), mmap_mode="r")
        k = 0
        for r in pd.read_parquet(index).itertuples():
            if not r.fallback:
                result[start + r.idx][r.symbol] = src[k : k + r.size]
            k += r.size
        assert k == len(src)
    return result


def market(p, i, names, held, archive, stats, events):
    px, paths = {}, {}
    bars = archive.get(i, {})
    n = len(next(iter(bars.values()))) if bars else 1
    for s in names | held:
        k = p.cols[s]
        o, low, c = p.open[i, k], p.low[i, k], p.close[i, k]
        if not (np.isfinite([o, low, c]).all() and min(o, low, c) > 0):
            if s not in held:
                stats["missing_open"] += 1
                events.append((str(p.dates[i].date()), s, "unavailable", o, low, c))
                continue
            raise ValueError(("missing held", s, p.dates[i], o, low, c))
        if p.split[i, k] != 1 and s in held:
            raise ValueError(("split held", s, p.dates[i], p.split[i, k]))
        if abs(o / p.close[i - 1, k] - 1) > 0.45 or abs(c / o - 1) > 0.45:
            events.append((str(p.dates[i].date()), s, "large_move", o, low, c))
        px[s] = float(o)
        if s in bars:
            paths[s] = bars[s]
            assert len(paths[s]) == n and abs(paths[s][0, 0] / o - 1) < 0.011
            stats["intraday"] += 1
        else:
            paths[s] = np.tile([o, low, c], (n, 1))
            stats["daily"] += 1
    return px, paths, n


def dividends():
    result = defaultdict(list)
    for r in pd.read_parquet(b.DATA / "actions.parquet").itertuples():
        if r.ca_type == "cash_dividend" and r.currency == "USD" and pd.notna(r.payable_date):
            result[r.ex_date].append((r.symbol, float(r.amount_per_share), r.payable_date))
    return result


def run(label="principal", start="2021-01-04", limit=None):
    p = b.Prices({f: pd.read_parquet(OUT / f"{f}.parquet") for f in ("open", "low", "close")})
    cal = p.dates
    first = cal.get_loc(pd.Timestamp(start))
    archive = tapes(cal.get_loc(pd.Timestamp("2021-01-04")), label != "daily")
    days = get_slates(p)
    div = dividends()
    breaks = load_security_discontinuities()
    books = accounts()
    if label == "stress":
        for book in books.values():
            book.fee = 0.0018
    guides = defaultdict(Guide)
    risk = {m: {"nav": [CAPITAL], "level": 0, "cut": 0, "wait": 0} for m in ("E74-C5-D", "E74-B5-C")}
    marks = {m: [[CAPITAL / 5] * 5] for m in ("E83-A", "cold")}
    levels = [0] * 5
    agreement = []
    stats = Counter()
    events = []
    nav = []
    spy = p.close[:, p.cols["SPY"]]
    audit = []
    for j, i in enumerate(range(first, min(len(cal), first + limit if limit else len(cal)))):
        day, entry = cal[i - 1], cal[i].date()
        if j % 125 == 0:
            print(label, entry, round(books["E105-B"].nav), stats, flush=True)
        slates = days[day]
        base = slates["base"]
        by_name = {r.symbol: r for r in base}
        v = view(p, i)
        names = {r.symbol for slate in slates.values() for r in slate}
        held = {s for g in guides.values() for s in g.book.held}
        close, returns, raw = inspect(p, i, names, held, stats)
        ctx = (day, j, entry, close, returns, raw)
        plans = {}

        def guide(key, tag="base", *, plans=plans, ctx=ctx, slates=slates, **options):
            plans[key] = guides[key].plan(ctx, slates[tag], **options)
            return plans[key]

        targets = {}
        caps = {}
        if base:
            slate = pd.DataFrame({"symbol": list(by_name), "rank": range(1, len(base) + 1)})
            proposals = virtual_b.proposals(books["B"], v, slate, set(by_name), day.date())["targets"]
            targets["B"] = {t["symbol"]: t["weight"] for t in proposals}
            caps = {t["symbol"]: t["shares"] for t in proposals}
        a = guide("t3", p2=False)
        for m in ("T3", "P1-A", "P1-B", "P4"):
            targets[m] = scale(a, m)
        targets["P1-A-P3B"] = scale(guide("p3", p2=False, p3=True), "P1-A")
        primary = guide("p2")
        targets["P2"] = scale(primary, "P2")
        common = scale(primary)
        for m in ("P2-P4", MIXED, "E28-B29"):
            targets[m] = common
        for m, key in [("E28-E26", "e26"), ("E33", "cap33"), ("E42", "E42"), ("E43", "E43")]:
            targets[m] = {s: w * getattr(by_name[s], key) for s, w in common.items()}
        targets["E37"] = scale(guide("rare", rare=True))
        votes = []
        for k, offset in enumerate(e53.OFFSETS):
            if j < offset:
                votes.append(None)
                continue
            targets["E53", k] = scale(guide(("legacy", k), legacy=True))
            votes.append(primary if k == 0 else guide(("vote", k)))
        decisions, choices, _ = e55.decisions_for(votes)
        value = sum(d["votes"] for d in decisions.values()) / (4 * len(decisions)) if all(votes) and decisions else None
        mult = e56.scale(value, agreement)["multiplier"]
        agreement.append(value)
        targets["E55"] = {t["symbol"]: t["weight"] for t in choices}
        targets["E56"] = {s: w * mult for s, w in targets["E55"].items()}
        for tag, m in [("C5", "E74-C5-D"), ("B5", "E74-B5-C")]:
            sizes74 = scale(guide(tag, tag, early=True))
            targets["E74-" + tag] = sizes74
            trends = {r.symbol: r.trend for r in slates[tag]}
            cut = risk[m]["cut"]
            targets[m] = {
                s: w * (1 if m == "E74-C5-D" and cut and e74.exception(v, s, trends[s], breaks) else 1 - 0.25 * cut)
                for s, w in sizes74.items()
            }
        for arm in "CD":
            targets["E80-" + arm] = scale(guide(arm, arm, early=True))
        voice = e83.voices(marks["E83-A"])
        for group in ("E83-A", "cold"):
            if group == "cold" and j < 20:
                continue
            for k, name in enumerate(e83.NAMES):
                targets[group, k] = scale(guide((group, k), name, early=True))
        warm = [targets["E83-A", k] for k in range(5)]
        cold = [targets.get(("cold", k), {}) for k in range(5)]
        targets["E83-D"] = e83.combine(warm, voice, [0] * 5)
        reduced = targets["E87-B"] = e83.combine(cold, voice, levels)
        normal = e83.combine(cold, voice, [0] * 5)
        adjusted, status = e96.adjust(v, marks["cold"], reduced, normal)
        targets["E96-C"] = adjusted
        consensus = {}
        for s, w in adjusted.items():
            votes = sum(s in plan for plan in cold)
            if status["alert"] and votes != 3:
                w = w / 0.75 * (1 if votes >= 4 else 0.5)
            consensus[s] = w
        targets["E98-B"] = targets["E105-B"] = consensus
        # Freeze every order before reading the next session's prices.
        for key, book in books.items():
            if book.mixed:
                if not book.mixed.closes:
                    book.mixed.observe(book, spy[i - 1], {})
                targets[key] = {s: w * book.mixed.factor for s, w in targets.get(key, {}).items()}
        proposed = {s for t in targets.values() for s in t} | {
            t["symbol"] for a in plans.values() for t in a["targets"]
        }
        held.update(s for book in books.values() for s in book.held)
        px, paths, n = market(p, i, proposed, held, archive, stats, events)
        args = (entry, j + 1, px, paths, n, div[entry])
        for key, plan in plans.items():
            g = guides[key]
            if not (g.book.held or g.book.claims or plan["targets"]):
                continue
            filled = g.book.settle(*args, {t["symbol"]: t["weight"] for t in plan["targets"]})
            g.history.extend((j + 1, t["raw"]) for t in plan["targets"] if t["symbol"] in filled)
            g.book.orders.clear()
        for key, book in books.items():
            if book.held or book.claims or targets.get(key):
                book.settle(*args, targets.get(key, {}), share_caps=caps if key == "B" else None)
                if key == "E105-B":
                    e98.protect(book, j + 1, i, p, audit)
            if book.mixed:
                book.mixed.observe(book, spy[i], {s: paths[s][-1, 2] for s in book.held})
            if key in risk:
                risk[key] = e74.advance_risk(risk[key], book.nav, spy[i] > spy[i - 1])
        for group in marks:
            if group == "cold" and j < 20:
                continue
            marks[group] = (marks[group] + [[books[group, k].nav for k in range(5)]])[-61:]
        levels = e83.penalty(marks["cold"], levels)
        row = {m: sum(books[m, k].nav for k in range(SLEEVES[m])) if m in SLEEVES else books[m].nav for m in MEMBERS}
        assert row[MIXED] == row["E28-B29"] and min(row.values()) > 0
        nav.append(dict(date=entry, **row))
    if limit:
        return
    orders = []
    for key, book in books.items():
        name, k = key if isinstance(key, tuple) else (key, 0)
        if name == "cold":
            continue
        assert not book.held
        orders.extend(dict(mode=name, sleeve=k + 1, **o) for o in book.orders)
        assert all(o["qty"] > 0 and int(o["qty"]) == o["qty"] for o in book.orders)
    out = OUT / label
    out.mkdir(exist_ok=True)
    pd.DataFrame(nav).to_csv(out / "nav.csv", index=False)
    pd.DataFrame(orders).to_parquet(out / "orders.parquet", index=False)
    pd.DataFrame(events, columns=["date", "symbol", "event", "open", "low", "close"]).to_csv(
        out / "events.csv", index=False
    )
    pd.DataFrame(audit).to_csv(out / "reviews.csv", index=False)
    (out / "stats.json").write_text(json.dumps(stats))
    print(label, len(orders), len(events), sorted(row.items(), key=lambda x: -x[1])[:5], flush=True)


if __name__ == "__main__":
    with profile_scope("q051_b_witness_v1"):
        run(*sys.argv[1:])
