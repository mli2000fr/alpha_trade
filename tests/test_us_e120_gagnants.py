import numpy as np
import pandas as pd
import pytest

from scripts.research.us_e120_gagnants import combine
from scripts.research.us_e120_rapport import describe, prepare, tables
from scripts.research.us_e120_signaux import features, flags, score_history


def test_split_at_close_adjusts_old_highs_and_volumes_without_including_current_high():
    close = np.full(253, 100.0)
    close[-1] = 51.0
    high = np.full(253, 100.0)
    high[-1] = 105.0
    volume = np.full(253, 200.0)
    volume[-1] = 400.0
    split = np.ones(253)
    split[-1] = 2.0
    f = features(close, high, volume, split, np.full(253, 10.0))
    assert f["prix_5"] == pytest.approx(0.02 / 5)
    assert f["volume_5"] == f["volume_20"] == 400
    assert f["distance_20"] == pytest.approx(0.02)
    assert f["distance_252"] == pytest.approx(0.02)
    high[0] = 110.0
    f = features(close, high, volume, split, np.full(253, 10.0))
    assert f["distance_252"] < 0 < f["distance_20"]


def test_scores_use_same_models_within_five_completed_sessions():
    cal = pd.date_range("2025-12-30", periods=22)
    scores = pd.DataFrame(
        {
            "symbol": "X",
            "date": cal[[0, 2, 7, 13, 14, 15, 16]],
            "fold_start": ["2025-01-01"] * 4 + ["2026-01-01"] * 3,
            "long_model_sha256": ["v1"] * 5 + ["v2"] * 2,
            "oracle_rank": [8, 7, 6, 5, 4, 3, 2],
            "long_probability": np.arange(7) / 10,
        }
    )
    out = score_history(scores.iloc[::-1], cal)
    assert out.oracle_rank_avant.notna().tolist() == [False, False, True, False, False, False, True]
    assert out.oracle_rank_avant.dropna().tolist() == [7, 3]
    assert out.long_probability_avant.dropna().tolist() == [0.1, 0.5]


def test_strict_conditions_and_missing_data():
    f = pd.DataFrame(
        {
            "relative_5": [0.01, 0.01],
            "relative_20": [0.02, 0.0],
            "prix_5": [0.02, 0.02],
            "prix_20": 0.01,
            "volume_5": [1, 2],
            "volume_20": 1,
            "long_probability": 0.9,
            "long_probability_avant": [np.nan, 0.8],
            "oracle_rank": 2,
            "oracle_rank_avant": [np.nan, 1],
            "distance_252": [-0.05, -0.06],
            "distance_20": [0, 0.001],
        }
    )
    out = flags(f)
    assert out.A.tolist() == [0, 1] and out.B.tolist() == [0, 1]
    assert pd.isna(out.C.iat[0]) and out.C.iat[1] == 0
    assert out.D1.tolist() == [1, 0] and out.D2.tolist() == [0, 1]


def test_unexecuted_proposals_are_not_losses_and_missing_is_separate():
    full = pd.DataFrame({"net": [10.0, -3.0], "montant": [100.0, 100.0]}, index=["X", "Y"])
    half = pd.DataFrame({"net": [5.0, 2.0], "montant": [50.0, 50.0]}, index=["X", "Z"])
    t = prepare(combine(["X", "Y", "Z", "W"], full, half, 1000))
    assert t.apport.tolist() == [0.005, -0.003, -0.002, 0.0]
    assert describe(t)["grands"] == 1 and describe(t)["pertes"] == 1 and describe(t)["achats"] == 2
    for name in ["A", "B", "C", "D1", "D2"]:
        t[name] = [np.nan, 1, 1, 0]
    t["annee"] = 2023
    t["entry"] = pd.Timestamp("2023-02-02")
    detail, gaps = tables(t)
    assert detail.query("periode=='total' and groupe=='absent'").grands.eq(1).all()
    assert gaps.ecart.isna().all()
