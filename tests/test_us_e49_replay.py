"""E49 uses real pilot sizing before the E42/E43 multipliers."""

from types import SimpleNamespace

import numpy as np
import pandas as pd

from backtesting.winner_pilot_data import Prices
from scripts.research import us_e49_replay as e49


def test_identical_guide_and_independent_sizing(monkeypatch, tmp_path):
    monkeypatch.setattr(e49, "DOC", tmp_path)
    monkeypatch.setattr("database.connection.get_sqlalchemy_engine", lambda **kw: SimpleNamespace(dispose=lambda: None))
    dates = pd.bdate_range(end="2026-01-05", periods=62)
    day, signal = dates[-1], dates[-2]
    frame = pd.DataFrame(100.0, index=dates, columns=["A", "SPY"])
    prices = Prices({"open": frame, "low": frame, "close": frame})
    scores = pd.DataFrame(
        [
            {
                "trade_date": signal,
                "rank": 1,
                "oracle_rank": 1,
                "ev": 0.03,
                "symbol": "A",
                "long_probability": 0.8,
                "p2_score": 0.6,
                "fold_start": "2025-07-10",
                "long_model_sha256": "hash",
            }
        ]
    )
    scores.rename(columns={"trade_date": "date"}).to_csv(tmp_path / "per-symbol-ranking.csv", index=False)
    monkeypatch.setattr(e49, "risk_factors", lambda *a: {signal: {"A": {"E42": 0.75, "E43": 1.0}}})
    args = SimpleNamespace(
        oracle_batch_id=e49.BATCH, cost_per_leg_bps=8.0, initial_equity=100000.0, margin_interest_annual=0.065
    )
    config = e49.PilotSettings(sizing="P2-P4", mixed_protection=True)

    def tape(symbols):
        return {s: (False, np.array([[100.0, 100.0, 101.0]])) for s in symbols}

    result = e49.compare(args, tmp_path, config, prices, scores, [(day.date(), 61, day, 1, tape, [])])
    equity = pd.read_csv(tmp_path / "equity.csv").iloc[0]
    assert equity.B29_8 == result.equity_curve.iloc[0] == equity.E43_8
    assert 100000 < equity.E42_8 < equity.B29_8
    assert equity.E42_18 < equity.E42_8
