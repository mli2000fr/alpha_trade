import numpy as np
import pandas as pd

from scripts.research.us_e124_recalibrage import METHODS, baskets, episodes, replay, update_alert


def example():
    cal = pd.bdate_range("2023-01-02", periods=142)
    x = pd.DataFrame(
        {
            "date": cal.repeat(2),
            "symbol": ["A", "B"] * len(cal),
            "p": [0.55, 0.65] * len(cal),
            "net": np.where(np.arange(2 * len(cal)) % 3, -0.01, 0.03),
            "delta": np.nan,
            "delta_recalcul": np.nan,
        }
    )
    return x, cal


def test_future_results_cannot_change_predictions_or_alerts():
    x, cal = example()
    a, d = replay(x, cal)
    assert d.date.iloc[0] == cal[136] and d.dernier_signal_admis.iloc[0] == cal[125]
    x.loc[x.date.gt(cal[125]), "net"] = 1.0
    b, e = replay(x, cal)
    pd.testing.assert_frame_equal(a[METHODS].head(2), b[METHODS].head(2))
    pd.testing.assert_frame_equal(d.head(1), e.head(1))
    assert d.court20.iloc[1] != e.court20.iloc[1]
    np.testing.assert_allclose(a.calibre, a.traj, atol=1e-7)


def test_missing_session_and_unresolved_signals():
    x, cal = example()
    x.loc[x.date.eq(cal[125]), "net"] = np.nan
    a, d = replay(x[x.date.ne(cal[115])], cal)
    assert d.n20.iloc[0] == 36 and d.n106.iloc[0] == 212
    assert a.date.min() == cal[136]


def test_alert_hysteresis_and_evidence():
    assert update_alert(False, 0.30, 0.40, 30, 70)
    assert update_alert(True, 0.33, 0.40, 30, 70)
    assert not update_alert(False, 0.33, 0.40, 30, 70)
    assert not update_alert(True, 0.35, 0.40, 30, 70)
    assert update_alert(True, 0.60, 0.40, 29, 100)
    assert update_alert(None, 0.1, 0.4, 70, 69) is None


def test_picks_before_outcomes_and_equal_cash():
    x = pd.DataFrame(
        {
            "date": pd.to_datetime(["2025-01-02"] * 3),
            "symbol": ["A", "B", "C"],
            "oracle_rank": [1, 2, 3],
            "p": [0.7, 0.7, 0.6],
            "calibre": [0.3, 0.4, 0.5],
            "traj": [0.2, 0.8, 0.3],
            "net": [0.1, 0.2, np.nan],
            "alerte": True,
        }
    )
    r = baskets(x, k=1).iloc[0]
    assert (r.liste_p, r.liste_calibre, r.liste_traj) == ("A", "C", "B")
    assert not r.complet and np.isnan(r.net_p)
    x.loc[2, "net"] = -0.01
    r = baskets(x, k=1).iloc[0]
    assert r.complet and r.net_demi == 0.05 and r.net_traj == 0.2


def test_alert_episodes_include_open_interval():
    d = pd.DataFrame({"date": pd.bdate_range("2025-01-02", periods=5), "alerte": [True, True, False, False, True]})
    r = episodes(d, d.assign(net_p=0.02, net_demi=0.01))
    assert list(r.seances) == [2, 1] and r.retour.iloc[0] == d.date.iloc[2] and pd.isna(r.retour.iloc[1])
