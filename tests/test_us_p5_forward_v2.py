from datetime import UTC, datetime, timedelta
import json
from types import SimpleNamespace

import pytest

from scripts.research import us_p5_forward_v2 as v2


OPEN = datetime(2026, 12, 23, 14, 30, tzinfo=UTC)
PREVIOUS = SimpleNamespace(session_date=(OPEN-timedelta(days=1)).date(),
                           close_at_utc=OPEN-timedelta(hours=17, minutes=30))
SESSION = SimpleNamespace(session_date=OPEN.date(), open_at_utc=OPEN,
                          close_at_utc=OPEN+timedelta(minutes=10))


def test_freeze_is_immutable_and_requires_preopen(tmp_path):
    payload = dict(weights={'P1-A': [['X', .15]], 'P2-P4': [['Y', .16]]})
    rec = v2.decision(tmp_path, PREVIOUS, SESSION, now=OPEN-timedelta(minutes=1),
                      loader=lambda *a: payload)
    assert rec['status'] == 'FROZEN'
    def forbidden(*args):
        raise AssertionError('late signal reconstruction')
    assert v2.decision(tmp_path, PREVIOUS, SESSION, now=OPEN, loader=forbidden) == rec


def test_missed_day_does_not_read_late_source(tmp_path):
    def forbidden(*args):
        raise AssertionError('late signal reconstruction')
    rec = v2.decision(tmp_path, PREVIOUS, SESSION, now=OPEN, loader=forbidden)
    assert rec['status'] == 'NO_PREOPEN_SNAPSHOT'
    assert rec['weights'] == {'P1-A': [], 'P2-P4': []}


def test_settle_uses_three_independent_books_and_sip_cache(tmp_path, monkeypatch):
    rec = v2.decision(tmp_path, PREVIOUS, SESSION, now=OPEN-timedelta(minutes=1),
        loader=lambda *a: dict(weights={'P1-A': [['X', .15]], 'P2-P4': [['Y', .16]]}))
    accounts = v2.books()
    def fetch(session, symbols):
        assert symbols == {'X', 'Y', 'SPY'}
        return dict(events=[], bars={s: [dict(t=(OPEN+timedelta(minutes=m)).isoformat(),
            o=100, l=99, h=102, c=101, v=10) for m in (0, 5)] for s in symbols})
    monkeypatch.setattr(v2.prices, 'fetch', fetch)
    result = v2.settle(tmp_path, SESSION, 0, rec, accounts, {})
    assert result['status'] == 'FROZEN' and not result['missing_bars']
    assert set(accounts['P1-A'].held) == {'X'}
    assert set(accounts['P2-P4'].held) == set(accounts['P2-P4-MIXED'].held) == {'Y'}
    assert accounts['P2-P4'].held is not accounts['P2-P4-MIXED'].held
    assert accounts['P2-P4'].nav == pytest.approx(accounts['P2-P4-MIXED'].nav)
    assert accounts['P2-P4-MIXED'].mixed.closes
    def forbidden(*args):
        raise AssertionError('replay must use the sealed SIP file')
    monkeypatch.setattr(v2.prices, 'fetch', forbidden)
    again = v2.books()
    v2.settle(tmp_path, SESSION, 0, rec, again, {})
    assert v2.summary(again['P2-P4']) == v2.summary(accounts['P2-P4'])


def test_protocol_cannot_be_silently_replaced(tmp_path):
    v2.plan(tmp_path)
    spec = json.loads((tmp_path/'protocol.json').read_text(encoding='utf8'))
    spec['fee_per_leg'] = .01
    (tmp_path/'protocol.json').write_text(json.dumps(spec), encoding='utf8')
    with pytest.raises(ValueError, match='Protocole prospectif'):
        v2.plan(tmp_path)
