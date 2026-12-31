import unittest
from types import SimpleNamespace

import numpy as np
import pandas as pd

from scripts.research import us_e112_signaux as study


class TestEarly(unittest.TestCase):
    def setUp(self):
        self.days = pd.bdate_range("2025-01-02", periods=9).delete(2)
        self.top = pd.DataFrame({"date": self.days, "symbol": "T"})
        self.p = SimpleNamespace(
            dates=self.days,
            cols={"T": 0},
            split=np.ones((8, 1)),
            **{s: np.full((8, 1), 100.0) for s in ("open", "low", "close")},
        )

    def test_calendar_and_prefix(self):
        self.p.close[3] = 112.0
        result = study.early(self.top, self.days, self.p)
        self.assertTrue(result.E3.iloc[:3].isna().all())
        self.assertAlmostEqual(result.E3.iloc[3], 1.12 * 0.9992 / 1.0008 - 1)
        self.p.open[4:] = 40.0
        self.p.low[4:] = 30.0
        pd.testing.assert_frame_equal(result.iloc[:4], study.early(self.top.iloc[:4], self.days[:4], self.p))

    def test_gap_freezes_and_entry_day_split_does_not_count_twice(self):
        self.p.split[1] = 5.0
        self.p.split[2] = 2.0
        self.p.open[2] = 45.0
        self.p.low[2] = 44.0
        self.p.close[2] = 48.0
        self.p.close[3] = np.nan
        r = study.early(self.top, self.days, self.p)
        self.assertAlmostEqual(r.E1.iloc[1], 0.9992 / 1.0008 - 1)
        for h in (3, 5):
            self.assertAlmostEqual(r[f"E{h}"].iloc[h], 0.90 * 0.9992 / 1.0008 - 1)

    def test_intraday_stop(self):
        self.p.low[1] = 93.0
        r = study.early(self.top, self.days, self.p)
        self.assertAlmostEqual(r.E5.iloc[5], 0.95 * 0.9992 / 1.0008 - 1)

    def test_missing_quote_only_after_observation(self):
        self.p.low[2] = np.nan
        r = study.early(self.top, self.days, self.p)
        self.assertTrue(np.isfinite(r.E1.iloc[1]))
        self.assertTrue(np.isnan(r.E3.iloc[3]))


class TestSignal(unittest.TestCase):
    def test_no_overlap_or_future(self):
        x = pd.Series([1.0] * 20 + [0.5] * 5 + [100.0] * 20, index=pd.bdate_range("2025-01-02", periods=45))
        delta = study.trajectory(x)
        self.assertTrue(delta.iloc[:24].isna().all())
        self.assertEqual(delta.iloc[24], -0.5)
        self.assertEqual(study.alert(delta, "A").iloc[24], 1)
        self.assertEqual(study.alert(delta, "D_corr").iloc[24], 0)
        self.assertTrue(np.isnan(study.alert(delta, "B").iloc[0]))
        x.index = pd.bdate_range("2025-12-10", periods=45)
        self.assertTrue(np.isnan(study.trajectory(x, True).iloc[24]))

    def test_forecast_does_not_learn_unmatured_returns(self):
        cal = pd.bdate_range("2021-01-01", "2026-03-31")
        rng = np.random.default_rng(42)
        a = pd.DataFrame(rng.normal(size=(len(cal), 4)), columns=["net", "flag_A", "spy5", "mature20"], index=cal)
        a["maturity"] = cal + pd.offsets.BDay(11)
        first = study.forecast(a, "A").iloc[0]
        self.assertLess(first.dernier_resultat, pd.Timestamp("2022-01-01"))
        a.loc[(cal.year == 2021) & (a.maturity.dt.year == 2022), "net"] = 1e4
        pd.testing.assert_series_equal(first, study.forecast(a, "A").iloc[0])

    def test_unknown_alerts_and_missing_targets_excluded(self):
        s = study.summary(pd.Series([0.02, -0.01, 0.5, np.nan]), pd.Series([1, 0, np.nan, 1]))
        self.assertEqual(s["n_alerte"], 1)
        self.assertEqual(s["n_autres"], 1)
        self.assertAlmostEqual(s["ecart"], 0.03)
