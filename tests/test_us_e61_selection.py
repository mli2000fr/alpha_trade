from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from scripts.research import us_e61_selection as selection
from scripts.research.us_e61_replay import reset, spans
from scripts.research.us_e61_scores import valid


def pool():
    return pd.DataFrame(
        {
            "symbol": list("ABCDEFGH"),
            "selected": [False, False, False, False, False, True, True, True],
            "long_probability": [0.99, np.nan, 0.50, 0.40, 0.55, 0.56, 0.67, 0.72],
            "long_auc": [0.49, 0.6, 0.6, 0.6, 0.5, 0.5, 0.6, 0.6],
            "oracle_rank": np.arange(1, 9),
            "net": np.linspace(-1, 1, 8),
        }
    )


@pytest.mark.parametrize(("state", "expected"), [("normal", "HGF"), ("degraded", "HGC"), ("inverted", "HCD")])
def test_slates(state, expected):
    p = pool()
    result = selection.select(p, state)
    assert result["A"] == list("HGF")
    assert result["B"] == list("EFG")
    assert result["C"] == list("CEF")
    assert result["D"] == list("HCD")
    assert result["E"] == list(expected)
    assert result["R"] == {"normal": list("HGF"), "degraded": result["C"], "inverted": list("CDE")}[state]
    assert all(len(set(g)) == 3 and not set("AB").intersection(g) for g in result.values())
    assert result == selection.select(p.assign(net=-p.net).sample(frac=1, random_state=17), state)


def test_empty_and_malformed():
    p = pool()
    assert not any(selection.select(p.assign(selected=False), "inverted").values())
    p.loc[0, "selected"] = True
    with pytest.raises(ValueError):
        selection.select(p, "normal")


def test_guard_uses_only_returns_known_at_close():
    idx = pd.bdate_range("2026-01-02", periods=62)
    prices = SimpleNamespace(dates=idx, ret=np.zeros((62, 1)), cols={"X": 0})
    prices.ret[61, 0] = -0.9
    assert valid(prices, idx[60], "X")
    prices.ret[60, 0] = 0.46
    assert not valid(prices, idx[60], "X")
    prices.ret[60, 0] = np.nan
    assert not valid(prices, idx[60], "X")


def test_windows_are_paired_and_no_crossing():
    windows = list(spans(198, 114))
    assert len({i for k, i, j in windows if k in ("continuous", "offset")}) == 25
    assert len([1 for k, i, j in windows if k == "winter_spring" and j <= 114 and j - i == 40]) == 75
    assert len([1 for k, i, j in windows if k == "summer" and i >= 114 and j - i == 40]) == 45


def test_fresh_restart_drops_old_p4_state():
    days = [
        SimpleNamespace(
            signal=d,
            day=(d + pd.offsets.BDay(1)).date(),
            j=i + 10,
            inputs=(d, i + 10, {}),
            slate=pd.DataFrame(
                {
                    "symbol": ["A"],
                    "fold_start": ["2025-01-01"],
                    "long_model_sha256": ["fixed"],
                    "long_probability": [0.7 - 0.1 * i],
                    "oracle_rank": [1 + i],
                }
            ),
        )
        for i, d in enumerate(pd.bdate_range("2026-01-05", periods=2))
    ]
    assert reset(days)[1].p4["A"]["p4_factor"] == 0.5
    new = reset(days[1:])[0]
    assert new.p4["A"]["p4_factor"] == 1 and new.inputs[1] == 0 and days[1].j == 11
