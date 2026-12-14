"""Intraday qualification for offline pilot replays only (never broker execution)."""
from typing import NamedTuple

import numpy as np
import pandas as pd


# Fixed before simulation. A scale match is not proof of a corporate action.
_RATIOS = (1.5, 2., 3., 4., 5., 6., 7., 8., 10., 12., 15., 20., 25., 30., 40., 50., 100.)
_SCALES = (*_RATIOS, *(1/r for r in _RATIOS))
MAX_HOLE = 3  # 15 minutes
MIN_COVERAGE = .90


class SessionTape(NamedTuple):
    incomplete: bool
    prices: np.ndarray
    method: str
    observed: int
    scale: float = 1.


def qualify(frame, times, daily):
    """Use split-basis daily prices. Never use a later print to fill an earlier slot.

    Daily high/low/close only qualify the historical series and reconcile it
    at the end of the session. They are never a signal or a sizing input.
    """
    op, lo, hi, cl = daily
    n = len(times)
    if not n or not (np.isfinite(daily).all() and 0 < lo <= min(op,cl) <= max(op,cl) <= hi):
        raise ValueError('Séance ou cours journaliers invalides')

    def fallback(reason):
        path = np.full((n, 3), op, dtype=float)
        path[-1, 1:] = lo, cl
        return SessionTape(True, path, 'DAILY_' + reason, 0 if frame is None else len(frame))

    if frame is None or frame.empty:
        return fallback('ABSENT')
    stamps = pd.DatetimeIndex(pd.to_datetime(frame.timestamp, utc=True, errors='coerce'))
    slots = times.get_indexer(stamps)
    if stamps.has_duplicates or (slots < 0).any():
        return fallback('INVALID_TIME')
    x = frame[['open','low','high','close','volume']].to_numpy(dtype=float)
    if not stamps.is_monotonic_increasing:
        order = np.argsort(slots)
        x, slots = x[order], slots[order]
    o, l, h, c, _ = x.T
    if (not np.isfinite(x).all() or (x <= 0).any() or (l > np.minimum(o,c)).any()
            or (h < np.maximum(o,c)).any()):
        return fallback('INVALID_BAR')
    count = len(x)
    if count/n < MIN_COVERAGE or np.diff(np.r_[-1, slots, n]).max()-1 > MAX_HOLE:
        return fallback('SPARSE')

    scale = 1.
    if slots[0] == 0 and abs(op/o[0]-1) > .01+1e-12:
        # Never fit an arbitrary daily multiplier. Require independent confirmation
        # on all four price fields, including actual opening and closing bars.
        scale = min(_SCALES, key=lambda f: abs(op/(o[0]*f)-1))
        observed = np.array([o[0], min(l), max(h), c[-1]]) * scale
        if slots[-1] != n-1 or not np.allclose(observed, daily, rtol=.003, atol=.01):
            return fallback('BASIS')
    if count == n and scale == 1:
        return SessionTape(False, x[:, [0,1,3]], 'FULL', n)
    if (min(l)*scale < lo*.99-.01 or max(h)*scale > hi*1.01+.01
            or (slots[-1] == n-1 and abs(c[-1]*scale/cl-1) > .01+1e-12)
            or (slots[0] and abs(o[0]/op-1) > .01+1e-12)):
        return fallback('BASIS')

    path = np.empty((n, 3), dtype=float)
    path[slots] = x[:, [0,1,3]] * scale
    # Preserve the canonical daily auction used before repair. Absent intervals
    # carry the last mark only. A gap through the stop fills at the next real open.
    missing = np.ones(n, dtype=bool)
    missing[slots] = False
    for i in np.flatnonzero(missing):
        path[i] = path[i-1,2] if i else op
    path[0,0] = op
    path[0,1] = min(op, path[0,1])
    # Daily evidence of a lower low must not suppress a possible stop. The
    # closing slot is an upper time bound, not a reconstruction of its time.
    path[-1,1] = min(path[-1,1], lo)
    path[-1,2] = cl
    method = 'SCALED' if scale != 1 else 'PARTIAL'
    if count < n and scale != 1:
        method = 'PARTIAL_SCALED'
    return SessionTape(count < n, path, method, count, scale)

