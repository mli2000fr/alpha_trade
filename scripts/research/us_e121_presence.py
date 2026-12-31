"""E121. Oracle list history at the close, independently of LONG score availability."""

from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.us_e1_inputs import VARIANTS
from scripts.research.us_e112_univers import CACHE, VINTAGES
from scripts.research.us_e119_trajectoires import SRC, A, decisions, sim
from scripts.research.us_e120_gagnants import KEY
from scripts.research.us_e120_gagnants import OUT as PRIOR
from scripts.research.us_e120_rapport import prepare
from scripts.research.us_e120_signaux import score_history

DOC = Path("doc/backtesting/us_e121_presence_oracle_20261231")
FLAGS = ["A", "B", "C", "D", "E"]
SCORES = sim.OUT / "enhanced.parquet"
CONTROL = VARIANTS / "CONTROL/pool.parquet"
RANKS = next(sim.b.RESEARCH.glob("us_e52_hybride/*/ranks.parquet"))
CAL_START = "2021-01-04"
CAL_END = "2026-10-16"


def load_ranks(cal):
    cols = [*KEY, "oracle_rank", "fold_start"]
    p = pd.read_parquet(CONTROL, columns=cols)
    q = pd.read_parquet(RANKS, columns=cols)
    original = pd.concat([p[p.date.dt.year.between(2021, 2025)], q[q.oracle_rank.le(179)]], ignore_index=True)
    original = original.sort_values(["date", "oracle_rank"])
    assert not original.duplicated(KEY).any() and not original[cols].isna().any().any()
    assert pd.DatetimeIndex(original.date.unique()).equals(cal)
    np.testing.assert_array_equal(original.oracle_rank.to_numpy(), np.tile(np.arange(1, 180), len(cal)))
    source = original[~original.symbol.isin(["SATS", "EXPI"])].copy()
    source["oracle_rank"] = source.groupby("date").cumcount() + 1
    scores = pd.read_parquet(SCORES, columns=[*cols, "long_rank", "long_probability", "long_model_sha256"])
    scores = scores.sort_values(["date", "oracle_rank"]).reset_index(drop=True)
    pd.testing.assert_frame_equal(source[cols].reset_index(drop=True), scores[cols], check_dtype=False)
    assert scores.groupby("date").fold_start.nunique().eq(1).all()
    assert scores.groupby(["symbol", scores.date.dt.year]).long_model_sha256.nunique().le(1).all()
    return scores


def population():
    base = pd.read_parquet(PRIOR / "diagnostic.parquet")
    base = base[
        [*KEY, "entry", "montant_plein", "net_plein", "montant_demi", "net_demi", "rendement", "C", "apport"]
    ].rename(columns={"C": "C_E120"})
    d = decisions()
    t = pd.read_parquet(SRC / "ordres.parquet")
    t = t[t["mode"].eq(A)]
    buys = t[t.reason.eq("OPEN")][["day", "symbol", "qty", "price"]].rename(columns={"day": "entry"})
    closed = t.loc[t.pnl.notna(), ["entry", "symbol", "pnl"]]
    trades = buys.merge(closed, on=["entry", "symbol"], how="outer", validate="1:1")
    assert trades.notna().all().all()
    trades.entry = pd.to_datetime(trades.entry)
    trades = trades.join(d[["date", "factor", "delta"]], on="entry", validate="m:1")
    assert trades.date.notna().all()
    other = trades[trades.factor.eq(1)].copy()
    other["montant_plein"] = other.qty * other.price
    other["net_plein"] = other.pnl
    other["rendement"] = other.pnl / other.montant_plein
    other["groupe"] = np.where(other.delta.isna(), "sans_signal", "normal")
    z = pd.concat(
        [base.assign(groupe="reduit"), other[[*KEY, "entry", "montant_plein", "net_plein", "rendement", "groupe"]]],
        ignore_index=True,
    )
    assert not z.duplicated(KEY).any() and set(base.entry) == set(d.index[d.factor.eq(0.5)])
    z["annee"] = z.entry.dt.year
    return prepare(z)


