"""Regression tests for the offline E1 experiment. No market data or broker needed."""
from datetime import date
from types import SimpleNamespace

import numpy as np
import pytest

from backtesting.winner_pilot_book import Book
from scripts.research.us_e1_b29 import CFG, PLACEBOS, choose, opening_preview, ranking
from scripts.research.us_e1_report import bootstrap
from service.q051_paper.virtual_p2 import order


NAMES = ["A", "B", "C", "D", "E"]
SCORES = dict(zip(NAMES, [1, 2, 2, 2, 3]))
VOTES = dict(zip(NAMES, [False, False, True, True, True]))


def test_only_marginal_tie_is_changed_and_order_is_stable():
    selected, group = choose(NAMES, SCORES, 3, VOTES, "E1", "2021-01-01")
    assert group == ["B", "C", "D"]
    assert selected == ["A", "C", "D", "B", "E"]
    assert choose(NAMES, SCORES, 3, VOTES, "reference", "")[0] == NAMES
    assert choose(NAMES, SCORES, 3, dict(VOTES, B=None), "E1", "")[0] == NAMES
    assert choose(NAMES, SCORES, 3, dict(VOTES, B=True), "E1", "")[0] == NAMES
    assert choose(NAMES, SCORES, 3, dict(VOTES, D=False), "E1", "")[0] == NAMES


@pytest.mark.parametrize("seats", [0, 1, 4, 5])
def test_no_crossing_no_vote(seats):
    assert choose(NAMES, SCORES, seats, VOTES, "E1", "") == (NAMES, [])


def test_no_rounding_or_vote_at_model_boundary():
    scores = dict(SCORES, B=2-1e-12)
    assert choose(NAMES, scores, 2, VOTES, "E1", "") == (NAMES, [])
    assert choose(NAMES, {}, 2, VOTES, "E1", "") == (NAMES, [])


def test_placebos_reproducible_and_local():
    results = set()
    for rule in PLACEBOS:
        names, _ = choose(NAMES, SCORES, 2, VOTES, rule, "2024-01-02")
        assert names == choose(NAMES, SCORES, 2, VOTES, rule, "2024-01-02")[0]
        assert names[0] == "A" and names[-1] == "E" and sorted(names) == NAMES
        results.add(names[1])
    assert results == set("BCD")


def test_combined_rank_is_t3_plus_average_rank_not_raw_p2():
    d = SimpleNamespace(fallback=False, names=NAMES, returns={s: np.zeros(60) for s in NAMES},
                        ev=dict.fromkeys(NAMES, .1), rank=dict(zip(NAMES, [5, 4, 2.5, 2.5, 1])))
    names, total = ranking(d, SimpleNamespace(held={}))
    scores = {s: {"score": v} for s, v in zip(NAMES, [-1., -.5, .2, .2, 1.])}
    assert names == order(NAMES, scores)
    assert total["A"] == total["B"] == total["E"] == 5
    assert total["C"] != total["D"]


def test_preview_only_uses_open_and_respects_cash_and_gap_exit():
    pilot = Book("pilot", CFG, CFG.capital, .0008, .065)
    pilot.cash = 100.
    pilot.held = {"X": dict(index=0, entry="2021-01-04", qty=1000., price=100., stop=95., div=0.)}
    tape = {s: np.array([[100., 1., 1.], [1., 1., 1.]]) for s in NAMES+["X"]}
    d = SimpleNamespace(day=date(2021, 1, 5), j=1, div=[], tape=tape, px=dict.fromkeys(NAMES, 100.))
    assert not opening_preview(pilot, d, NAMES)
    tape["X"][0, 0] = 90.
    assert list(opening_preview(pilot, d, NAMES)) == NAMES
    assert pilot.cash == 100. and not pilot.orders and list(pilot.held) == ["X"]


def test_resampling_keeps_paired_dates_and_adjusts_multiplicity():
    x = np.arange(60) - 31
    stats = bootstrap(np.column_stack([x, 2*x]), 10, draws=300)
    assert stats.low.iloc[1] == pytest.approx(2*stats.low.iloc[0])
    assert stats.p_holm.ge(stats.p_one_sided).all()
    assert stats.spa_global.eq(1.).all()
