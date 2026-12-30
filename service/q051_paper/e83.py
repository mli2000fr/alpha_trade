"""Prospective five-pilot portfolios. No broker connection or retrospective publication."""

import io
import json
from datetime import date
from hashlib import sha256
from math import fsum
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pandas as pd

from common.virtual_portfolios import E83, MIXED

from . import e74, e80, e96, pilot, virtual_p2

MODEL = Path(__file__).parent / "models/e83.zip"
CHECKSUM = "9570fddfb873d7b8d6cddcc5cb43b93ca603b17e2a0a3e4cb3e45ef86e34f85e"
NAMES = tuple(f"R{i}" for i in range(81, 86))
WARM = 20


def predict(features):
    from lightgbm import Booster
    from threadpoolctl import threadpool_limits

    payload = MODEL.read_bytes()
    if sha256(payload).hexdigest() != CHECKSUM:
        raise ValueError("Modèles E83 modifiés")
    result = pd.DataFrame(index=features.index, columns=NAMES, dtype=float)
    with ZipFile(io.BytesIO(payload)) as archive, threadpool_limits(limits=1):
        groups = json.loads(archive.read("groups.json"))
        for name in NAMES:
            labels = features.index.map(groups[name])
            if labels.isna().any():
                raise ValueError("Titre hors univers E83")
            for j in labels.unique():
                model = Booster(model_str=archive.read(f"{name}_{j}.txt").decode("utf8"))
                if model.feature_name() != e80.BASE:
                    raise ValueError("Variables E83 incompatibles")
                mask = labels == j
                result.loc[mask, name] = model.predict(features.loc[mask, e80.BASE], num_threads=1)
    if not ((result >= 0) & (result <= 1)).all().all():
        raise ValueError("Prévisions E83 invalides")
    return result


def select(pool, k, scores):
    if not 0 <= k <= min(10, len(pool)) or not scores.index.equals(pd.Index(pool.symbol)):
        raise ValueError("Population ou quota E83 incompatible")
    slates = {}
    for name in NAMES:
        ranked = (
            pool.assign(score=scores[name].to_numpy())
            .sort_values(["score", "oracle_rank", "symbol"], ascending=[False, True, True])
            .head(k)
            .copy()
        )
        ranked["rank"] = np.arange(1, k + 1)
        slates[name] = ranked
    return slates


def voices(marks):
    """E83-D ranks the five independent $20k sleeves after each completed close."""
    x = np.asarray(marks[-61:], dtype=float)
    if x.ndim != 2 or x.shape[1] != 5 or not np.isfinite(x).all() or (x <= 0).any():
        raise ValueError("Historique E83 invalide")
    if len(x) <= 5:
        return np.full(5, 0.2)
    returns = x[1:] / x[:-1] - 1
    ranks = 0.5 + np.sign(returns[:, :, None] - returns[:, None, :]).sum(axis=2) / 8
    rates = [ranks[-n:].mean(axis=0) for n in (5, 10, 20, 60)]
    return 0.2 + 0.1 * (np.mean(rates, axis=0) + 0.5 * (rates[0] - rates[-1]) - 0.5)


def penalty(marks, level):
    """E87-B observes the fresh proposal group, independently of the prepared voices."""
    x = np.asarray(marks, dtype=float)
    if len(x) <= 10:
        return [0] * 5
    status = []
    for n in (5, 10):
        ret = x[-1] / x[-1 - n] - 1
        status.append(np.sign(ret - np.median(ret)))
    return np.clip(np.asarray(level) - np.where(status[0] == status[1], status[0], 0), 0, 4).astype(int).tolist()


def combine(plans, weights, level):
    if len(plans) != 5 or len(level) != 5 or len(weights) != 5 or abs(sum(weights) - 1) > 1e-10:
        raise ValueError("Votes E83 incomplets")
    support = {}
    for plan, voice, step in zip(plans, weights, level, strict=True):
        if not 0 <= step <= 4 or not 0.099999 <= voice <= 0.300001:
            raise ValueError("Pénalité ou voix invalide")
        for symbol, size in plan.items():
            support.setdefault(symbol, []).append((voice, size, step))
    score = {s: fsum(v * w for v, w, _ in g) for s, g in support.items()}
    ranked = sorted(score, key=lambda s: (-score[s], s))[:5]
    return {
        s: fsum(v * w * (1 - 0.25 * (step / 4)) for v, w, step in support[s]) / fsum(v for v, _, _ in support[s])
        for s in ranked
    }


def portfolio(conn, previous, sessions, prices, high, capital, proposals, *, after_settle=None):
    closes = []
    book, index, _, trace = pilot.advance(
        conn,
        previous,
        sessions,
        prices,
        high,
        simulation=MIXED,
        capital=capital,
        after_settle=after_settle,
        on_close=lambda _, nav: closes.append(float(nav)),
    )
    targets = [dict(t, weight=float(t["weight"] * book.mixed.factor)) for t in proposals]
    if any(not 0 < t["weight"] <= 0.2 + 1e-10 for t in targets) or len(closes) != len(sessions):
        raise ValueError("Compte E83 incohérent")
    return {
        "index": index,
        "state": pilot.snapshot(book),
        "targets": targets,
        "transactions": book.orders,
        "settlements": trace,
    }, closes


