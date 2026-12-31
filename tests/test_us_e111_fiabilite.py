"""Tests for causal alignment, overlapping slates and the production pilot audit."""

import unittest

import numpy as np
import pandas as pd

from scripts.research import us_e111_fiabilite as study


class TestE111(unittest.TestCase):
    def setUp(self):
        dates = pd.bdate_range("2023-08-01", "2024-06-30")
        self.series = pd.DataFrame(0.01, index=dates, columns=study.GROUPS)

    def test_only_matured_returns(self):
        d = self.series
        for w in study.WINDOWS:
            x = d.copy()
            x.iloc[90:] = 0.3
            a = study.history(d, w)
            b = study.history(x, w)
            pd.testing.assert_frame_equal(a.iloc[:101], b.iloc[:101])
            self.assertAlmostEqual(b.iloc[101].B5, 0.01 + 0.29 / w)

    def test_leader_does_not_use_next_period(self):
        d = self.series
        d.loc["2024-01-01":"2024-01-26", "B5"] = 1.0
        q = study.evaluate(d, 20)
        self.assertEqual(q.iloc[0].leader, "Top10")
        self.assertAlmostEqual(q.iloc[0].futur_B5, 1.0)
        self.assertAlmostEqual(q.iloc[0].gain, 0.0)
        self.assertTrue((q.fin.iloc[:-1].values < q.date.iloc[1:].values).all())
        self.assertTrue((q.dernier_signal_connu < q.date).all())

    def test_missing_sessions_are_not_zero_returns(self):
        d = self.series
        d.iloc[51:62] = np.nan
        self.assertTrue(study.history(d, 20).iloc[72].isna().all())
        self.assertAlmostEqual(study.history(d, 60).iloc[72].Top10, 0.01)

    def test_timing_of_actual_book(self):
        table = study.timing()
        self.assertEqual(table.libre_demain.tolist(), [False, True])
        self.assertTrue(table.prevision_B29.eq(table.libre_demain).all())
        # Snapshot of the audited behavior. If the convention changes, refresh the comparison.
        self.assertEqual(table.prevision_E74.tolist(), [True, False])


if __name__ == "__main__":
    unittest.main()
