"""Invariant tests for E111-B. No market data or external services required."""

import unittest
from types import SimpleNamespace

import pandas as pd

from scripts.research.us_e111b_adaptatif import FIXED, allocate, decisions, mixture


class E111B(unittest.TestCase):
    def setUp(self):
        self.days = pd.bdate_range("2023-10-02", "2024-06-03")
        self.d = pd.DataFrame(0.01, columns=list(FIXED), index=self.days)

    def test_information_delay_and_ties(self):
        original = decisions(self.d)
        self.assertTrue(original.B1.eq("Top10").all())
        self.assertTrue(original.poids_B5.eq(0.5).all())
        self.d.iloc[60:, 2] = 0.04
        changed = decisions(self.d)
        pd.testing.assert_frame_equal(original.iloc[:71], changed.iloc[:71])
        self.assertAlmostEqual(changed.iloc[71].poids_B5, 0.525)
        self.assertEqual(changed.iloc[71].dernier_signal_possible, self.days[60])

    def test_schedule_and_missing_history(self):
        self.d.B5 = 0.02
        self.d.loc["2024-01-02":, "Rangs"] = 0.09
        choices = decisions(self.d)
        anchor = self.days.get_loc("2024-01-02")
        self.assertTrue(choices.iloc[anchor : anchor + 20].B1.eq("B5").all())
        self.assertEqual(choices.iloc[anchor + 20].B1, "Rangs")
        self.d.iloc[:] = -0.02
        choices = decisions(self.d)
        self.assertFalse(choices.alerte.iloc[19])
        self.assertTrue(choices.alerte.iloc[20])
        self.d.iloc[:, 0] = 0
        self.assertFalse(decisions(self.d).alerte.any())

    def test_common_ticker_and_unspent_budget(self):
        a, b = {"A": 0.18, "B": 0.1}, {"A": 0.14, "C": 0.16}
        c = mixture(a, b, 0.75)
        self.assertEqual(list(c), ["A", "C", "B"])
        self.assertAlmostEqual(c["A"], 0.15)
        self.assertAlmostEqual(sum(c.values()), 0.25 * sum(a.values()) + 0.75 * sum(b.values()))
        self.assertEqual(mixture(a, {}, 0.5), {"A": 0.09, "B": 0.05})
        self.assertEqual(list(mixture(b, b, 0.4)), list(b))

    def test_reduction_only_on_new_targets(self):
        fixed = {"Top10": {"A": 0.18}, "B5": {"B": 0.2}, "Rangs": {"C": 0.2}}
        choice = SimpleNamespace(B1="Rangs", poids_B5=0.75, alerte=True)
        a = allocate(fixed, choice, [])
        self.assertEqual(a["B1"], fixed["Rangs"])
        self.assertEqual(a["B3"], {"A": 0.09})
        for s, w in a["B2"].items():
            self.assertAlmostEqual(a["B4"][s], w / 2)
        self.assertEqual(fixed["Top10"]["A"], 0.18)


if __name__ == "__main__":
    unittest.main()
