"""Information available before each trading open."""

import numpy as np
import pandas as pd

from scripts.research.us_p4_signal_decay_20261214 import alarms


def panel():
    f = pd.DataFrame(
        {
            "session": np.arange(180).repeat(2),
            "symbol": ["a", "b"] * 180,
            "B": [0.7, 0.6] * 180,
            "score": [1.0, -1.0] * 180,
            "oracle_rank": [1, 2] * 180,
            "ret": [-0.03, 0.01] * 180,
            "stop2": 0.0,
        }
    )
    return f


def test_delay_by_actual_session_and_full_window():
    f = panel()
    f.loc[f.session >= 126, "stop2"] = 1.0
    w, _ = alarms(f, 180)
    assert w.index[w.loss].min() == 30
    assert w.index[w.joint].min() == 147
    assert w.index[w.P2_rank].min() == 70
    # Missing candidate days cannot move maturity forward.
    w, _ = alarms(f[f.session.ne(5)], 180)
    assert w.index[w.loss].min() == 30


def test_unresolved_positions_cannot_affect_decisions():
    f = panel()
    t = 160
    w, fade = alarms(f, 180)
    f.loc[f.session >= t - 1, "stop2"] = 1.0
    f.loc[f.session >= t - 10, "ret"] = 0.9
    f.loc[f.session > t, ["B", "score", "oracle_rank"]] = 0
    check, after = alarms(f, 180)
    pd.testing.assert_frame_equal(w.loc[:t], check.loc[:t])
    pd.testing.assert_series_equal(fade[f.session <= t], after[f.session <= t])
    assert w.loc[t + 1, "fast"] != check.loc[t + 1, "fast"]
    assert w.loc[t + 1, "mature"] != check.loc[t + 1, "mature"]


def test_name_requires_both_scores_to_deteriorate_and_five_session_limit():
    f = panel()
    f = f.loc[~f.session.between(1, 4) & ~f.session.between(6, 10)].copy()
    f.loc[f.session.eq(5), "B"] = 0.52
    f.loc[f.session.eq(5) & f.symbol.eq("a"), "oracle_rank"] = 8
    f.loc[f.session.eq(11), ["B", "oracle_rank"]] = [0.51, 13]
    _, mask = alarms(f, 180)
    assert f.loc[mask, ["session", "symbol"]].values.tolist() == [[5, "a"]]
