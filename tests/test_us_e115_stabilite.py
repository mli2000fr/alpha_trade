import unittest

import numpy as np
import pandas as pd

from scripts.research import us_e115_stabilite as study


class TestE115(unittest.TestCase):
    def test_calendar_keeps_reductions_and_dates_together(self):
        values = np.array([0.04, -0.05, -0.03, 0.01])
        cut = np.array([0.0, 1.0, 1.0, 0.0])
        actual = study.circular(values, cut)
        self.assertAlmostEqual(actual[0], 0.04)
        self.assertAlmostEqual(actual.mean(), -0.5 * values.sum() * cut.mean())
        np.testing.assert_allclose(actual, [-0.5 * values @ np.roll(cut, i) for i in range(len(values))])

    def test_matching_entry_size_and_residual(self):
        d = pd.Timestamp("2025-03-03")
        days = pd.DataFrame({"entry": [d], "factor": [0.5], "etat": ["demi"]})
        trades = pd.DataFrame(
            [("base", "A", 10), ("base", "B", -8), ("var", "B", -5), ("var", "C", 4)], columns=["mode", "symbol", "pnl"]
        )
        trades = trades.assign(entry=d, net=trades.pnl / 100, montant=100)
        out = study.compare(trades, "base", "var", days)
        self.assertEqual(len(out), 3)
        self.assertEqual(out.direct.sum(), -1)
        self.assertEqual(out.ecart.sum(), -3)
        self.assertEqual(out.reste.sum(), -2)

    def test_fixed_composition_ignores_future_prices(self):
        x = np.random.default_rng(42).normal(size=(120, 3))
        valid = np.ones(25, dtype=bool)
        valid[10] = False
        value = study.same_names(x, 83, [0, 1, 2], valid)
        x[84:] = np.nan
        self.assertEqual(study.same_names(x, 83, [0, 1, 2], valid), value)
        vals = np.array([pd.DataFrame(x[i : i + 60]).corr().values[np.triu_indices(3, 1)].mean() for i in range(25)])
        vals[10] = np.nan
        self.assertAlmostEqual(value, vals[-5:].mean() - np.nanmean(vals[:20]))
        self.assertTrue(np.isnan(study.same_names(x, 83, [0], valid)))

    def test_equal_accounts_have_no_advantage(self):
        self.assertEqual(set(study.bounds(pd.Series(np.zeros(121))).values()), {0.0})
