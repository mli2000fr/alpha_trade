"""E131 · Comparaison sans lecture des portefeuilles opérationnels."""
from datetime import date

import numpy as np
import pandas as pd
import pytest

from scripts.research import us_e131_transfer as transfer
from scripts.research.us_e131_report import sensitivity
from scripts.research.us_e131_data import DATES


def test_paired_blocks_include_full_year():
    flat = pd.Series(5000., index=DATES)
    np.testing.assert_array_equal(sensitivity(flat, flat, 5000., repetitions=20), [0.] * 3)
    high = flat.copy()
    high.iloc[-1] += 500
    assert sensitivity(flat, high, 5000., block=len(flat), repetitions=30) == pytest.approx([10.] * 3)
    assert DATES[-12].date() == date(2026, 12, 15)


def test_portable_mysql_literals():
    for value in ["Données", "A'B", r"E:\projets", "C\nD"]:
        assert transfer.literal(value) == "CONVERT(X'" + value.encode().hex() + "' USING utf8mb4)"
    assert transfer.literal(None) == "NULL"
    assert transfer.literal(date(2026, 12, 31)) == "'2026-12-31'"
    assert transfer.literal(1626) == "1626"
    with pytest.raises(ValueError):
        transfer.literal(float("nan"))


def test_unfinished_lot_cannot_be_exported():
    class Pending:
        def execute(self, *args):
            return self

        def mappings(self):
            return self

        def one(self):
            return {"status": "running"}

    with pytest.raises(ValueError, match="incomplet"):
        transfer.sql(Pending())
