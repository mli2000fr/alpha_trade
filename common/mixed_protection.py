"""Shared close-only signal for P2-P4 accounts."""
from math import isclose, isfinite


def mixed_active(nav0, nav, spy0, spy, stops):
    if not all(isfinite(v) and v > 0 for v in (nav0, nav, spy0, spy)):
        raise ValueError('Protection mixte : capital ou SPY invalide')
    gap = spy / spy0 - nav / nav0
    behind = gap >= .05 or isclose(gap, .05, abs_tol=1e-12, rel_tol=0)
    return bool(nav < nav0 and behind and len(stops) >= 10 and sum(stops[-10:]) >= 6)
