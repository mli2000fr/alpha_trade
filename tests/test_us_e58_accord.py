import pytest

from scripts.research.us_e58_accord import blend


def test_consensus_preserves_base_universe_and_priority():
    base = {"Z": (0.2, 2), "A": (0.15, 1)}
    rare = {"C": (0.2, 1), "A": (0.1, 2)}
    inputs = {(1, s): {"e33": 0.5, "E42": 0.75, "rarity": None, "reason33": "SCORED"} for s in base}
    plans, details = blend(1, base, rare, inputs)
    assert list(plans["E58"]) == ["Z", "A"]
    assert plans["E58"] == pytest.approx({"Z": 0.2 * 1.25 / 3, "A": 0.15 * 0.75})
    assert plans["E37"] == {"C": 0.2, "A": 0.1}
    assert plans["duplicate"] == pytest.approx({"Z": 0.1, "A": 0.1375})
    assert [r["confirmed"] for r in details] == [0, 1]


def test_no_extra_vote_or_replacement():
    plans, audit = blend(2, {}, {"C": (0.2, 1)}, {})
    assert not audit and plans["E58"] == plans["duplicate"] == {}
    with pytest.raises(KeyError):
        blend(2, {"A": (0.2, 1)}, {}, {})
