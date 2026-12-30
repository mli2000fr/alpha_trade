from datetime import date

import pandas as pd
import pytest

from scripts.research.us_e75_replay import advance_risk, allocation
from scripts.research.us_e75_review import audit, passed


@pytest.mark.parametrize("arm,fixed", [("N", 1.0), ("F90", 0.9)])
def test_override_only_in_entry_month(arm, fixed):
    def factor(day):
        return allocation("C", 2, True, arm, "2026-09", date.fromisoformat(day))

    assert factor("2026-08-31") == 0.5
    assert factor("2026-09-01") == factor("2026-09-30") == fixed
    assert factor("2026-10-01") == 0.5


def test_exception_only_on_dynamic_c5():
    assert allocation("E71D", 3, True, "D", "all", "2026-09-01") == 1
    assert allocation("E71D", 3, False, "D", "all", "2026-09-01") == 0.25
    assert allocation("C", 3, True, "D", "all", "2026-09-01") == 0.25
    assert allocation("E71D", 3, True, "F90", "all", "2026-09-01") == 0.9


def test_risk_recomputed_when_suspension_ends():
    initial = {"nav": [100] * 10, "cut": 0, "level": 0, "wait": 0}
    a = advance_risk(initial, 94, False)
    b = advance_risk(initial, 99, False)
    assert allocation("C", a["cut"], False, "F90", "2026-09", "2026-10-01") == 0.5
    assert allocation("C", b["cut"], False, "F90", "2026-09", "2026-10-01") == 1
    assert len(initial["nav"]) == 10


def test_strict_gain_and_inclusive_drawdown():
    assert passed(0.01, -1)
    assert not passed(0, 0)
    assert not passed(1000, -1.01)


def test_missing_scenarios_rejected():
    with pytest.raises(ValueError, match="grid"):
        audit(pd.DataFrame(), None, None)
