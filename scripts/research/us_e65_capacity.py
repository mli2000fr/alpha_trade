"""E65. Causal proposals and simulated followers. No operational paths or order routing."""

from copy import deepcopy
from dataclasses import dataclass
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd

from backtesting.winner_pilot_book import Book, PilotSettings, priority, sizes
from scripts.research import us_e62_replay as engine
from scripts.research import us_e64_selection as source
from service.q051_paper import virtual_p2

DOC = Path("doc/backtesting/us_e65_capacite_20261228")
OUT = Path("artifacts/research/us_e65_capacite/20261228-v1")
LISTS = ("B5", "A", "C5", "D5")
ARMS = tuple("ACDEFG")
TOTAL = 100000.0


def settings(arm, pilot=False):
    n = {"C": 7, "D": 10}.get(arm, 5)
    return PilotSettings(positions=n, weight=1 / n, sizing="T3" if pilot else "P2-P4", mixed_protection=not pilot)


def load():
    with patch.multiple(engine, DOC=source.DOC, OUT=source.OUT):
        m, dates, cut = engine.market()
    ranks = pd.read_parquet(source.prior.RANKS, columns=["date", "symbol", "oracle_rank", "long_probability"])
    ranks = ranks[ranks.symbol.isin(m.prices.cols) & ranks.date.isin(dates[:-1])]
    ranks = ranks.sort_values(["symbol", "date"]).copy()
    # Full five-session paths only, including when a held name leaves the daily slate.
    ranks["index"] = dates.get_indexer(ranks.date)
    g = ranks.groupby("symbol")
    full = ranks["index"].sub(g["index"].shift(4)).eq(4)
    for field, sign, name in (("oracle_rank", -1, "oracle"), ("long_probability", 1, "long")):
        v = g[field]
        ranks[name] = (sign * (-2 * v.shift(4) - v.shift(3) + v.shift(1) + 2 * ranks[field]) / 10).where(
            full & v.shift(2).notna()
        )
    paths = {date: {r.symbol: r for r in frame.itertuples()} for date, frame in ranks.groupby("date")}
    return m, dates, cut, paths


def prepare(m, dates, paths, selection):
    with patch.object(engine.replay, "OUT", source.OUT):
        days, _ = engine.replay.prepare(m, selection, dates)
    for d in days:
        d.paths = paths[d.signal]
        d.names = [s for s, r in d.lookup.items() if r.allowed]
        d.scores = {s: {"score": float(d.lookup[s].p2_score)} for s in d.names}
        d.raw = {s: list(d.prices.risk(d.i, s)) for s in d.names}
    return days


def eligible(book, day, s):
    return s not in book.held and book.count.allow_entry(s, day, "buy") and not book.loss.is_blacklisted(s, day, "buy")


def qualified_open(d, s):
    """Apply the application's opening discontinuity guard only at execution time."""
    last = d.prices.close[d.i - 1, d.prices.cols[s]]
    opening = d.inputs[2][s]
    return bool(
        np.isfinite(last) and np.isfinite(opening) and last > 0 and opening > 0 and abs(opening / last - 1) <= 0.45
    )


def exits(book, index, opens):
    return {s for s, lot in book.held.items() if index - lot["index"] == 10 or opens[s] <= lot["stop"]}


def reserve(targets, occupied, exceptional):
    if not exceptional.intersection(targets):
        return dict(list(targets.items())[: max(0, 4 - occupied)])
    return targets


@dataclass
class Proposal:
    ranking: list
    targets: dict
    exceptional: set
    weights: dict
    pilot_full: bool
    unavailable: set


def forecast(book, d, history, arm):
    """E54 guide with configurable capacity and risk weight. No opening price is read."""
    names = d.names
    p = d.prices
    positions, ret, close = {}, {}, {}
    for s in sorted(set(names) | set(book.held)):
        j = p.cols[s]
        values = p.ret[d.i - 60 : d.i, j]
        if len(values) != 60 or not np.isfinite(values).all() or np.max(np.abs(values)) > 0.45:
            raise ValueError(f"Unqualified returns {s} at {d.signal}")
        ret[s] = values
        close[s] = float(p.close[d.i - 1, j])
        if s in book.held:
            positions[s] = close[s] * book.held[s]["qty"] / book.nav
    cfg = book.config
    order = priority(names, {s: d.lookup[s].ev for s in names}, ret, positions, cfg.weight)
    ranked = virtual_p2.order(order, d.scores)
    exceptional = {
        s for s in ranked[:2] if d.scores[s]["score"] > 0 and d.paths[s].oracle > 0 and d.p4[s]["p4_factor"] == 1
    }
    indicative = {s: np.array([[v, v, v]]) for s, v in close.items()}
    # Preserve the frozen E54 forecast convention and the actual settlement time separately.
    shadow = deepcopy(book)
    proposed = shadow.settle(d.day, d.j + 1, close, indicative, 1, [], dict.fromkeys(ranked, cfg.weight))
    occupied = len(book.held) - len(exits(book, d.j + 1, close))
    if arm == "E":
        proposed = reserve(proposed, occupied, exceptional)
    targets = {s: min(w, cfg.weight) for s, w in proposed.items()}
    weights = {}
    for s in set(targets) | exceptional:
        coeff = virtual_p2.coefficient(sizes(d.raw[s], history)["P1-A"], d.scores[s]["score"])
        weights[s] = targets.get(s, cfg.weight) * coeff * d.p4[s]["p4_factor"]
    unavailable = {s for s in ranked if not eligible(book, d.day, s)}
    return Proposal(ranked, targets, exceptional, weights, occupied + len(targets) >= cfg.positions, unavailable)


