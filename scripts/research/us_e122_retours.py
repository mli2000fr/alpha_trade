"""E122. Expand Oracle re-entry diagnostics from isolated buys to all archived signal lists."""

from pathlib import Path

import numpy as np
import pandas as pd

from common.daily_bar_sources import select_daily_bars
from modelFactory.oracle.security_continuity import load_security_discontinuities
from modelFactory.oracle_path import directional
from scripts.research import us_e121_presence as prior
from scripts.research.us_e121_presence import CAL_END, CAL_START, KEY, SCORES, load_ranks, sim
from scripts.research.us_virtual30_train import ROOTS

DOC = Path("doc/backtesting/us_e122_retours_20261231")
OUT = sim.OUT / "e122"
LAST = pd.Timestamp("2026-10-01")
GROUPS = ("A", "B", "C", "B29", "B5")


def extension(scores, grid, sip=None):
    first = pd.Timestamp("2026-09-01")
    cal = grid[grid.get_loc(first) : grid.get_loc(CAL_END) + 12]
    subset = scores.loc[scores.date.ge(first), [*KEY, "net"]]
    names = set(subset.symbol)
    contract = directional.Settings(horizon_sessions=10, stop_loss_pct=0.05, fee_per_leg=0.0008)
    breaks = load_security_discontinuities()
    splits = pd.read_csv(sim.b.SPLITS, parse_dates=["event_ex_date"])
    assert splits.event_ex_date.max() < first
    records = []
    if sip is not None:
        for symbol, g in sip.groupby("symbol", observed=True):
            result = directional.labels(g, cal, contract, breaks.get(symbol, ()), include_net=True)
            records.append(result[["date", "available", "net"]].assign(symbol=symbol))
        return pd.concat(records, ignore_index=True).rename(columns={"net": "net_sip", "available": "fin_sip"})
    for path in sorted(ROOTS["f84316"].glob("chunks/*/bars.parquet")):
        x = pd.read_parquet(path, filters=[("date", ">=", first), ("date", "<=", cal[-1])])
        x = x[x.symbol.isin(names)]
        if x.empty:
            continue
        x = select_daily_bars(x)
        for symbol, g in x.groupby("symbol", observed=True):
            result = directional.labels(g, cal, contract, breaks.get(symbol, ()), include_net=True)
            records.append(result[["date", "available", "net"]].assign(symbol=symbol))
    labels = pd.concat(records, ignore_index=True).rename(columns={"net": "recalcule", "available": "echeance"})
    return subset.merge(labels, on=KEY, how="left", validate="1:1")


def returns_flag(scores, close):
    """Past membership is computed before filtering LONG models or future labels."""
    cal = close.index
    names = sorted(scores.symbol.unique())
    seen = scores.pivot(index="date", columns="symbol", values="oracle_rank").reindex(index=cal, columns=names).notna()
    fold = scores.groupby("date").fold_start.first().reindex(cal)
    assert fold.notna().all()
    changed = fold.ne(fold.shift()) | cal.year.to_series(index=cal).ne(cal.year.to_series(index=cal).shift())
    stable = changed.rolling(20).sum().eq(0)
    coverage = (close[names].gt(0) & np.isfinite(close[names])).rolling(21).sum().eq(21)
    n = seen.shift(1).rolling(20).sum()
    i = cal.get_indexer(scores.date)
    col = seen.columns.get_indexer(scores.symbol)
    assert (i >= 0).all() and (col >= 0).all()
    eligible = stable.to_numpy()[i] & coverage.to_numpy()[i, col]
    return np.where(eligible, n.to_numpy()[i, col] == 0, np.nan)


def full_scores(x, cal):
    tables = []
    for y in prior.VINTAGES:
        f = pd.read_parquet(prior.CACHE / f"{y}.parquet")
        tables.append(f[f.symbol.isin(x.symbol)])
    valid = (
        pd.concat(tables)
        .pivot(index="date", columns="symbol", values="p")
        .reindex(index=cal, columns=sorted(x.symbol.unique()))
        .notna()
    )
    cover = valid.rolling(21).sum().eq(21)
    return cover.to_numpy()[cal.get_indexer(x.date), cover.columns.get_indexer(x.symbol)]


