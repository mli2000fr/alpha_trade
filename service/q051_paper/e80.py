"""Prospective E80 pair. No broker access, no backdated predictions."""

import json
from datetime import date
from hashlib import sha256
from pathlib import Path

import numpy as np
import pandas as pd

from backtesting.winner_pilot_data import SPLITS
from common.virtual_portfolios import E80, MIXED
from modelFactory.data_loader import load_benchmark_bars
from modelFactory.oracle.build_labels import nyse_sessions
from modelFactory.oracle.security_continuity import load_security_discontinuities
from modelFactory.oracle_path import directional
from modelFactory.oracle_path.directional_features import compact_columns
from modelFactory.oracle_path.labels import load_bars

from . import e74, pilot, virtual_p2

MODEL = Path(__file__).parent / "models/e80_c.txt"
CHECKSUM = "38f6364baaf7f66ab55b8a7823e5d970740371f9140ea8b06f6e637d2e36e4ad"
BASE = compact_columns("compact_volatility")
LOCAL = ["hit60", "hit252", "net60", "net252", "vol252", "strength252"]


def predict(frame):
    from lightgbm import Booster

    content = MODEL.read_bytes()
    if sha256(content).hexdigest() != CHECKSUM:
        raise ValueError("Modèle E80 modifié")
    model = Booster(model_str=content.decode("utf8"))
    if model.feature_name() != BASE + LOCAL:
        raise ValueError("Variables E80 incompatibles")
    return model.predict(frame[BASE + LOCAL], num_threads=2)


def population(frame, day):
    if day <= date(2025, 12, 31) or not pd.to_datetime(frame.date).dt.date.eq(day).all():
        raise ValueError("Date incompatible avec E80")
    # Verify the original 179 Oracle rows and raw ranks before widening the list.
    slates, _, _ = e74.select(frame, [], 0)
    pool = frame[frame.oracle_rank.le(179) & frame.long_probability.notna() & frame.long_auc.ge(0.5)].copy()
    if (
        pool.empty
        or not pool.long_probability.between(0, 1).all()
        or pool.long_model_sha256.isna().any()
        or not pd.to_datetime(pool.long_auc_available_date).lt(pd.Timestamp(day)).all()
    ):
        raise ValueError("Scores E49 absents ou postérieurs au signal")
    return pool, len(slates["C5"])


def measure(bars, benchmark, cal, events, splits, current):
    labels = directional.labels(bars, cal, directional.Settings(horizon_sessions=10), events, include_net=True)
    for ex in splits:
        labels.loc[(labels.date < ex) & (labels.available >= ex), ["net", "long"]] = np.nan
    last = labels.iloc[-1]
    result = float(last.long) if pd.notna(last.long) else None
    if not current:
        return None, result
    f = directional.panels(bars, benchmark, cal, feature_mode="compact_volatility")
    x = f.set_index("date").reindex(cal).join(labels.set_index("date")[["long", "net"]])
    for event in events:
        x.loc[(cal > event.last_predecessor_date) & (cal < event.first_successor_date + pd.offsets.BDay(252)), :] = (
            np.nan
        )
    if pd.isna(x.symbol.iloc[-1]):
        raise ValueError(f"Indicateurs E80 indisponibles pour {bars.symbol.iloc[0]}")
    values = x.iloc[-1][BASE].to_dict()
    for n in (60, 252):
        past = x.iloc[:-11].tail(n)
        for key, col in (("hit", "long"), ("net", "net")):
            values[key + str(n)] = np.float32(past[col].mean() if past[col].count() >= 30 else np.nan)
    for key, col in (("vol252", "rolling_volatility_20"), ("strength252", "relative_strength_20")):
        hist = x[col].tail(252)
        values[key] = np.float32(hist.mean() if hist.count() >= 60 else np.nan)
    return values, result


def observations(engine, root, day, pool, memory):
    start = json.loads((root / "protocol.json").read_bytes())["training_config"]["data"]["training_start_date"]
    cal = nyse_sessions(start, str(day))
    if cal[-1] != pd.Timestamp(day):
        raise ValueError("Clôture E80 inconnue")
    benchmark = load_benchmark_bars(engine, benchmark_symbol="SPY", start_date=start, end_date=str(day))
    events = load_security_discontinuities()
    splits = pd.read_csv(SPLITS, parse_dates=["event_ex_date"]).groupby("symbol").event_ex_date.unique().to_dict()
    due = memory.get("pending", {}).get(str(cal[-12].date()), {})
    names = set(pool.symbol)
    symbols = sorted(names | set(due))
    features = {}
    outcomes = {}
    for i in range(0, len(symbols), 25):
        bars = load_bars(engine, symbols[i : i + 25], start, str(day))
        for s, b in bars.groupby("symbol", observed=True):
            values, y = measure(b, benchmark, cal, events.get(s, ()), splits.get(s, ()), s in names)
            if s in names:
                features[s] = values
            if s in due and y is not None:
                outcomes[s] = y
    if set(features) != names:
        raise ValueError("Population E80 incomplète")
    frame = pd.DataFrame.from_dict(features, orient="index").loc[pool.symbol]
    return frame, outcomes


def observe(engine, root, day, pool, memory):
    frame, outcomes = observations(engine, root, day, pool, memory)
    return predict(frame), outcomes


