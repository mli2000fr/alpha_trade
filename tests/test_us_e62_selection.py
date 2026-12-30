from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from scripts.research import us_e62_replay as replay
from scripts.research import us_e62_selection as e62
from scripts.research.us_e62_selection import select


def pool():
    index = np.arange(1, 27)
    return pd.DataFrame(
        {
            "symbol": [f"S{i}" for i in index],
            "long_rank": index,
            "oracle_rank": 27 - index,
            "long_probability": 0.80 - 0.01 * index,
            "long_auc": 0.50,
            "selected": index <= 10,
        },
        index=index,
    )


def test_limits_use_initial_rank_and_strict_threshold():
    x = pool()
    x.loc[4, ["long_auc", "selected"]] = [0.49, False]
    x.loc[13, "long_auc"] = np.nan
    x.loc[21:, "long_probability"] = 0.50
    result = select(x)
    assert [len(result[a]) for a in "ABCDEF"] == [9, 13, 18, 18, 9, 9]
    assert result["B"][-1] == "S15"
    assert result["C"] == result["D"]
    assert all(set(s).isdisjoint({"S4", "S13", "S21"}) for s in result.values())


def test_oracle_reserves_and_blend_tie_break():
    x = pool()
    result = select(x)
    assert result["E"] == result["A"][:-2] + ["S20", "S19"]
    assert result["F"] == [f"S{i}" for i in range(20, 10, -1)]
    assert result["D"][-1] == "S25"
    assert result == select(x.assign(outcome=123).sample(frac=1, random_state=5))


@pytest.mark.parametrize("count", [0, 1, 2])
def test_no_backfill_beyond_twenty(count):
    x = pool()
    x.loc[11 + count : 20, "long_auc"] = 0.4
    result = select(x)
    assert len(result["E"]) == len(result["F"]) == 10
    assert len(set(result["E"]) - set(result["A"])) == count
    assert "S21" in result["D"] and "S21" not in result["F"]


@pytest.mark.parametrize(("field", "value"), [("selected", False), ("symbol", "S2"), ("long_rank", 2)])
def test_bad_archive(field, value):
    x = pool()
    x.loc[1, field] = value
    with pytest.raises(ValueError):
        select(x)


def test_full_group_normalization_across_chunks(monkeypatch):
    x = pool().iloc[:25]
    heads = pd.DataFrame({"early": x.long_rank % 4, "win": x.oracle_rank, "tail": x.long_rank % 7}).set_index(x.symbol)
    heads = heads / 26

    def fake(group, day, *, weights):
        assert len(group) <= 10 and day == 1 and weights == "w"
        return heads.loc[group.symbol].assign(score=999).to_dict(orient="index")

    monkeypatch.setattr(e62, "predict_ten", fake)
    expected = heads.assign(score=e62.virtual_p2.joint_score(heads)).to_dict(orient="index")
    assert e62.wide_predict(x, 1, weights="w") == expected
    assert e62.wide_predict(x.iloc[::-1], 1, weights="w") == expected
    with pytest.raises(ValueError):
        e62.wide_predict(pd.concat([x.iloc[:10], x.iloc[:1]]), 1)


def test_align_only_snex_before_splice(tmp_path, monkeypatch):
    dates = pd.to_datetime(["2026-06-16", "2026-06-17", "2026-06-18", *[f"2026-06-{i}" for i in range(22, 27)]])
    raw = pd.DataFrame({"date": dates, "symbol": "SNEX", "open_raw": 120, "low_raw": 120, "close_raw": 120})
    raw.to_csv(tmp_path / "sip.csv", index=False)
    monkeypatch.setattr(replay, "SIP", tmp_path / "sip.csv")
    values = np.full((8, 2), 120.0)
    values[:3, 0] = 80
    prices = SimpleNamespace(
        dates=dates,
        cols={"SNEX": 0, "X": 1},
        ret=np.zeros_like(values),
        open=values.copy(),
        low=values.copy(),
        close=values.copy(),
    )
    prices.ret[3, 0] = 0.5
    t = {"2026-06-18": {"SNEX": np.array([80.0]), "X": np.array([80.0])}, "2026-06-22": {"SNEX": np.array([120.0])}}
    replay.align_snex(SimpleNamespace(prices=prices, t=t))
    for field in (prices.open, prices.low, prices.close):
        assert (field == 120).all()
    assert prices.ret[3, 0] == 0
    assert t["2026-06-18"]["SNEX"][0] == t["2026-06-22"]["SNEX"][0] == 120
    assert t["2026-06-18"]["X"][0] == 80