def populations(x, lists):
    out = x.copy()
    out["A"] = True
    out["B"] = out.long_probability.gt(0.5) & out.long_auc.ge(0.5)
    assert out.loc[out.B, "long_auc_available_date"].lt(out.loc[out.B, "date"]).all()
    out["C"] = out.B & out.long_rank.le(20)
    keys = pd.MultiIndex.from_frame(out[KEY])
    for name, signal in [("B29", "base"), ("B5", "B5")]:
        match = pd.MultiIndex.from_frame(lists.loc[lists.signal.eq(signal), KEY])
        out[name] = keys.isin(match)
        assert out[name].sum() == len(match) and out.loc[out[name], "C"].all()
    assert out.B29.equals(out.C & out.long_rank.le(10))
    assert out.groupby("date")[["B29", "B5"]].sum().nunique(axis=1).eq(1).all()
    return out


def build():
    close = pd.read_parquet(sim.OUT / "close.parquet")
    cal = close.loc[CAL_START:CAL_END].index
    f = load_ranks(cal)
    f["retour"] = returns_flag(f, close.loc[cal])
    f["couvert_E112"] = full_scores(f, cal)
    cols = [*KEY, "long_auc", "long_auc_available_date", "net", "available"]
    f = f.merge(pd.read_parquet(SCORES, columns=cols), on=KEY, validate="1:1")
    f = populations(f, pd.read_parquet(sim.OUT / "slates.parquet", columns=[*KEY, "signal"]))
    loc = close.index.get_indexer(f.date)
    f["entry"] = close.index[loc + 1]
    f["fin"] = close.index[loc + 11]
    assert f.loc[f.net.notna(), "available"].eq(f.loc[f.net.notna(), "fin"]).all()
    assert f.loc[f.date.gt(LAST), "net"].isna().all()
    check = extension(f, close.index)
    mask = check.date.le(LAST) & check.net.notna()
    assert mask.sum() > 0
    np.testing.assert_allclose(check.loc[mask, "net"], check.loc[mask, "recalcule"], atol=1e-7, rtol=0)
    f = f.merge(check[[*KEY, "recalcule", "echeance"]], how="left", on=KEY, validate="1:1")
    late = f.date.gt(LAST)
    assert f.loc[late & f.recalcule.notna(), "echeance"].eq(f.loc[late & f.recalcule.notna(), "fin"]).all()
    assert check.loc[check.date.gt(LAST), "recalcule"].isna().all()
    sip = pd.read_parquet(OUT / "sip.parquet")
    assert sip.data_source.eq("alpaca_sip").all() and sip.data_adjustment.eq("split").all()
    f = f.merge(extension(f, close.index, sip), how="left", on=KEY, validate="1:1")
    assert f.loc[f.net_sip.notna(), "fin_sip"].eq(f.loc[f.net_sip.notna(), "fin"]).all()
    f["net"] = f.net.where(~late, f.net_sip)
    f["grand"] = f.net.ge(0.10).astype(float).where(f.net.notna())
    old = pd.read_csv(prior.DOC / "observations.csv", sep=";", decimal=",", parse_dates=["date"])
    audit = old[old.grand.notna()][[*KEY, "A"]].rename(columns={"A": "ancien"})
    f = f.merge(audit.assign(deja=True), how="left", on=KEY, validate="1:1")
    f["deja"] = f.deja.eq(True)
    assert f.deja.sum() == len(audit)
    np.testing.assert_allclose(f.loc[f.deja, "ancien"], f.loc[f.deja, "retour"], equal_nan=True)
    OUT.mkdir(exist_ok=True, parents=True)
    check.to_parquet(OUT / "controle.parquet", index=False)
    f.drop(
        columns=["ancien", "recalcule", "echeance", "available", "long_model_sha256", "net_sip", "fin_sip"]
    ).to_parquet(OUT / "observations.parquet", index=False)
    print("verified", mask.sum(), "late", f.loc[late, "net"].count(), "of", late.sum(), "matched E121", len(audit))


if __name__ == "__main__":
    build()
