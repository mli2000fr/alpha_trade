"""Offline E1 study. Load the complete, verified opportunity set before running any book."""
from collections import Counter
from datetime import date
from types import SimpleNamespace
import hashlib
import json

import numpy as np
import pandas as pd

from backtesting import winner_pilot_data as data
from backtesting.winner_pilot import simulate
from backtesting.winner_pilot_book import ARCHIVE, PilotSettings

OUT = data.RESEARCH / "us_e1_b29/20261222-v1"
VARIANTS = data.RESEARCH / "us_b_overlap_training/20261215-v1/variants"
MODELS = ("CONTROL", "N10", "LEAF200", "ABSNET")
CFG = PilotSettings(sizing="P2-P4", mixed_protection=True)
ARGS = SimpleNamespace(oracle_batch_id=ARCHIVE, initial_equity=4000., cost_per_leg_bps=8.,
                       margin_interest_annual=.065, start_date=date(2021, 1, 1), end_date=date(2026, 10, 1))


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def prepare():
    output = OUT / "reference"
    output.mkdir(parents=True, exist_ok=True)
    prices, scores, sessions = data.archive(ARGS, CFG)
    index = pd.read_parquet(data.CACHE / "index.parquet")
    symbols = index.groupby("idx").symbol.agg(list)
    loaded, arrays, methods = [], [], []
    for j, (day, i, start, n, reader, div) in enumerate(sessions):
        names = symbols[j]
        rows = reader(names)
        for s in names:
            row = rows[s]
            arrays.append(np.asarray(row[1]))
            methods.append(getattr(row, "method", "FULL"))
        loaded.append((day, i, start, n, rows, div))
        if j % 200 == 0:
            print(day, Counter(methods), flush=True)
    assert len(loaded) == 1443 and np.array_equal(index.idx, np.sort(index.idx))
    np.save(OUT / "tapes.npy", np.concatenate(arrays), allow_pickle=False)
    index.assign(method=methods).to_parquet(OUT / "index.parquet", index=False)
    res = simulate(ARGS, output, CFG, prices, scores, loaded)
    res.equity_curve.to_csv(output / "equity.csv", index_label="date")
    res.closed_trades_df.to_csv(output / "trades.csv", index=False)
    print("Reference", res.equity_curve.iloc[-1], Counter(methods), flush=True)
    files = [OUT / "tapes.npy", OUT / "index.parquet", output / "equity.csv", output / "pilot-decisions.csv"]
    (OUT / "verified.json").write_text(json.dumps({p.as_posix(): digest(p) for p in files}, indent=2))


if __name__ == "__main__":
    prepare()

def consensus(scores):
    """Rebuild the four top tens from J data, without reading any outcome labels."""
    key = ["date", "symbol"]
    audit = pd.read_csv("doc/audit/us_pipeline_recherche_20261222/sources.csv", sep=";").set_index("fichier")
    control = scores.rename(columns={"trade_date": "date"}).set_index(key)
    votes = pd.DataFrame(index=control.index)
    common = None
    for model in MODELS:
        root = VARIANTS / model
        pool = pd.read_parquet(root / "pool.parquet")
        source = root / "signals.parquet"
        data.checked(source, audit.at[source.as_posix(), "sha256"])
        selected = pd.read_parquet(source, columns=key).set_index(key)
        assert not pool.duplicated(key).any() and selected.index.is_unique
        assert pool.date.nunique() == 1443 and pool.groupby("date").size().eq(179).all()
        identity = pool[key + ["oracle_rank", "model_sha256", "fold_start"]]
        if common is None:
            common = identity
        else:
            pd.testing.assert_frame_equal(common, identity)
        rank = pool.groupby("date").long_probability.rank(method="first", ascending=False)
        pick = rank.le(10) & pool.long_probability.gt(.5) & pool.long_auc.ge(.5)
        assert pick.eq(pool.selected).all() and rank.equals(pool.long_rank)
        assert pool.loc[pick].set_index(key).index.sort_values().equals(selected.index.sort_values())
        x = pool.set_index(key).reindex(control.index)
        dates = x.index.get_level_values("date")
        ready = (x.long_probability.notna() & x.long_auc.notna() & x.long_model_sha256.notna()
                 & x.long_model_sha256.eq(x.long_auc_model_sha256)
                 & (pd.to_datetime(x.long_auc_available_date) <= dates)
                 & (pd.to_datetime(x.model_available_date) <= dates))
        if model == "CONTROL":
            assert x.selected.all() and len(selected) == len(control) and x.oracle_rank.eq(control.oracle_rank).all()
            np.testing.assert_array_equal(x.long_probability, control.long_probability)
        votes[model] = x.selected.astype("boolean").where(ready)
    votes["unanimous"] = votes.all(axis=1).astype("boolean").mask(votes.isna().any(axis=1))
    votes.to_csv(OUT / "votes.csv")
    return {(t, s): None if pd.isna(value) else bool(value)
            for (t, s), value in votes.unanimous.items()}


def load_days():
    from common.p4_signal_decay import evaluate
    from scipy.stats import rankdata

    for path, sha in json.loads((OUT / "verified.json").read_bytes()).items():
        data.checked(data.Path(path), sha)
    prices, scores, sessions = data.archive(ARGS, CFG)
    votes = consensus(scores)
    slates = dict(tuple(scores.sort_values(["trade_date", "rank"]).groupby("trade_date")))
    index = pd.read_parquet(OUT / "index.parquet")
    values = np.load(OUT / "tapes.npy", allow_pickle=False, mmap_mode="r")
    tapes = [{} for _ in sessions]
    quality = [{} for _ in sessions]
    offset = 0
    for j, s, _, n, method in index.itertuples(index=False, name=None):
        tapes[j][s] = np.asarray(values[offset:offset+n])
        quality[j][s] = method
        offset += n
    assert offset == len(values)
    spy = prices.cols["SPY"]
    days, past = [], {}
    for j, (day, i, start, n, _, dividends) in enumerate(sessions):
        signal = prices.dates[i-1]
        slate = slates.get(signal, scores.iloc[:0])
        names = slate.symbol.tolist()
        past, p4 = evaluate(slate, past, j, signal.date(), ARCHIVE)
        tape = tapes[j]
        assert set(names) <= set(tape)
        px = {s: float(prices.open[i, prices.cols[s]]) for s in names}
        assert all(np.isfinite(v) and v > 0 for v in px.values())
        ev = dict(zip(names, slate.ev))
        joint = dict(zip(names, slate.p2_score))
        assert not names or slate.ev.isna().all() or np.isfinite(slate.ev).all()
        days.append(SimpleNamespace(
            day=day, j=j, signal=str(signal.date()), names=names, px=px, tape=tape, n=n, div=dividends,
            method=quality[j], spy=float(prices.close[i, spy]), spy_open=float(prices.open[i, spy]),
            ev=ev, joint=joint, rank=dict(zip(names, rankdata(-slate.p2_score.to_numpy()))),
            p4={s: p4[s]["p4_factor"] for s in names}, votes={s: votes[signal, s] for s in names},
            fallback=slate.ev.isna().all(),
            risk={s: prices.risk(i, s) for s in names},
            returns={s: prices.ret[i-60:i, prices.cols[s]].copy() for s in tape},
            prior={s: prices.close[i-1, prices.cols[s]] for s in tape}))
    assert sum(len(d.names) for d in days) == len(scores)
    return days
