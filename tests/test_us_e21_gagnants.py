from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from scripts.research import us_e21_gagnants as study
from scripts.research import us_e21_portfolio as replay


def bars(n=1):
    return [np.full((n, k), 100.0) for k in (11, 10, 10)]


def test_stop_priority_and_ambiguous_peak():
    op, lo, hi = bars(3)
    lo[:, 1] = 94
    hi[:, 1] = 120
    hi[:, 2] = 200
    hi[1, 0] = 117
    op[2, 1] = 118
    y = study.outcomes(op, lo, hi)
    assert y.stop3.tolist() == [1, 1, 1]
    assert y.touch15.tolist() == [0, 1, 1]
    assert y.upper15.tolist() == [1, 1, 1]
    assert not y.upper25.any() and not y.gain5.any()
    np.testing.assert_allclose(y.net, 0.95 * 0.9992 / 1.0008 - 1)


def test_gap_exits_before_high_and_stop3_boundary():
    op, lo, hi = bars()
    op[0, 3] = 90
    lo[0, 3] = 89
    hi[0, 3] = 200
    row = study.outcomes(op, lo, hi).iloc[0]
    assert row.stop and not row.stop3 and not row.upper5
    assert row.net == pytest.approx(0.90 * 0.9992 / 1.0008 - 1)


def test_only_open_on_expiry_and_fees():
    op, lo, hi = bars(3)
    op[:, -1] = [115, 116, 94]
    y = study.outcomes(op, lo, hi)
    assert y.gain15.tolist() == y.touch15.tolist() == [0, 1, 0]
    assert not y.stop.any()
    assert y.net.iloc[2] < -0.06
    with pytest.raises(ValueError, match="Horizon"):
        study.outcomes(op, lo[:, :9], hi)


def test_probabilities_and_priority():
    p = pd.DataFrame([[0.5, 0.4, 0.45, 0.2, 0.6, 0.35, 0.3, 0.5, 0.5]], columns=study.TARGETS)
    adj = study.coherent(p)
    np.testing.assert_allclose(adj.iloc[0], [0.5, 0.4, 0.4, 0.2, 0.6, 0.4, 0.4, 0.3, 0.5])
    scores = study.strategies(adj).iloc[0]
    assert scores.ladder == pytest.approx(8.5)
    assert scores.e21 == pytest.approx(6)
    assert scores.safe == -0.5


def test_strict_maturity_and_selection():
    v = pd.DataFrame(
        {
            "date": pd.to_datetime(["2024-12-01"] * 2 + ["2025-01-03"] * 2),
            "available": pd.to_datetime(["2024-12-31", "2025-01-01", None, None]),
            "valid": True,
            "net": [0.1, 0.2, None, None],
            "selected": [False, True, True, False],
        }
    )
    train, test = study.hist.split(v, 2025)
    assert train.index.tolist() == [0]
    assert test.index.tolist() == [2]


def test_future_results_do_not_affect_ranks_and_missing_keeps_place():
    d = SimpleNamespace(signal="2025-01-03", names=list("ABCD"))
    v = pd.DataFrame(
        dict(
            date=pd.Timestamp(d.signal),
            symbol=d.names,
            net=[0.1, 0.2, -0.1, 0.4],
            **{arm: [0, np.nan, 0.3, 0.1] for arm in study.ARMS[1:]},
        )
    )
    ranks = replay.scores(v, [d])
    assert ranks == replay.scores(v.assign(net=np.nan), [d])
    assert ranks["e21"] == [{"C": 0, "D": 1, "A": 2}]
    assert replay.order(d.names, ranks["e21"][0]) == list("CBAD")
    with pytest.raises(ValueError, match="slate"):
        replay.scores(v.iloc[:3], [d])
