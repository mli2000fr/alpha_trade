import numpy as np
import pandas as pd
import pytest

from scripts.research.us_e117_hasard import CONTROL, GROUPS, C, schedules
from scripts.research.us_e117_rapport import omit, tail, trades


def sample():
    index = pd.DatetimeIndex([f"{y}-01-{k:02d}" for y in [2024, 2025] for k in range(2, 10)], name="entry")
    return pd.DataFrame(
        {"propositions": ([1] * 4 + [2] * 4) * 2, "delta": [0, 0.1, np.nan, -0.2] * 4, "factor": [0.5, 1, 1, 0.5] * 4},
        index=index,
    )


def test_preserve_calendar_and_proposals():
    d = sample()
    masks = schedules(d, 30)
    pd.testing.assert_frame_equal(masks, schedules(d, 30))
    assert not masks[CONTROL].any()
    assert masks[C].equals(d.factor.eq(0.5))
    assert not masks.loc["2024", "neutralise_2024"].any()
    assert masks.loc["2025", "neutralise_2024"].equals(masks.loc["2025", C])
    for group in GROUPS:
        x = masks.filter(regex=f"^{group}_")
        assert x.shape == (16, 30)
        assert (x.groupby([d.index.year, d.propositions]).sum() == 2).all().all()
        assert bool(x.loc[d.delta.isna()].any().any()) == (group == "toutes")
        assert (d.propositions @ x == 12).all()


def test_rotation_preserves_order_on_eligible_dates():
    d = sample()
    d["propositions"] = 1
    masks = schedules(d, 40)
    for year in [2024, 2025]:
        block = masks.loc[(d.index.year == year) & d.delta.notna()]
        rotations = {tuple(np.roll(block[C], i)) for i in range(len(block))}
        assert all(tuple(x) in rotations for x in block.filter(regex="^rotation_").to_numpy().T)


def test_attribute_by_entry_including_missing_and_zero():
    d = sample().iloc[:3].assign(achats="X", date=lambda x: x.index - pd.Timedelta(days=1))
    orders = []
    for i, entry in enumerate(d.index.strftime("%Y-%m-%d")):
        orders.append({"day": entry, "reason": "OPEN", "qty": 2, "price": 50})
        orders.append({"day": "2024-01-11", "reason": "STOP", "entry": entry, "pnl": i - 1})
    t = pd.DataFrame(orders).assign(mode=C, symbol="X")
    result = trades(t, d)
    assert result.groupe.tolist() == ["reduit", "normal", "absent"]
    assert result.montant.sum() == 300 and result.gain.sum() == 1
    with pytest.raises(AssertionError):
        trades(t.iloc[:-1], d)


def test_omission_compounds_remaining_returns_and_counts_ties():
    x = pd.DataFrame(
        {
            C: [5500, 6600],
            CONTROL: [5000, 6000],
            "neutralise_2024": [5000, 5900],
            "neutralise_2025": [5500, 6100],
            **{g + "_000": [5500, 6600] for g in GROUPS},
        },
        index=pd.to_datetime(["2024-12-31", "2025-12-31"]),
    )
    result = omit(x)
    np.testing.assert_allclose(result.C, [6000, 5500])
    np.testing.assert_allclose(result.ecart, [0, 500])
    np.testing.assert_allclose(result.apport, [700, 500])
    assert tail([10, 11, 12], 11) == 0.75
    assert result.queue_mesurables.eq(1).all()
