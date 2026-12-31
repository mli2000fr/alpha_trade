import unittest

import numpy as np
import pandas as pd

from scripts.research.us_e113_correlation import nearest, rule
from scripts.research.us_e113_rapport import trades


class TestE113(unittest.TestCase):
    def test_degradation_and_equality(self):
        for recent in [-0.5, 0, 0.5]:
            x = pd.Series([0.0] * 20 + [recent] * 5)
            y = rule(x)
            self.assertTrue(y.factor.iloc[:24].eq(1).all())
            self.assertEqual(y.factor.iloc[-1], 1 if recent > 0 else 0.5)

    def test_missing_and_no_lookahead(self):
        x = pd.Series([0.5] * 20 + [0.0] * 5 + [np.nan] * 5)
        y = rule(x)
        self.assertEqual(y.factor.iloc[-1], 1.0)
        self.assertEqual(y.factor.iloc[24], 0.5)
        pd.testing.assert_frame_equal(y.iloc[:25], rule(x.iloc[:25]))

    def test_match_uses_only_exposure(self):
        self.assertEqual(nearest({75: 0.40, 80: 0.50, 90: 0.61}, 0.48), 80)
        self.assertEqual(nearest({80: 0.5, 70: 0.25}, 0.375), 70)

    def test_trade_comparison_matches_date_and_ticker(self):
        closed = pd.DataFrame(
            [["B29", "a", "X", 10], ["B29", "a", "Y", 20], ["E113", "a", "X", 5], ["E113", "b", "Y", 3]],
            columns=["mode", "entry", "symbol", "pnl"],
        )
        out = trades(closed, "B29")
        self.assertEqual(len(out), 3)
        self.assertEqual(out.ecart.sum(), -22)
        self.assertEqual(out.E113.isna().sum(), 1)
