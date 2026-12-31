"""E120. Extract isolated full-size and half-size outcomes on E116-A reduction dates."""

from pathlib import Path

import pandas as pd

from scripts.research import us_e119_attribution as prior
from scripts.research.us_e119_trajectoires import DOC as PREVIOUS
from scripts.research.us_e119_trajectoires import OUT as SOURCE
from scripts.research.us_e119_trajectoires import A, decisions, paired, sim

DOC = Path("doc/backtesting/us_e120_gagnants_20261231")
OUT = sim.OUT / "e120"
KEY = ["date", "symbol"]
EXAMPLES = pd.to_datetime(["2026-04-28", "2026-06-02", "2026-06-09"])


def lots(t, day):
    buys = t[t.reason.eq("OPEN") & t.day.eq(day)].set_index("symbol")
    sales = t[t.entry.eq(day) & t.pnl.notna()].set_index("symbol")
    assert buys.index.is_unique and sales.index.is_unique and set(buys.index) == set(sales.index)
    return pd.DataFrame(
        {"montant": buys.qty * buys.price, "net": sales.pnl, "sortie": sales.day, "motif": sales.reason}
    )


def combine(names, full, half, capital):
    assert set(full.index).union(half.index) <= set(names)
    frame = pd.DataFrame(index=pd.Index(names, name="symbol"))
    for label, lots_ in [("plein", full), ("demi", half)]:
        frame = frame.join(lots_.add_suffix("_" + label))
    frame["rendement"] = frame.net_plein / frame.montant_plein
    frame["ecart_net"] = frame.net_plein.fillna(0) - frame.net_demi.fillna(0)
    frame["apport"] = frame.ecart_net / capital
    return frame.reset_index()


def main():
    d = decisions()
    ref = pd.read_parquet(SOURCE / "comptes.parquet")
    subset = d[d.factor.eq(0.5)]
    effects = paired(ref, subset).effet
    # E119's helper also runs three diagnostics. Only its individually matched accounts are used.
    curves, trades = prior.orders(prior.scenarios(d, effects), ref)
    rows = []
    for entry, r in subset.iterrows():
        day = str(entry.date())
        capital = curves.at[r.date, A]
        full = lots(trades[day], day)
        half = lots(trades[A], day)
        x = combine(r.achats.split(","), full, half, capital)
        rows.append(x.assign(date=r.date, entry=entry, capital=capital))
    result = pd.concat(rows, ignore_index=True)
    assert len(result) == 602 and not result.duplicated(KEY).any()
    assert result.groupby("entry").size().eq(subset.propositions).all()
    original = pd.read_csv(PREVIOUS / "titres_2026.csv", sep=";", decimal=",", parse_dates=["entry"])
    check = result[result.entry.dt.year.eq(2026) & (result.net_plein.notna() | result.net_demi.notna())]
    keys = ["entry", "symbol"]
    cols = ["net_plein", "net_demi"]
    pd.testing.assert_frame_equal(
        check.set_index(keys)[cols].fillna(0).sort_index(),
        original.set_index(keys)[cols].sort_index(),
        rtol=0,
        atol=1e-7,
    )
    OUT.mkdir(exist_ok=True, parents=True)
    result.to_parquet(OUT / "positions.parquet", index=False)
    print("Proposals", len(result), "full", result.net_plein.count(), "half", result.net_demi.count())


if __name__ == "__main__":
    with sim.profile_scope("q051_b_witness_v1"):
        main()
