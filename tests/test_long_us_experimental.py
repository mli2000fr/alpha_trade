from datetime import date

import pandas as pd
import pytest

from service.long_us import monitor
from service.long_us.__main__ import generate, plan
from service.long_us.data import cutoff, ny
from service.long_us.detector import detect
from service.long_us.report import dashboard

DAY = pd.Timestamp("2026-12-03")
PRIOR, PERIOD = plan(DAY.date(), DAY + pd.Timedelta(hours=15))


@pytest.fixture
def sample():
    rows = []
    iv = []
    symbols = [f"US{i:02}" for i in range(60)]
    for i, symbol in enumerate(symbols):
        for j, d in enumerate(PRIOR):
            rows.append((symbol, d, d + pd.Timedelta(hours=23), 100 + (i - 30) * j / 100, 1000000))
        for d in PRIOR[-3:]:
            iv.append((symbol, d, d + pd.Timedelta(hours=23), 0.25 + i / 100, 0.23 + i / 100))
    t = PRIOR[-1] + pd.Timedelta(hours=23)
    fund = pd.DataFrame(
        [
            ("US00", "10-Q", "2026-11-06", "2026-09-30", 0.2, 0.1, 0.15),
            ("US00", "10-Q", "2025-11-06", "2025-09-30", 0.2, 0.1, 0.12),
            ("US01", "10-Q", "2026-11-06", "2025-09-30", 0.2, 0.1, 0.15),
        ],
        columns=["symbol", "form", "d", "period_end", "roe", "growth", "margin"],
    )
    for col in ("d", "period_end"):
        fund[col] = pd.to_datetime(fund[col])
    return {
        "bars": pd.DataFrame(rows, columns=["symbol", "d", "t", "c", "v"]),
        "iv": pd.DataFrame(iv, columns=["symbol", "d", "t", "ci", "pi"]),
        "events": pd.DataFrame({"symbol": ["NONE"], "d": [DAY], "t": [t]}),
        "borrow": pd.DataFrame({"symbol": symbols, "tradable": 1, "t": t}),
        "sector": pd.DataFrame({"symbol": symbols, "sector": ["A"] * 30 + ["B"] * 30, "t": t, "d": PRIOR[-1]}),
        "opening": pd.DataFrame({"symbol": symbols, "n": 60, "nu": 60, "a": 100.0, "z": 101.0, "t": t}),
        "macro": pd.DataFrame({"d": PRIOR[-6:], "val": [4.0, 4.0, 4.0, 4.0, 4.0, 3.9], "t": t}),
        "fund": fund.assign(t=t),
    }


def test_four_dimensions_and_controls(sample):
    f, rep = detect(DAY, PRIOR, sample)
    assert 0 < rep["selected"] <= 20 and rep["quality"] == 1
    assert f.index[0] == "US00" and f.loc["US00", "margin_yoy"] == pytest.approx(0.03)
    assert pd.isna(f.loc["US01", "quality"])
    assert f.loc["US00", "quality"] > 50
    assert f.loc["US00", "iv3"] == pytest.approx(0.24)
    assert f.iv_score_rank.nunique() == 60 and f.dip_iv_rank.nunique() == 60
    assert f.score.between(0, 100).all() and f[f.selected].score.ge(60).all()
    assert f.loc["US00", "context"] < f.loc["US59", "context"]
    sample["macro"]["val"] = [4.0, 4.0, 4.0, 4.0, 4.0, 4.1]
    bear, _ = detect(DAY, PRIOR, sample)
    assert bear.loc["US00", "score"] < f.loc["US00", "score"]


def test_late_missing_failed_and_actions(sample):
    x = sample["iv"]
    x.loc[(x.symbol == "US01") & (x.d == PRIOR[-3]), "t"] = cutoff(PRIOR[-2])
    x.loc[x.symbol == "US02", "pi"] = float("nan")
    x["status"] = "COMPLETED_WITH_WARNINGS"
    x["run_id"] = "test"
    x.loc[x.symbol == "US03", "status"] = "FAILED"
    sample["events"]["symbol"] = "US04"
    sample["borrow"].loc[5, "tradable"] = 0
    bars = sample["bars"]
    bars.loc[(bars.symbol == "US06") & (bars.d == PRIOR[-5]), "c"] = 0
    bars.loc[(bars.symbol == "US07") & (bars.d == PRIOR[-1]), "t"] = cutoff(DAY)
    f, rep = detect(DAY, PRIOR, sample)
    assert rep["warnings"]["iv"] == 1
    assert not set(f.index) & {f"US{i:02}" for i in range(1, 7)}
    assert f.loc["US07", "age"] == 2
    assert f.loc["US07", "price_day"] == PRIOR[-2]


def test_no_backfill_no_forced_pick(sample):
    sample["iv"] = sample["iv"][sample["iv"].d != PRIOR[-2]]
    f, rep = detect(DAY, PRIOR, sample)
    assert f.empty and rep["status"] == "ABSTENTION_COUVERTURE"
    assert rep["coverage_iv"][str(PRIOR[-2].date())] == 0


def test_future_revisions_do_not_change_ranking(sample):
    expected, _ = detect(DAY, PRIOR, sample)
    for k, data in list(sample.items()):
        future = data.assign(t=cutoff(DAY))
        for c in ("ci", "pi", "c", "roe", "val", "z", "tradable"):
            if c in future:
                future[c] = 0
        sample[k] = pd.concat([data, future], ignore_index=True)
    actual, _ = detect(DAY, PRIOR, sample)
    pd.testing.assert_frame_equal(expected, actual)


