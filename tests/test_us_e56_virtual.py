from datetime import date, timedelta

import pytest

from common.virtual_portfolios import journal, settings
from scripts.research.us_e56_collective import factors
from service.paper_reset.files import plan
from service.q051_paper import e55, e56, pilot


def test_virtual_flag_and_reset(tmp_path):
    with pytest.raises(ValueError, match="e56_enabled"):
        settings({"us_pipeline": {"virtual_portfolios": {"e56_enabled": 1}}})
    folder = journal(tmp_path / "q051_paper", "E56", 100000)
    folder.mkdir(parents=True)
    assert folder.relative_to(tmp_path) in plan(tmp_path, set(), True)[0]
    assert folder.relative_to(tmp_path) not in plan(tmp_path, set(), False)[0]


def test_progression_matches_research():
    history = []
    for value in [None, 0.5, 0.75, 0.75, 0.625, 1, 1, 1, 1, 1, 1, None, None, None, None, 0.5, 1]:
        assert e56.scale(value, history)["multiplier"] == factors(value, history)["rising"]
        history.append(value)
    assert e56.scale(0.75, [0.5, 1])["multiplier"] == 0.5
    assert e56.scale(0.75, [0.5, 0.75])["multiplier"] == 1
    assert e56.scale(0.74, [0.5, 0.5])["multiplier"] == 0.5
    assert e56.scale(1, [0.5, None, None, None, None, 0.5])["count"] == 1


def test_sealed_votes_missing_sessions_and_rejected_names(tmp_path):
    dates = [date(2026, 1, 5) + timedelta(days=i) for i in range(5)]

    def guide(names):
        return {
            "ranking": names,
            "targets": [{"symbol": s, "weight": 0.2, "close": 100.0, "coeff": {"P2": 1.0}} for s in names],
            "decay": dict.fromkeys(names, 1.0),
        }

    parent = None
    for i in (0, 2, 4):
        guides = [guide(["A", "B"] if k == 0 and i < 4 else ["A"]) for k in range(4)]
        votes, _, ranking = e55.decisions_for(guides)
        row = {
            "version": 1,
            "day": str(dates[i]),
            "index": i + 15,
            "guides": guides,
            "decisions": votes,
            "ranking": ranking,
            "parent": parent,
            "inputs": {"capital": 100000, "mode": "E55", "batch": e55.ACTIVE},
        }
        parent = pilot.publish(tmp_path / f"{dates[i]}.json", row)["sha256"]
    decisions, targets, extra = e56.evaluate(tmp_path, row, dates[:-1])
    assert extra["agreement"] == {"current": 1, "mean": 0.625, "count": 2, "multiplier": 1}
    assert decisions["A"]["factor"] == 1 and targets[0]["weight"] == 0.2
    with pytest.raises(ValueError, match="Historique"):
        e56.evaluate(tmp_path, dict(row, parent="bad"), dates[:-1])
    row["decisions"]["A"]["votes"] = 3
    with pytest.raises(ValueError, match="Votes"):
        e56.evaluate(tmp_path, row, dates[:-1])
