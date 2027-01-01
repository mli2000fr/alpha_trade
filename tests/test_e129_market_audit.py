from decimal import Decimal as D
from unittest.mock import Mock

import pandas as pd
import pytest

from modelFactory.oracle_path import split_checks as checks
from scripts import repair_e129_splits as repair
from scripts.research.us_e129_audit import consecutive


def row(day, price, volume):
    return dict(symbol="MNST", day=day, src="eodhd_eod", mirror="eodhd_eod",
                **{k: D(price) for k in repair.PRICES}, volume=volume, daily_return=D("-.5"))


def test_separate_price_volume_and_return():
    old = [row("2026-07-10", "90", 100), row("2026-07-13", "45", 400),
           row("2026-08-11", "45", 200)]
    out = repair.correct(old)
    assert [r["open"] for r in out] == [45, 45, 45]
    assert [r["volume"] for r in out] == [200, 200, 200]
    assert out[1]["daily_return"] == 0
    assert old[0]["close"] == 90


def test_nonuniform_segments_and_overlap():
    f = repair.factors
    assert f("SNEX", "2026-06-18") == (1, 1)
    assert f("SNEX", "2026-06-22") == (D(1)/D("1.5"), D("1.5"))
    assert f("SNEX", "2026-07-13") == (1, D(1)/D("1.5"))
    assert f("SNEX", "2026-07-20") == (1, 1)
    assert f("MNST", "2020-01-02") == (D(".5"), 1)
    assert f("SITM", "2026-11-30") == (1, 1)
    assert f("SPGI", "2026-06-03") == (1, 1)
    assert f("AVB", "2026-08-14")[0] == D("2.793")
    assert f("REZI", "2026-08-04") == (1, 1)
    assert f("EMBJ", "2026-10-12") == (D(".25"), 4)


def test_dry_apply_restore_and_partial_refusal(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    old = [row("2026-07-10", "90.00000000", 100)]
    fixed = repair.correct(old)
    conn = Mock()
    conn.scalar.side_effect = ["alpha_trade", 2]*5
    monkeypatch.setattr(repair, "BEFORE", repair.digest(old))
    monkeypatch.setattr(repair, "AFTER", repair.digest(fixed))
    monkeypatch.setattr(repair, "read", Mock(side_effect=[old, old, fixed, fixed, fixed, old, []]))
    update = Mock()
    monkeypatch.setattr(repair, "update", update)
    repair.run(conn)
    assert not update.called
    repair.run(conn, True)
    backup, = tmp_path.rglob("*.json.gz")
    repair.run(conn, True)
    update.assert_called_once_with(conn, fixed, fixed)
    repair.run(conn, True, backup)
    update.assert_called_with(conn, old, old)
    with pytest.raises(ValueError, match="Photographie"):
        repair.run(conn, True)
    assert update.call_count == 2


def test_regression_and_new_uniform_split(monkeypatch):
    a, b, ratio, amount = checks.REPAIRED["MNST"][0]
    x = pd.DataFrame(dict(symbol=["MNST"]*2, date=pd.to_datetime([a,b]),
                          close=[100., 100.], open=[100., 100*ratio], volume=[1., amount/100]))
    monkeypatch.setattr(checks, "load_bars", lambda *_: x)
    def run():
        return checks.check_adjustments(None, ["MNST"], "2026-07-13", b)
    assert run()["revision"] == "E129-1"
    x[["close","open"]] /= 2
    x.volume *= 2
    assert run()["revision"] == "E129-1"
    x.volume *= 2
    with pytest.raises(ValueError, match="MNST"):
        run()


def test_training_checks_missing_suspended_and_volume():
    dates = pd.bdate_range("2026-01-01", periods=42)
    f = pd.DataFrame(dict(symbol="AAA", date=dates[:-1], open=10., low=10., high=10.,
                          close=10., volume=[10]*20+[150]*20+[0], is_filled=0))
    result = checks.review_bars(f, dates, ["AAA", "BBB"])
    assert result["BBB"]["absent"] and result["AAA"]["retard"] == 1
    assert result["AAA"]["sans_volume_ou_remplies"] == 1
    assert len(result["AAA"]["variations_volume_20_seances"]) == 1
    with pytest.raises(ValueError, match="Plusieurs"):
        checks.review_bars(pd.concat([f,f]), dates, ["AAA"])
    f.loc[0,"low"] = 20
    with pytest.raises(ValueError, match="OHLCV"):
        checks.review_bars(f, dates, ["AAA"])


def test_streak_does_not_cross_symbols():
    df = pd.DataFrame({"symbol":list("AAABB"), "zero":[False,True,True,True,False]})
    assert consecutive(df, df.zero).tolist() == [0,2,2,1,0]