def advantage(scores, results):
    symbols = sorted(set(scores) & set(results))
    y = np.array([results[s] for s in symbols])
    n = y.sum()
    if not 0 < n < len(y):
        return None
    ranks = pd.DataFrame([scores[s] for s in symbols]).rank()
    a, c = ranks[y == 1].sum()
    return float((c - a) / (n * (len(y) - n)))


def select(pool, k, dates, previous, outputs, outcomes):
    """Update only with fully matured scores that were actually recorded."""
    if len(dates) < 72 or not 0 <= k <= min(10, len(pool)):
        raise ValueError("Historique ou quota E80 invalide")
    stamps = [str(d) for d in dates]
    pending = previous.get("pending", {})
    past = previous.get("advantages", {})
    delta = advantage(pending.get(stamps[-12], {}), outcomes)
    hist = {d: past[d] for d in stamps[-60:-1] if d in past}
    if delta is not None:
        hist[stamps[-1]] = delta

    def mean(n):
        values = [hist[d] for d in stamps[-n:] if d in hist]
        return np.mean(values) if len(values) >= 10 else 0.0

    w = float(np.clip(0.5 + 1.5 * (mean(20) + mean(60)), 0.2, 0.8))
    ranked = pool.assign(C=outputs)
    if not ranked.C.between(0, 1).all():
        raise ValueError("Probabilités E80 invalides")
    ranked["D"] = (1 - w) * ranked.long_probability.rank(pct=True) + w * ranked.C.rank(pct=True)
    new = {d: pending[d] for d in stamps[-11:-1] if d in pending}
    new[stamps[-1]] = {r.symbol: [float(r.long_probability), float(r.C)] for r in ranked.itertuples()}
    plans = {}
    for arm in "CD":
        slate = ranked.sort_values([arm, "oracle_rank", "symbol"], ascending=[False, True, True]).head(k).copy()
        slate["rank"] = np.arange(1, k + 1)
        plans[arm] = slate
    return plans, {"pending": new, "advantages": hist, "weight": w}


def build(engine, root, folder, day, source, prior, sessions, dates, inputs):
    if (
        inputs["batch"] != e74.ACTIVE
        or source["inputs"]["protocol_sha256"] != e74.PROTOCOL
        or sha256((root / "protocol.json").read_bytes()).hexdigest() != e74.PROTOCOL
    ):
        raise ValueError("Les comptes E80 attendent E49")
    if prior and (
        prior["model"] != CHECKSUM or set(prior["books"]) != set(E80) or prior["inputs"]["batch"] != e74.ACTIVE
    ):
        raise ValueError("Journal E80 incompatible")
    path = folder / "selection.parquet"
    frame = pd.read_parquet(path)
    if sha256(path.read_bytes()).hexdigest() != inputs["selection_sha256"]:
        raise ValueError("Sélection E80 modifiée")
    pool, k = population(frame, day)
    memory = prior["memory"] if prior else {}
    slates, memory = select(pool, k, dates, memory, *observe(engine, root, day, pool, memory))
    entry = date.fromisoformat(source["entry"])
    index = prior["index"] + len(sessions) if prior else 0
    weights = virtual_p2.resolve_model(root, day)
    ev = pilot.weights_file(root, e74.ACTIVE, day)
    if weights[1] != source["inputs"]["p2_sha256"] or ev != source["inputs"]["ev_sha256"]:
        raise ValueError("Modèles de la sélection E80 incompatibles")
    names = {"SPY", *(s for slate in slates.values() for s in slate.symbol)}
    if prior:
        for record in [*prior["guides"].values(), *prior["books"].values()]:
            names.update(record["state"]["held"])
            names.update(t["symbol"] for t in record["targets"])
    labels = sorted(names)
    guides, books = {}, {}
    with engine.connect() as conn:
        bars = pilot.daily_bars(conn, labels, dates[0], day)
        daily = {
            key: bars.pivot(index="date", columns="symbol", values=key)
            .astype(float)
            .reindex(index=pd.DatetimeIndex(dates), columns=labels)
            for key in ("open", "low", "high", "close")
        }
        prices = pilot.Prices(daily)
        high = daily["high"].values
        for mode in E80:
            arm = mode[-1]
            guide = e74.guide(
                engine,
                root,
                conn,
                day,
                entry,
                slates[arm],
                prior["guides"][arm] if prior else None,
                sessions,
                prices,
                high,
                index,
                weights,
            )
            guides[arm] = guide
            book, i, _, trace = pilot.advance(
                conn,
                prior["books"][mode] if prior else None,
                sessions,
                prices,
                high,
                simulation=MIXED,
                capital=inputs["capital"],
            )
            targets = [dict(t, weight=t["weight"] * book.mixed.factor) for t in guide["proposals"]]
            if i != index or any(not 0 < t["weight"] <= 0.2 + 1e-10 for t in targets):
                raise ValueError("Compte E80 incompatible")
            books[mode] = {
                "inputs": dict(inputs, mode=mode),
                "day": str(day),
                "entry": str(entry),
                "index": i,
                "transactions": book.orders,
                "state": pilot.snapshot(book),
                "settlements": trace,
                "ranking": guide["ranking"],
                "targets": targets,
                "weight_C": 1.0 if arm == "C" else memory["weight"],
                "slate": guide["slate"],
            }
    if pilot.weights_file(root, e74.ACTIVE, day) != ev:
        raise ValueError("Modèle E80 modifié")
    return {
        "books": books,
        "guides": guides,
        "index": index,
        "model": CHECKSUM,
        "memory": memory,
        "ev_sha256": ev,
        "p2_sha256": weights[1],
    }
