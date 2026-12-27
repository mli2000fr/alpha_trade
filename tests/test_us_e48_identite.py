"""Audit regressions. All tests read snapshot data only."""

from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from scripts.research.us_e48_identite import DOC, collisions, invalid
from scripts.research.us_e48_replay import filtered
from scripts.research.us_e48_selection import rerank


def read(name):
    return pd.read_csv(DOC / f"{name}.csv")


def test_date_boundary():
    dates = pd.to_datetime(pd.Series(["2026-05-07"] * 2 + ["2026-05-08"] * 2 + ["2026-05-09"]))
    assert invalid(dates, pd.Series(["AGNT", "EXPI", "AGNT", "EXPI", "OTHER"])).tolist() == [
        True,
        False,
        False,
        True,
        False,
    ]


def test_equal_close_alone_does_not_merge_and_filled_rows_excluded():
    data = pd.DataFrame(
        {
            "symbol": list("ABCDEF"),
            "open": [4, 4, 5, 4, 4, 4],
            "high": 6,
            "low": 3,
            "close": 5,
            "volume": [1, 1, 1, 1, 0, 2],
            "is_filled": [0, 0, 0, 1, 0, 0],
            "date": "2026-01-02",
        }
    )
    x = collisions(data)
    assert x.exact.sum() == 1 and x.common.sum() == 3
    assert x.loc[x.exact.gt(0), ["symbol_a", "symbol_b"]].values.tolist() == [["A", "B"]]


def test_rerank_does_not_invent_missing_scores():
    n = 180
    s = pd.DataFrame(
        {
            "symbol": ["AGNT", "EXPI", *[str(i) for i in range(2, n)]],
            "date": pd.Timestamp("2026-04-07"),
            "oracle_rank": np.arange(1, n + 1),
            "long_rank": [*range(1, 180), np.nan],
            "long_auc": 0.6,
            "long_probability": [*[0.6] * 179, np.nan],
            "selected": np.arange(n) < 10,
        }
    )
    out = rerank(s)
    assert not out.new_selected.iloc[0] and out.new_selected.iloc[10]
    assert out.promoted.iloc[-1] and pd.isna(out.new_long.iloc[-1]) and not out.new_selected.iloc[-1]
    with pytest.raises(ValueError):
        rerank(pd.concat([s, s.iloc[:1]]))


def test_filter_preserves_source_and_does_not_replace_when_only_one_name():
    d = SimpleNamespace(
        signal="2026-04-07",
        names=["AGNT", "EXPI", "A"],
        joint={"AGNT": 0.1, "EXPI": 0.2, "A": 0.3},
        ev={"AGNT": 0, "EXPI": 0, "A": 0},
    )
    m = filtered(d, "deduplicate")
    assert m.names == ["EXPI", "A"] and m.rank == {"EXPI": 2, "A": 1}
    assert d.names == ["AGNT", "EXPI", "A"]
    d.names = ["AGNT"]
    assert filtered(d, "deduplicate").names == ["AGNT"]
    assert not filtered(d, "dated").names


def test_price_and_training_evidence():
    p = read("prices")
    assert len(p) == 8 and p.exact_pairs.eq(1).all()
    pairs = read("collisions").query("exact>0")
    assert set(zip(pairs.symbol_a, pairs.symbol_b, strict=True)) == {("AGNT", "EXPI")}
    assert pairs.query("source=='E9'").exact.item() == 2069
    x = read("oracle").query("section=='train' and source=='pipeline'").iloc[-1]
    assert (x.rows, x.paired, x.same_target, x.exact_inputs_target) == (2419592, 1375, 1375, 198)
    m = read("long_models").query("source=='pipeline' and model_year==2026")
    assert len(m) == 2 and m.sha256.nunique() == 1
    assert read("training").query("sample=='train'").n.eq(997).all()


def test_exposure_at_each_stage():
    x = read("pair_rankings").groupby("date")[["pool", "scored", "selected"]].sum()
    assert x.eq(2).sum().tolist() == [1109, 856, 3]
    assert read("rank_changes").promoted.sum() == 1111
    assert read("pipeline").repeated_active_ids.eq(0).all()
    z = read("pipeline_cases")
    assert z.query("symbol=='SATS'").oracle_rank.le(179).sum() == 4
    assert z.query("symbol=='SATS'").long_probability.isna().all()
    assert not z.query("symbol in ['EXPI','AGNT','SATS']").after.any()
    assert z.query("after and identity=='different'").symbol.tolist() == ["NAVI"]
    assert read("db_orders").n.eq(36).all()
    assert len(read("review")) == 78


def test_rebuilt_pilot_uses_fixed_initial_capital():
    result = read("accounts")
    assert len(result) == 56 and result.groupby("bp").initial.nunique().eq(1).all()
    r = result.query("bp==8 and mode=='deduplicate'").set_index("arm")
    assert r.at["E43", "end"] == pytest.approx(426765.49, abs=0.01)
    assert r.at["E47", "end"] - r.at["E44", "end"] == pytest.approx(3611.63, abs=0.01)
    g = read("pilot").query("date=='2026-04-07'")
    assert set(g[g["mode"].eq("original")].symbol) == {"AGNT", "EXPI"}
    assert set(g[g["mode"].eq("deduplicate")].symbol) == {"GLW", "EXPI"}
