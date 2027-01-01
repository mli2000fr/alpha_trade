from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pandas as pd

from common.universe_files import E126_EXCLUSIONS, US_RETIRED_SYMBOLS, load_universe_file_symbols, matches_us_model_universe
from scripts.research.us_e126_audit import changes
from scripts.research.us_e126_modeles import scenario
from scripts.research.us_e126_replay import REMOVED, filtered


def test_current_us_files_and_frozen_source():
    assert E126_EXCLUSIONS == REMOVED == {"DD", "MLI"}
    for folder in ["univers", "univers_batch", "univers_bis"]:
        for path in (Path("config") / folder).glob("*.txt"):
            raw = path.read_text(encoding="utf-8-sig")
            assert not ({s.strip().upper() for line in raw.splitlines() for s in line.split(",")} & REMOVED), path
    archive = Path("doc/backtesting/us_e49_univers_20261227/e49_1788.txt")
    old = archive.read_text().strip().split(",")
    assert len(set(old)) == 1788
    for folder in ["univers", "univers_batch"]:
        symbols = load_universe_file_symbols(f"universe-file:config/{folder}/univers_filtred_tradable.txt")
        assert symbols == [s for s in old if s not in US_RETIRED_SYMBOLS] and len(symbols) == 1626
        assert matches_us_model_universe(symbols, old)
        assert not matches_us_model_universe(symbols[1:], old)
        assert not matches_us_model_universe([*symbols, "UNKNOWN"], old)


def test_refresh_does_not_restore_retired_symbols(tmp_path):
    folder = tmp_path / "univers_batch"
    folder.mkdir()
    (folder / "refresh.txt").write_text("DD,dd,MLI, mli,DDC,DDS,MLIX,AAPL")
    assert load_universe_file_symbols("universe-file:refresh.txt", directory=folder) == ["DDC", "DDS", "MLIX", "AAPL"]


def test_serving_drops_before_selection(monkeypatch):
    from backtesting import per_symbol_selection as ps
    from service.q051_paper import pipeline

    x = pd.DataFrame({"symbol": ["DD", "MLI", "DDS", "KLAC", "SBS", "AAPL"]})
    monkeypatch.setattr(ps, "attach_calibration_auc", lambda z, _root: z)
    monkeypatch.setattr(ps, "select_per_symbol", lambda z, _settings, **kw: z)
    monkeypatch.setattr(
        pipeline,
        "reference",
        lambda: {
            "selection": {"oracle_fraction": 0.1, "long_top_n": 10, "min_long_probability": 0.5, "min_long_auc": 0.5}
        },
    )
    z, policy = pipeline.rank_selection(x, None, 1786)
    assert z.symbol.tolist() == ["DDS", "KLAC", "SBS", "AAPL"]
    assert policy.oracle_top_n == 179 and len(x) == 6


def test_scale_break_uses_relative_change_and_preserves_input():
    dates = pd.bdate_range("2026-03-02", periods=4)
    bars = pd.DataFrame(
        {
            "date": dates,
            "symbol": "X",
            "open": [50.0, 50.0, 100.0, 50.0],
            "volume": 100,
            "data_source": "fixture",
            "is_filled": 0,
        }
    )
    for key in ["high", "low", "adj_close", "close"]:
        bars[key] = bars.open
    p = SimpleNamespace(
        dates=dates, cols={"X": 0}, open=np.ones((4, 1)) * 100, close=np.ones((4, 1)) * 100, split=np.ones((4, 1))
    )
    x = changes(bars, p)
    assert x.divergence.tolist() == [False, False, True, True]
    y = scenario(bars, x[x.divergence])
    assert y.close.eq(50).all() and bars.close.iloc[2] == 100
    assert y.volume.equals(bars.volume)


def test_replay_does_not_promote_a_replacement():
    def slate():
        return {"base": [SimpleNamespace(symbol=s) for s in ["DD", "SBS", "MLI", "AAPL", "KLAC"]]}

    days = {"2026-05-06": slate(), "2026-05-07": slate(), "2026-06-01": slate()}
    assert [[v.symbol for v in x["base"]] for x in filtered(days, True).values()] == [
        ["SBS", "AAPL", "KLAC"],
        ["AAPL", "KLAC"],
        ["AAPL"],
    ]
    assert [v.symbol for v in filtered({"2026-06-01": slate()})["2026-06-01"]["base"]] == ["SBS", "AAPL", "KLAC"]