def profile(seen, valid, independent, rank):
    """Arrays contain the available past through J. Use distinct lookbacks for each flag."""
    assert seen[-1] and 1 <= rank <= 20
    out = {}
    for n in (5, 6, 21, 25):
        out[f"ok{n}"] = len(seen) >= n and bool(valid[-n:].all())
        out[f"controle{n}"] = out[f"ok{n}"] and bool(independent[-n:].all())
    recent = seen[-5:].sum() if out["ok5"] else np.nan
    earlier = seen[-25:-5].sum() if out["ok25"] else np.nan
    absent5 = not seen[-6:-1].any() if out["ok6"] else None
    prior = seen[-21:-1].sum() if out["ok21"] else np.nan
    out.update(
        {
            "presences_5": recent,
            "presences_20_avant": earlier,
            "presences_20_hier": prior,
            "A": float(prior == 0) if out["ok21"] else np.nan,
            "B": float(absent5 and prior > 0) if out["ok21"] else np.nan,
            "C": float(recent == 5) if out["ok5"] else np.nan,
            "D": float(recent * 4 > earlier) if out["ok25"] else np.nan,
            "E": float(absent5 and rank <= 10) if out["ok6"] else np.nan,
            "retour": float(absent5) if out["ok6"] else np.nan,
        }
    )
    return out


def histories(z, scores, close, check):
    cal = close.index
    names = sorted(z.symbol.unique())
    seen = (
        scores[scores.symbol.isin(names)]
        .pivot(index="date", columns="symbol", values="oracle_rank")
        .reindex(index=cal, columns=names)
        .notna()
    )
    scored = (
        scores[scores.symbol.isin(names)]
        .pivot(index="date", columns="symbol", values="long_probability")
        .reindex(index=cal, columns=names)
        .notna()
    )
    folds = scores.groupby("date").fold_start.first().reindex(cal)
    assert folds.notna().all()
    independent = check.reindex(index=cal, columns=names, fill_value=False).fillna(False)
    valid_px = close[names].gt(0) & np.isfinite(close[names])
    history = score_history(scores.drop(columns="long_rank"), cal)
    current = scores[[*KEY, "long_rank", "oracle_rank", "long_probability"]]
    data = z.merge(current, on=KEY, how="left", validate="1:1").merge(
        history[[*KEY, "oracle_rank_avant"]], on=KEY, how="left", validate="1:1"
    )
    assert data.long_probability.gt(0.5).all() and data.long_rank.between(1, 20).all()
    missing = data.oracle_rank_avant.isna()
    main = data.groupe.eq("reduit")
    assert missing[main].equals(data.loc[main, "C_E120"].isna())
    rows = []
    for r in data.itertuples():
        i = cal.get_loc(r.date)
        sl = slice(max(0, i - 24), i + 1)
        same = (cal[sl].year == r.date.year) & (folds.iloc[sl].to_numpy() == folds.iat[i])
        px = valid_px[r.symbol].iloc[sl].to_numpy()
        observed = seen[r.symbol].iloc[sl].to_numpy()
        info = profile(observed, same & px, independent[r.symbol].iloc[sl].to_numpy(), r.long_rank)
        info["presences_brutes_5_avant"] = observed[-6:-1].sum() if i >= 5 else np.nan
        info["scores_bruts_5_avant"] = scored[r.symbol].iloc[i - 5 : i].sum() if i >= 5 else np.nan
        if pd.notna(r.oracle_rank_avant):
            reason = "comparable"
        elif i < 5:
            reason = "debut_archive"
        elif not same[-6:].all():
            reason = (
                "changement_et_score_absent"
                if info["presences_brutes_5_avant"] and not info["scores_bruts_5_avant"]
                else "changement_modele"
            )
        elif not px[-6:].all():
            reason = "cours_incomplet"
        elif info["retour"] == 1:
            reason = "absent_liste"
        else:
            reason = "score_manquant"
        rows.append({**info, "raison": reason})
    return data.join(pd.DataFrame(rows)).drop(columns="oracle_rank_avant")


def build():
    close = pd.read_parquet(sim.OUT / "close.parquet")
    cal = close.loc[CAL_START:CAL_END].index
    scores = load_ranks(cal)
    z = population()
    assert z.date.isin(cal).all()
    assert (close.index[cal.get_indexer(z.date) + close.index.get_loc(cal[0]) + 1] == z.entry).all()
    years = []
    for year in VINTAGES:
        frame = pd.read_parquet(CACHE / f"{year}.parquet")
        years.append(frame[frame.symbol.isin(z.symbol)])
    check = pd.concat(years).pivot(index="date", columns="symbol", values="p").notna()
    x = histories(z, scores, close.loc[cal], check)
    assert x.loc[x.groupe.eq("reduit") & x.grand.notna() & x.C_E120.isna(), "grand"].agg(["size", "sum"]).tolist() == [
        51,
        10,
    ]
    return x, cal