def guides(days, arm):
    pilot = Book("pilot", settings(arm, True), TOTAL, 0.0008, 0.065)
    history, plans = [], []
    for d in days:
        plan = forecast(pilot, d, history, arm)
        plans.append(plan)
        targets = {s: w for s, w in plan.targets.items() if qualified_open(d, s)}
        if arm == "E":
            occupied = len(pilot.held) - len(exits(pilot, d.j, {s: d.tape[s][0, 0] for s in pilot.held}))
            targets = reserve(targets, occupied, plan.exceptional)
        bought = pilot.settle(*d.inputs, targets)
        history.extend(d.raw[s] for s in plan.targets if s in bought)
        pilot.orders.clear()
    return plans


def deteriorates(path):
    return path is not None and path.oracle < 0 and path.long < 0


def challenger(book, d, plan, excluded):
    if len(book.held) != book.config.positions:
        return None
    candidate = next(
        (
            s
            for s in plan.ranking
            if s in plan.exceptional and s not in excluded and s not in plan.unavailable and eligible(book, d.day, s)
        ),
        None,
    )
    if candidate is None:
        return None
    new = d.paths[candidate]
    weak = []
    for s, lot in book.held.items():
        path = d.paths.get(s)
        if (
            2 <= d.j - lot["index"] < 10
            and deteriorates(path)
            and path.oracle_rank > new.oracle_rank
            and path.long_probability < new.long_probability
        ):
            weak.append(s)
    if not weak:
        return None
    old = min(weak, key=lambda s: (-d.paths[s].oracle_rank, d.paths[s].long_probability, s))
    return old, candidate


def switch(book, d, pair, weight):
    """E2 paired opening exit. Commit the fork only if both legs execute."""
    old, new = pair
    opens = {s: d.tape[s][0, 0] for s in book.held}
    if exits(book, d.j, opens):
        return None
    age = d.j - book.held[old]["index"]
    if not 2 <= age < 10 or new in book.held or len(book.held) != book.config.positions:
        raise ValueError("Invalid rotation")
    trial = deepcopy(book, {id(book.orders): []})
    # Reuse Book's non-stop sale to settle dividends, fees and pending protection exactly once.
    trial.held[old]["index"] = d.j - 10
    bought = trial.settle(*d.inputs, {new: weight})
    if new not in bought:
        return None
    sale = trial.orders[0]
    if sale["reason"] != "HORIZON_OPEN" or sale["symbol"] != old:
        raise ValueError("Missing paired exit")
    sale.update(reason="E65_SWITCH", holding_days=age, replacement=new)
    trial.orders = book.orders + trial.orders
    return trial, bought


def settle(book, d, plan, arm, excluded, frozen=None):
    if set(book.held) - d.tape.keys():
        raise ValueError("Missing held prices")
    scale = book.mixed.factor * (0.75 if arm == "F" else 1)
    targets = {s: plan.weights[s] * scale for s in plan.targets if s not in excluded and qualified_open(d, s)}
    pair = None
    if arm == "G":
        if frozen is None:
            pair = challenger(book, d, plan, excluded)
        elif d.day in frozen:
            old, new, entry = frozen[d.day]
            if (
                new not in excluded
                and len(book.held) == book.config.positions
                and old in book.held
                and book.held[old]["entry"] == entry
                and eligible(book, d.day, new)
            ):
                pair = old, new
    if pair and qualified_open(d, pair[1]):
        result = switch(book, d, pair, plan.weights[pair[1]] * scale)
        if result is not None:
            return result
    if arm == "E":
        occupied = len(book.held) - len(exits(book, d.j, {s: d.tape[s][0, 0] for s in book.held}))
        targets = reserve(targets, occupied, plan.exceptional)
    return book, book.settle(*d.inputs, targets)
