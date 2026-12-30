from types import SimpleNamespace

import pandas as pd
import pytest

from scripts.research.us_e73_replay import suspend
from scripts.research.us_e73_review import evaluate, top_two


def test_pair_preserves_inputs_and_other_votes():
    day = SimpleNamespace(votes={"A": {"D": True, "other": 2}, "B": {"D": True}, "C": {"D": True}})
    other = SimpleNamespace(votes={"B": {"D": True}})
    a, b = suspend([day, other], ("A", "B"))
    assert a.votes == {"A": {"D": False, "other": 2}, "B": {"D": False}, "C": {"D": True}}
    assert not b.votes["B"]["D"]
    assert day.votes["A"]["D"] and day.votes["B"]["D"] and other.votes["B"]["D"]
    assert suspend([day], ("B", "A"))[0].votes == a.votes
    with pytest.raises(ValueError):
        suspend([day], ("A", "A"))


def test_choose_largest_loss_of_capital_with_alphabetical_tiebreak():
    x = pd.DataFrame({"symbol": ["B", "C", "A", "D"], "impact": [5.0, 9.0, 5.0, -20.0]})
    assert top_two(x) == ("A", "C")
    with pytest.raises(ValueError):
        top_two(x.iloc[[0, 3]])


@pytest.mark.parametrize(("field", "failed"), [("vs_N", "resistant_N"), ("vs_C", "resistant_C"), ("dd_vs_N", "risk_N")])
def test_one_equality_blocks_approval(field, failed):
    main = pd.DataFrame({"vs_N": [1.0, 1.0], "vs_C": [2.0, 2.0], "dd_vs_N": [0.5, 0.5], "dd_vs_C": [-0.1, -0.1]})
    windows = pd.DataFrame({"starts_N": [13, 14], "starts_C": [13, 14], "summer_C": [23, 24], "summer_N": [23, 24]})
    assert evaluate(main, windows)["eligible"]
    main.loc[1, field] = 0.0
    result = evaluate(main, windows)
    assert not result[failed] and not result["eligible"]


@pytest.mark.parametrize(("field", "wins"), [("starts_C", 12), ("starts_N", 12), ("summer_N", 22), ("summer_C", 22)])
def test_both_window_comparisons_required(field, wins):
    main = pd.DataFrame({"vs_N": [1.0], "vs_C": [1.0], "dd_vs_N": [1.0], "dd_vs_C": [1.0]})
    windows = pd.DataFrame({"starts_N": [13, 14], "starts_C": [13, 14], "summer_C": [23, 24], "summer_N": [23, 24]})
    windows.loc[1, field] = wins
    assert not evaluate(main, windows)["eligible"]
