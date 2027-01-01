"""E130 · Contrôles hors réseau et hors SQL."""
from datetime import date
from pathlib import Path

import pandas as pd
import pytest

from backtesting.winner_campaign_replay import validate_scores
from backtesting.winner_exclusions import apply_exclusions
from common.universe_files import (US_RETIRED_SYMBOLS, US_SIP_EXCLUSIONS,
    matches_us_model_universe, us_coverage_symbols)
from modelFactory.oracle_path.predict import coverage_minimum, validate_prediction_coverage

DOC = Path("doc/backtesting/us_e130_20270101")


def test_e130_operational_universes():
    archive = Path("doc/backtesting/us_e49_univers_20261227/e49_1788.txt")
    old = set(archive.read_text(encoding="utf-8-sig").strip().split(","))
    for folder in ("univers", "univers_batch"):
        current = Path("config", folder, "univers_filtred_tradable.txt").read_text().strip().split(",")
        assert len(current) == 1626
        assert sorted(current) == us_coverage_symbols(old)
        assert matches_us_model_universe(current, old)
        assert not matches_us_model_universe(current[1:], old)
    assert len(old) == 1788 and old - set(current) == US_RETIRED_SYMBOLS
    assert us_coverage_symbols(old, eligible=current[1:] + ["TKOMY"]) == sorted(current[1:])
    assert coverage_minimum(1626, {}, .93) == 1513


def test_e130_documented_decisions():
    otc = pd.read_csv(DOC / "otc_95.csv", sep=";")
    other = pd.read_csv(DOC / "autres_65.csv", sep=";")
    assert len(otc) == 95 and len(other) == 65
    assert set(otc.symbol) | set(other.symbol) == US_SIP_EXCLUSIONS
    assert len(US_SIP_EXCLUSIONS) == 160
    assert otc.loc[~otc.negociable_paper, "symbol"].tolist() == ["TKOMY"]
    assert otc.loc[otc.negociable_paper, "fractionnable"].sum() == 81
    assert not otc.achat_sur_marge.any() and otc.vente_a_decouvert.sum() == 53
    assert other.motif.value_counts().to_dict() == {
        "inactif après fusion": 50, "ancien code": 14, "flux OTC non souscrit": 1}
    assert other.loc[other.negociable_paper, "symbol"].tolist() == ["BNPQY"]
    assert other.loc[other.motif.eq("ancien code"), "autre_code"].notna().all()


@pytest.mark.parametrize("observed", [29, 30])
def test_e130_coverage_parity(observed):
    day = date(2023, 1, 3)
    kept = [f"S{i:02}" for i in range(32)]
    retired = ["AAGIY", "TKOMY", "ATKR", "DD", "MLI"]
    names = kept + retired
    protocol = dict(min_daily_universe=20, directional_contract=dict(oracle_top_n=10))
    folds = {"2022-01-04": dict(model_sha256="weights", metrics=dict(
        train_available_max="2021-06-30", val_available_max="2021-12-31"))}
    rows = pd.DataFrame([dict(date=pd.Timestamp(day), trade_date=day, symbol=s,
        proba_extreme=.99 if s in retired else .9, fold_start="2022-01-04",
        lineage_fold_start="2022-01-04", model_available_date="2021-12-31",
        model_sha256="weights", feature_profile_sha256="profile",
        target_name="oracle_path_extreme10", target_horizon=10) for s in kept[:observed] + retired])

    def replay():
        return validate_scores(rows, profile_hash="profile", folds=folds, expected_days=[day],
            top_n=10, horizon=10, min_coverage=.93, coverage_symbols=names, contract=protocol)

    if observed < 30:
        with pytest.raises(ValueError, match="29/32"):
            validate_prediction_coverage(rows, names, [day], protocol, .93)
        with pytest.raises(ValueError, match="29/32"):
            replay()
    else:
        validate_prediction_coverage(rows, names, [day], protocol, .93)
        picked, removed = apply_exclusions(replay(), US_RETIRED_SYMBOLS)
        assert set(removed.symbol) == set(retired)
        assert picked.symbol.tolist() == kept[:5]

