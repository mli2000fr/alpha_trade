"""Pilot dispersion on completed closes and independent future labels."""

import numpy as np
import pandas as pd
import pytest

from scripts.research.us_e96_forecast import outcomes, spaced, summarize
from scripts.research.us_e96_replay import divergence, proposals, signals_for


def test_before_open_and_threshold():
    marks = np.full((15, 5), 20000.0)
    marks[9] = [20400, 19400, 20100, 20100, 20000]
    row = divergence(marks)
    assert not row.divided.iloc[:10].any()
    assert row.loc[10, "spread"] == pytest.approx(0.05)
    assert row.loc[10, ["divided", "widening", "early"]].all()
    marks[10:] = 500.0
    pd.testing.assert_frame_equal(row.iloc[:11], divergence(marks).iloc[:11])
    marks[9, 1] = 19401.0
    assert not divergence(marks).divided.iat[10]


@pytest.mark.parametrize(
    ("earlier", "last", "expected"),
    [
        ([20000] * 5, [24000, 21000, 20000, 20000, 20000], [False] * 3),
        ([20000] * 5, [19600, 19900, 18000, 20000, 20000], [False] * 3),
        ([20000] * 5, [20100, 18500, 20000, 20000, 20000], [True, True, False]),
        ([24000, 16000, 20000, 20000, 20000], [25200, 15200, 20000, 20000, 20000], [True, False, True]),
    ],
)
def test_three_alerts(earlier, last, expected):
    x = np.full((11, 5), 20000.0)
    x[4] = earlier
    x[9] = last
    assert divergence(x).loc[10, ["divided", "widening", "early"]].tolist() == expected


def test_pilot_shape():
    for x in [np.ones((10, 4)), np.zeros((10, 5)), np.full((10, 5), np.nan)]:
        with pytest.raises(ValueError):
            divergence(x)


def panel():
    dates = pd.bdate_range("2026-02-02", periods=22).strftime("%Y-%m-%d")
    x = pd.DataFrame(
        dict(signal=dates[:-1], entry=dates[1:], bp=8, offset=20, **{f"R{i}": 20000.0 for i in range(81, 86)})
    )
    y = x.assign(bp=18)
    x.loc[9, ["R81", "R82"]] = [21000, 19000]
    return pd.concat([x, y], ignore_index=True)


def test_separate_costs_and_preserve_rank():
    pilots = panel()
    s = signals_for(pilots)
    assert s.query("bp==8").divided.iat[10] and not s.query("bp==18").divided.any()
    frozen = pilots.assign(symbol="K", rank=1, A=0.16, base=0.15)
    r = proposals(frozen, s)
    np.testing.assert_allclose(r.loc[10, list("ABCDUR")].astype(float), [0.16, 0.12, 0.12, 0.12, 0.152, 0.15])
    assert (r.loc[:9, "U"] == 0.16).all()
    assert r.symbol.tolist() == frozen.symbol.tolist()
    with pytest.raises(ValueError):
        signals_for(pilots.drop(index=5))
    with pytest.raises(ValueError):
        proposals(frozen, s.iloc[1:])


def test_future_only_with_full_horizon():
    s = signals_for(panel().query("bp==8"))
    d = s.rename(columns={"entry": "date"}).assign(arm="A", prior=100.0, nav=100.0)
    d.loc[10:14, "nav"] = [97.0, 99.0, 101.0, 100.0, 102.0]
    d.loc[11:15, "prior"] = [97.0, 99.0, 101.0, 100.0, 102.0]
    z = outcomes(s, d)
    f = z[z.horizon == 5]
    assert f.completed.tolist() == list(range(10, 17))
    assert f.dip.iloc[0] and not f.loss.iloc[0]
    assert f.change.iloc[0] == pytest.approx(0.02)
    assert spaced(f, 5).completed.tolist() == [10, 15]
    summary = summarize(z)
    # The temporary shock at mark 10 is also the denominator at mark 15.
    assert f.loc[f.divided, "completed"].tolist() == [10, 15]
    summary_row = summary.query("horizon==5 and arm=='B' and alert and sample=='main'")
    assert summary_row.n.item() == 2 and summary_row.dip.item() == 0.5
