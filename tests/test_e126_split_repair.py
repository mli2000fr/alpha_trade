from decimal import Decimal
from unittest.mock import Mock

import pandas as pd
import pytest

from modelFactory.oracle_path import split_checks
from scripts import repair_e126_splits as repair


def bar(symbol, day, value, volume, ret=None):
    return dict(symbol=symbol, day=day, volume=volume, daily_return=ret,
                **{field: Decimal(value) for field in repair.PRICES})


def test_klac_mixed_scales():
    rows = [bar("KLAC", "2026-05-29", "1921.71", 1144431),
            bar("KLAC", "2026-06-01", "194.004", 73610100, -1),
            bar("KLAC", "2026-06-02", "204.52", 106112600),
            bar("KLAC", "2026-06-03", "2125.1101", 1001212, 9),
            bar("KLAC", "2026-06-09", "213.937", 163659800),
            bar("KLAC", "2026-06-12", "254.54", 10069200),
            bar("KLAC", "2026-06-18", "259.56", 0)]
    fixed = repair.correct(rows)
    assert fixed[0]["vwap"] == Decimal("192.171")
    assert fixed[1]["daily_return"] == Decimal(".009538")
    assert fixed[2]["close"] == rows[2]["close"]
    assert fixed[3]["daily_return"] == Decimal(".039072")
    assert fixed[4]["volume"] == 16365980
    assert fixed[5] == rows[5]
    assert fixed[6]["volume"] == 26167269


def test_sbs_includes_first_post_split_return():
    prev, day = repair.correct([bar("SBS", "2026-05-06", "33.16", 1999619),
                                bar("SBS", "2026-05-07", "6.37", 5047800, -1)])
    assert prev["volume"] == 9998095 and prev["adj_close"] == Decimal("6.632")
    assert day["daily_return"] == Decimal("-.039505")
    assert day["volume"] == 5047800


@pytest.mark.parametrize("date,factor", [
    ("1999-01-22", 480), ("2000-06-27", 240), ("2001-09-17", 120), ("2006-04-07", 60),
    ("2007-09-11", 40), ("2021-07-19", 40), ("2021-07-20", 10), ("2024-06-10", 1)])
def test_nvda_volume_already_adjusted(date, factor):
    row, = repair.correct([bar("NVDA", date, 480, 749058833)])
    assert row["close"] == 480 // factor
    assert row["volume"] == 749058833 and row["daily_return"] is None


def test_backup_restore_idempotence_and_partial_history(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    conn = Mock()
    conn.scalar.side_effect = ["alpha_trade", 2] * 4
    original = [bar("SBS", "2026-05-06", "33.16", 1999619)]
    fixed = repair.correct(original)
    monkeypatch.setattr(repair, "BEFORE", repair.digest(original))
    monkeypatch.setattr(repair, "AFTER", repair.digest(fixed))
    read = Mock(side_effect=[original, fixed, fixed, fixed, original, []])
    monkeypatch.setattr(repair, "read_rows", read)
    update = Mock()
    monkeypatch.setattr(repair, "update", update)
    repair.run(conn, apply=True)
    backup, = tmp_path.rglob("*.json.gz")
    repair.run(conn, apply=True)
    update.assert_called_once_with(conn, fixed, fixed)
    repair.run(conn, apply=True, restore=backup)
    update.assert_called_with(conn, original, original)
    with pytest.raises(ValueError, match="Migration refusée"):
        repair.run(conn, apply=True)
    assert update.call_count == 2


def test_training_guard_includes_warmup(monkeypatch):
    bars = pd.DataFrame(dict(symbol=["NVDA"]*2, date=pd.to_datetime(["2024-06-07", "2024-06-10"]),
                             open=[1197.7, 120.37], close=[1208.88, 121.79], adj_close=[1208.88, 121.79]))
    monkeypatch.setattr(split_checks, "load_bars", lambda *_: bars)
    check = split_checks.check_adjustments
    assert check(None, ["OTHER"], "2025-01-01", "2025-12-31") is None
    with pytest.raises(ValueError, match="NVDA 2024-06-10"):
        check(None, ["NVDA"], "2025-01-01", "2025-12-31")
    bars.loc[0, ["open", "close", "adj_close"]] /= 10
    assert check(None, ["NVDA"], "2025-01-01", "2025-12-31")["revision"] == "E126-1"