def group(ctx, previous, sessions, slates):
    engine, root, conn, day, entry, prices, high, capital, model = ctx
    index = previous["index"] + len(sessions) if previous else 0
    guides = {}
    sleeves = {}
    closes = []
    for name in NAMES:
        guide = e74.guide(
            engine,
            root,
            conn,
            day,
            entry,
            slates[name],
            previous["guides"][name] if previous else None,
            sessions,
            prices,
            high,
            index,
            model,
        )
        sleeve, series = portfolio(
            conn,
            previous["sleeves"][name] if previous else None,
            sessions,
            prices,
            high,
            capital / 5,
            guide["proposals"],
        )
        sleeve["entry"] = str(entry)
        guides[name] = guide
        sleeves[name] = sleeve
        closes.append(series)
    marks = previous["marks"].copy() if previous else [[capital / 5] * 5]
    levels = previous["levels"] if previous else [0] * 5
    for row in zip(*closes, strict=True):
        marks.append(list(row))
        levels = penalty(marks, levels)
    return {"index": index, "guides": guides, "sleeves": sleeves, "marks": marks[-61:], "levels": levels}


def aggregate(sleeves):
    summary = {
        "nav": fsum(v["state"]["nav"] for v in sleeves.values()),
        "cash": fsum(v["state"]["cash"] for v in sleeves.values()),
        "held": {f"{n} · {s}": lot for n, v in sleeves.items() for s, lot in v["state"]["held"].items()},
    }
    return {
        "state": summary,
        "balances": {n: v["state"]["nav"] for n, v in sleeves.items()},
        **{
            field: [dict(row, leg=n) for n, v in sleeves.items() for row in v[field]]
            for field in ("transactions", "targets", "settlements")
        },
    }


def build(engine, root, folder, day, source, prior, sessions, dates, inputs):
    if (
        inputs["batch"] != e74.ACTIVE
        or source["inputs"]["protocol_sha256"] != e74.PROTOCOL
        or sha256((root / "protocol.json").read_bytes()).hexdigest() != e74.PROTOCOL
    ):
        raise ValueError("Les comptes E83 et E87 attendent E49")
    if prior and (
        prior["model"] != CHECKSUM or set(prior["books"]) != set(E83) or prior["inputs"]["batch"] != e74.ACTIVE
    ):
        raise ValueError("Journal E83 incompatible")
    path = folder / "selection.parquet"
    frame = pd.read_parquet(path)
    if sha256(path.read_bytes()).hexdigest() != inputs["selection_sha256"]:
        raise ValueError("Sélection E83 modifiée")
    pool, k = e80.population(frame, day)
    features, _ = e80.observations(engine, root, day, pool, {})
    slates = select(pool, k, predict(features))
    entry = date.fromisoformat(source["entry"])
    weights = virtual_p2.resolve_model(root, day)
    ev = pilot.weights_file(root, e74.ACTIVE, day)
    if weights[1] != source["inputs"]["p2_sha256"] or ev != source["inputs"]["ev_sha256"]:
        raise ValueError("Modèles de la sélection E83 incompatibles")
    names = {"SPY", *(s for slate in slates.values() for s in slate.symbol)}
    warm = prior["warm"] if prior else None
    cold = prior["cold"] if prior else None
    if prior:
        records = [prior["books"][m] for m in ("E83-D", "E87-B", "E96-C")]
        for g in (warm, cold):
            if g:
                records.extend([*g["guides"].values(), *g["sleeves"].values()])
        for record in records:
            names.update(record["state"]["held"])
            names.update(t["symbol"] for t in record["targets"])
    labels = sorted(names)
    capital = inputs["capital"]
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
        ctx = (engine, root, conn, day, entry, prices, high, capital, weights)
        warm = group(ctx, warm, sessions, slates)
        index = warm["index"]
        voice = voices(warm["marks"])
        books = {"E83-A": aggregate(warm["sleeves"])}
        if index >= WARM:
            cold = group(ctx, cold, sessions if cold else [], slates)
        for mode, group_state in [("E83-D", warm), ("E87-B", cold), ("E96-C", cold)]:
            active = group_state is not None
            previous = prior["books"][mode] if prior and (mode == "E83-D" or prior["cold"]) else None
            levels = cold["levels"] if mode != "E83-D" and cold else [0] * 5
            plans = (
                [{t["symbol"]: t["weight"] for t in group_state["guides"][n]["proposals"]} for n in NAMES]
                if active
                else [{}] * 5
            )
            sizes = combine(plans, voice, levels)
            if mode == "E96-C" and active:
                sizes, dispersion = e96.adjust(prices, cold["marks"], sizes, combine(plans, voice, [0] * 5))
            proposals = [
                {"symbol": s, "weight": w, "close": float(prices.close[-1, prices.cols[s]])} for s, w in sizes.items()
            ]
            if previous:
                previous = dict(previous, index=previous["local_index"])
            book, _ = portfolio(conn, previous, sessions if previous else [], prices, high, capital, proposals)
            if book["index"] != (group_state["index"] if active else 0):
                raise ValueError("Décalage des pilotes E83")
            book.update(
                voices=voice.tolist(),
                levels=levels,
                preparation=max(0, WARM - index) if mode != "E83-D" else 0,
                local_index=book["index"],
            )
            if mode == "E96-C":
                book["dispersion"] = dispersion if active else None
            books[mode] = book
        for mode, book in books.items():
            book.update(inputs=dict(inputs, mode=mode), index=index, day=str(day), entry=str(entry))
    if pilot.weights_file(root, e74.ACTIVE, day) != ev:
        raise ValueError("Modèle E83 modifié")
    return {
        "books": books,
        "warm": warm,
        "cold": cold,
        "model": CHECKSUM,
        "index": index,
        "ev_sha256": ev,
        "p2_sha256": weights[1],
    }
