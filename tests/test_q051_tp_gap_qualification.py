"""Conservative gap fills are qualified without admitting impossible TP exits."""
import pytest

from scripts.research.qualify_q051_tp_grid_20261204 import qualify_tp_fill


@pytest.mark.parametrize('reason,bar', [
    ('TP_GAP_CAPPED', dict(open=145., high=150., low=140.)),
    ('TP', dict(open=120., high=135., low=98.)),
])
def test_native_reachable_tp(reason, bar):
    qualify_tp_fill(entry=100., price=130., tp=.30, reason=reason, bar=bar)


@pytest.mark.parametrize('price,reason,bar', [
    (131., 'TP_GAP_CAPPED', dict(open=145., high=150., low=140.)),
    (130., 'TP', dict(open=120., high=129., low=98.)),
    (130., 'TP', dict(open=120., high=135., low=90.)),
    (130., 'TP_GAP_CAPPED', dict(open=120., high=135., low=98.)),
])
def test_rejects_bad_price_no_touch_stop_first_or_wrong_gap(price, reason, bar):
    with pytest.raises(ValueError):
        qualify_tp_fill(entry=100., price=price, tp=.30, reason=reason, bar=bar)
