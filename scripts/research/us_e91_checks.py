"""Audit E91 clocks and size decisions independently from the signal generator."""

from unittest.mock import patch

import numpy as np
import pandas as pd

from scripts.research import us_e88_review as baseline
from scripts.research.us_e91_replay import ARMS, DAY, DOC, e, prior, read


def audit_signals(pilots, s):
    nav = pilots[list(e.SOLO)].sum(axis=1).shift(1, fill_value=100000.0)
    ret = nav.pct_change(fill_method=None).fillna(0)
    np.testing.assert_array_equal(s.signal, pilots.signal)
    np.testing.assert_array_equal(s.entry, pilots.entry)
    np.testing.assert_array_equal(s.completed, np.arange(len(nav)))
    np.testing.assert_array_equal(s.prior, nav)
    np.testing.assert_array_equal(s.weak, (nav < nav.shift(5)) & (nav < nav.shift(10)))
    for observed, expected in [
        (s.ret1, ret),
        (s.previous, ret.shift(fill_value=0)),
        # E90 records both two-session blocks only once four sessions have settled.
        (s.recent2, nav.pct_change(2, fill_method=None).where(np.arange(len(nav)) >= 4, 0.0)),
    ]:
        np.testing.assert_allclose(observed, expected, rtol=0, atol=1e-14)


def audit_features(p, features):
    for row in features.itertuples():
        i = p.dates.get_loc(pd.Timestamp(row.signal))
        col = p.cols[row.symbol]
        if [row.first_close, row.middle_close, row.entry] != [str(p.dates[t].date()) for t in (i - 4, i - 2, i + 1)]:
            raise ValueError("Invalid close alignment")
        close = p.close[i - 4 : i + 1, col]
        splits = p.split[i - 3 : i + 1, col]
        if not np.isfinite(close).all() or not np.isfinite(splits).all() or min(close) <= 0 or min(splits) <= 0:
            raise ValueError("Incomplete price blocks")
        gross = close[1:] / close[:-1] * splits
        np.testing.assert_allclose([row.earlier, row.recent], gross.reshape(2, 2).prod(axis=1) - 1, rtol=0, atol=1e-12)


def audit(prices):
    with patch.multiple(baseline, ARMS=ARMS, DOC=DOC, audit_signals=audit_signals):
        daily, orders, signals, pilots = baseline.audit()
    if len(signals) != len(pilots):
        raise ValueError("Incomplete panel")
    features = read("features")
    audit_features(prices, features)
    r = read("requests")
    frozen = read("requests", prior.DOC).rename(columns={"N": "normal"})
    slate = DAY + ["rank", "symbol", "A", "normal"]
    expected = (
        frozen[slate]
        .merge(signals, on=DAY, validate="many_to_one")
        .merge(features, on=["signal", "entry", "symbol"], validate="many_to_one")
    )
    pd.testing.assert_frame_equal(r[expected.columns], expected, check_exact=True)
    if r.duplicated([*DAY, "symbol"]).any() or r.duplicated([*DAY, "rank"]).any():
        raise ValueError("Duplicated request")
    selected = r.weak & r.ret1.lt(0)
    easing = selected & r.previous.lt(r.ret1)
    strength = r.recent.gt(r[["recent2", "earlier"]].max(axis=1, skipna=False))
    for k, v in [("eligible", selected), ("ease", easing), ("confirm", strength)]:
        np.testing.assert_array_equal(r[k], v)
    for a, mask in zip(
        "BCDUN",
        [easing, easing & strength, selected & strength, easing & ~strength, selected & ~easing & strength],
        strict=True,
    ):
        expected = np.where(mask, 0.75 * r.A + 0.25 * r.normal, r.A)
        np.testing.assert_allclose(r[a], expected, rtol=0, atol=1e-14)
    return daily, orders, r


def check_b(frame):
    ref = read("phases", prior.DOC)
    key = ["bp", "offset", "sessions"]
    cols = ["start", "last", "end", "dd", "fees", "buys", "exposure", "max_positions"]
    x = frame[(frame.arm == "B") & (frame.sessions >= 40)].set_index(key)[cols].sort_index()
    y = ref[ref.arm == "C_early"].set_index(key)[cols].sort_index()
    pd.testing.assert_frame_equal(x, y, atol=1e-6, rtol=0)
    return len(x)