def test_missing_optional_inputs(sample):
    for k in ("opening", "macro", "sector", "fund"):
        sample[k] = sample[k].iloc[:0]
    f, meta = detect(DAY, PRIOR, sample)
    assert f.score.notna().all() and f.hour_missing.all() and f.rate_missing.all()
    assert meta["quality"] == 0 and meta["sectors"] == 0


def test_nyse_calendar_and_clocks():
    with pytest.raises(ValueError):
        plan(date(2026, 12, 25), pd.Timestamp("2026-12-26"))
    with pytest.raises(ValueError):
        plan(DAY.date(), DAY)
    assert PERIOD.index[-1] == pd.Timestamp("2026-12-16")
    assert ny(pd.Timestamp("2026-10-29 09:30")).hour == 13
    assert ny(pd.Timestamp("2026-12-03 09:30")).hour == 14
    assert plan(None, DAY)[1].index[0] == PRIOR[-1]


def test_freeze_follow_and_replay(monkeypatch, tmp_path, sample):
    import service.long_us.__main__ as cli

    early = DAY + pd.Timedelta(hours=13, minutes=5)
    monkeypatch.setattr(cli.data, "inputs", lambda *_: sample)
    monkeypatch.setattr(cli, "clock", lambda: early)
    key = generate(None, tmp_path, DAY.date(), early)
    assert key.parent.name == "prospectif"
    _, scores = monitor.read(key)
    sample["bars"]["c"] = 0
    assert generate(None, tmp_path, DAY.date(), early) == key
    pd.testing.assert_frame_equal(monitor.read(key)[1], scores)
    summary = monitor.follow(None, tmp_path, early)
    assert summary.status.iloc[0] == "EN_ATTENTE"
    late = DAY + pd.Timedelta(days=17)
    monkeypatch.setattr(cli, "clock", lambda: late)
    replay = generate(None, tmp_path, DAY.date(), late)
    assert replay.parent.name == "rejeu" and monitor.read(replay)[1].empty
    prices = pd.MultiIndex.from_product([scores.index, PERIOD.index], names=["symbol", "d"]).to_frame(index=False)
    prices = prices.assign(t=late, o=100.0, c=110.0, v=100)
    prices.loc[(prices.symbol == "US01") & (prices.d == PERIOD.index[1]), "v"] = 0
    events = pd.DataFrame({"d": [PERIOD.index[2]], "symbol": ["US00"]})
    monkeypatch.setattr(monitor, "prices", lambda *_: (prices, events))
    summary = monitor.follow(None, tmp_path, late)
    live = summary[summary["mode"] == "prospectif"].iloc[0]
    assert live.status == "INCOMPLET" and live.detector_net == pytest.approx(9.8)
    assert live.universe_missing == 2 and live.iv_missing == 2
    dashboard(tmp_path, summary)
    assert "US00" in (tmp_path / "index.html").read_text(encoding="utf-8")


def test_morning_profile_uses_paris_clock_and_earlier_receipts(sample):
    from service.long_us.data import morning_cutoff

    assert morning_cutoff(pd.Timestamp("2026-12-03")) == pd.Timestamp("2026-12-03 05:10")
    assert morning_cutoff(pd.Timestamp("2026-07-01")) == pd.Timestamp("2026-07-01 04:10")
    sample["iv"].loc[sample["iv"].d == PRIOR[-1], "t"] = DAY + pd.Timedelta(hours=6)
    frame, report = detect(DAY, PRIOR, sample, decision_cutoff=morning_cutoff)
    assert frame.empty and report["status"] == "ABSTENTION_COUVERTURE"
    assert report["cutoff_utc"] == "2026-12-03T05:10:00Z"
    assert len(detect(DAY, PRIOR, sample)[0]) == 60


def test_scheduled_batch_freezes_prospective_session(monkeypatch, tmp_path, sample):
    from unittest.mock import MagicMock

    import service.long_us.__main__ as cli
    from service.long_us import batch

    now = pd.Timestamp("2026-12-03 05:15")
    engine = MagicMock()
    con = engine.connect.return_value.__enter__.return_value
    monkeypatch.setattr(monitor, "MORNING_ROOT", tmp_path)
    monkeypatch.setattr(batch, "clock", lambda: now)
    monkeypatch.setattr(cli, "clock", lambda: now)
    monkeypatch.setattr(cli.data, "inputs", lambda *args, **kwargs: sample)
    result = batch.collect(engine, {}, "test", True)
    assert result.details["session"] == "2026-12-03"
    engine.connect.assert_not_called()
    result = batch.collect(engine, {}, "test", False)
    assert result.details["mode"] == "prospectif" and 0 < result.persisted <= 20
    assert (tmp_path / "prospectif" / "2026-12-03" / "selection.csv").exists()
    con.exec_driver_sql.assert_called_once_with("START TRANSACTION READ ONLY")
    con.rollback.assert_called_once()
    monkeypatch.setattr(batch, "clock", lambda: pd.Timestamp("2026-12-25 05:15"))
    assert batch.collect(engine, {}, "test", False).details["skip_reason"]
