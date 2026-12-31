"""Two independent E49 pilots. Four virtual accounts sealed together after step 10."""

from datetime import date
from hashlib import sha256

import numpy as np
import pandas as pd

from common.p4_signal_decay import evaluate
from common.virtual_portfolios import E74, MIXED
from modelFactory.oracle.security_continuity import load_security_discontinuities

from . import pilot, virtual_p2
from .e53 import ACTIVE, PROTOCOL


def slope(values):
    y = np.asarray(values, dtype=float)
    ok = np.isfinite(y)
    if len(y) != 5 or not ok[-1] or ok.sum() < 3:
        return None
    t = np.arange(5)[ok]
    tx = t - t.mean()
    return float((tx * (y[ok] - y[-1])).sum() / (tx**2).sum())


def select(frame, memory, index):
    """E64. Preserve full-universe ranks, but blend the two local ranks within eligible LONGs."""
    if frame.symbol.duplicated().any() or frame.oracle_rank.duplicated().any() or frame.empty:
        raise ValueError("Population Oracle E74 invalide")
    pool = frame[frame.oracle_rank.le(179)].copy()
    if set(pool.oracle_rank) != set(range(1, 180)) or pool.symbol.isin(["SATS", "EXPI"]).any():
        raise ValueError("Univers E49 incomplet ou incompatible")
    ranked = pool[pool.long_probability.notna()].sort_values(
        ["long_probability", "oracle_rank", "symbol"], ascending=[False, True, True]
    )
    if not np.array_equal(ranked.long_rank.to_numpy(), np.arange(1, len(ranked) + 1)):
        raise ValueError("Rangs LONG E74 incohérents")
    eligible = ranked[ranked.long_rank.le(20) & ranked.long_probability.gt(0.5) & ranked.long_auc.ge(0.5)].copy()
    if (
        not pd.to_datetime(eligible.long_auc_available_date).lt(pd.to_datetime(eligible.date)).all()
        or eligible.long_model_sha256.isna().any()
        or not eligible.long_probability.le(1).all()
    ):
        raise ValueError("Calibration E74 indisponible à la date du signal")
    quota = int(eligible.long_rank.le(10).sum())
    names = set(eligible.symbol)
    snapshot = {}
    for t in frame.itertuples():
        valid = t.oracle_rank <= 179 and pd.notna(t.long_probability) and pd.notna(t.long_model_sha256)
        snapshot[t.symbol] = [
            int(t.oracle_rank),
            float(t.long_probability) if valid else None,
            str(t.long_model_sha256) if valid else None,
        ]
    hist = {item["index"]: item["values"] for item in memory if index - 4 <= item["index"] < index}
    hist[index] = snapshot
    raw = {}
    prob = {}
    for symbol in names:
        rows = [hist.get(i, {}).get(symbol, [None, None, None]) for i in range(index - 4, index + 1)]
        rank_slope = slope([r[0] for r in rows]) if index >= 4 else None
        raw[symbol] = -rank_slope if rank_slope is not None else np.nan
        prob[symbol] = slope([r[1] if r[2] == rows[-1][2] else None for r in rows]) if index >= 4 else None
    slopes = eligible.symbol.map(raw).astype(float)
    strength = (np.sign(slopes) * slopes.abs().where(slopes.abs() > 1e-12).rank(pct=True)).fillna(0)
    base = (eligible.long_rank.rank() + eligible.oracle_rank.rank()) / 2
    slates = {}
    for name, value in (("C5", strength.clip(lower=0)), ("B5", strength)):
        slate = eligible.assign(criterion=base - value * (len(eligible) - 1) / 4)
        slate = slate.sort_values(["criterion", "oracle_rank", "symbol"]).head(quota).copy()
        slate["rank"] = np.arange(1, len(slate) + 1)
        slates[name] = slate
    keep = [{"index": i, "values": v} for i, v in sorted(hist.items()) if i > index - 4]
    return slates, keep, prob


def exception(prices, symbol, trend, breaks):
    if trend is None or not trend > 1e-12 or len(prices.dates) < 21:
        return False
    values = []
    for s in (symbol, "SPY"):
        j = prices.cols[s]
        p = prices.close[-21:, j]
        op = prices.open[-20:, j]
        if (
            not np.isfinite(p).all()
            or p.min() <= 0
            or not np.isfinite(op).all()
            or op.min() <= 0
            or np.any(np.abs(op / p[:-1] - 1) > 0.45)
            or np.any(np.abs(p[1:] / p[:-1] - 1) > 0.45)
            or np.any(prices.split[-20:, j] != 1)
        ):
            return False
        for item in breaks.get(s, ()):
            if prices.dates[-21] <= item.last_predecessor_date and prices.dates[-1] >= item.first_successor_date:
                return False
        values.append((p[-1] / p[-6] - 1, p[-1] / p[0] - 1))
    (r5, r20), (spy5, spy20) = values
    return bool(r5 < spy5 and r20 < spy20 and (r5 <= -0.05 + 1e-12 or r20 <= -0.10 + 1e-12))


def advance_risk(risk, nav, market_up):
    """E68-C. The alert is based only on completed sessions of this account."""
    values = [*risk["nav"], float(nav)][-11:]
    level = sum(values[-1] <= t * values[0] for t in (0.98, 0.95, 0.92)) if len(values) == 11 else 0
    before, cut, wait = risk["level"], risk["cut"], risk["wait"]
    if level > before:
        cut, wait = level, 0
    else:
        if level < before and cut and not wait:
            wait = 5
        if wait and values[-1] > values[-2] and market_up:
            cut, wait = 0, 0
        elif wait:
            wait -= 1
            if wait == 0:
                cut = level
    return {"nav": values, "level": level, "cut": cut, "wait": wait}


def guide(engine, root, conn, day, entry, slate, prior, sessions, prices, high, index, model):
    book, i, history, _ = pilot.advance(conn, prior, sessions, prices, high)
    if i != index:
        raise ValueError("Décalage du pilote E74")
    allowed = []
    for s in slate.symbol:
        returns = prices.ret[-60:, prices.cols[s]]
        if len(returns) == 60 and np.isfinite(returns).all() and np.max(np.abs(returns)) <= 0.45:
            allowed.append(s)
    candidates = slate[slate.symbol.isin(allowed)][
        ["date", "symbol", "rank", "long_probability", "oracle_rank"]
    ].rename(columns={"date": "trade_date"})
    candidates["trade_date"] = pd.to_datetime(candidates.trade_date)
    scored = (
        pilot.rescore(engine, root, ACTIVE, candidates, {}, None, return_inputs=True)
        if len(candidates)
        else candidates.assign(ev=np.nan)
    )
    scores = virtual_p2.predict(scored, day, weights=model)
    # E64 settles the first pilot session at 0 and forecasts at j+1. advance settles at 1.
    plan = pilot.forecast(book, index + 1, prices, entry, scored, history, p2_scores=scores)
    virtual_p2.adjust(plan, scores)
    memory, decay = evaluate(slate, prior["p4_history"] if prior else {}, index, day, ACTIVE)
    targets = []
    for t in plan["targets"]:
        s = t["symbol"]
        targets.append(
            {"symbol": s, "close": t["close"], "weight": t["weight"] * t["coeff"]["P2"] * decay[s]["p4_factor"]}
        )
    return {
        "index": index,
        "entry": str(entry),
        "state": pilot.snapshot(book),
        "history": history,
        "p4_history": memory,
        "ranking": plan["ranking"],
        "slate": slate.symbol.tolist(),
        "targets": plan["targets"],
        "proposals": targets,
    }


def account(conn, mode, prior, sessions, prices, high, inputs, proposals, trends, breaks):
    capital = inputs["capital"]
    risk = prior["risk"] if prior else {"nav": [capital], "level": 0, "cut": 0, "wait": 0}
    spy = prices.close[:, prices.cols["SPY"]]

    def observe(i, nav):
        nonlocal risk
        if not np.isfinite(spy[i - 1 : i + 1]).all() or min(spy[i - 1 : i + 1]) <= 0:
            raise ValueError("Clôture SPY absente pour E74")
        risk = advance_risk(risk, nav, spy[i] > spy[i - 1])

    book, i, _, trace = pilot.advance(
        conn, prior, sessions, prices, high, simulation=MIXED, capital=capital, on_close=observe
    )
    targets = []
    for t in proposals:
        s = t["symbol"]
        restore = mode == "E74-C5-D" and risk["cut"] > 0 and exception(prices, s, trends[s], breaks)
        factor = 1.0 if mode in ("E74-C5", "E74-B5") or restore else 1.0 - risk["cut"] * 0.25
        weight = t["weight"] * (factor * book.mixed.factor)
        if not 0 < weight <= 0.2 + 1e-10:
            raise ValueError("Poids E74 invalide")
        targets.append(
            {**t, "base": t["weight"], "weight": weight, "factor": factor, "exception": restore, "trend": trends[s]}
        )
    return {
        "inputs": dict(inputs, mode=mode),
        "state": pilot.snapshot(book),
        "index": i,
        "transactions": book.orders,
        "settlements": trace,
        "targets": targets,
        "risk": risk,
    }


def build(engine, root, folder, day, source, prior, sessions, dates, inputs):
    if (
        inputs["batch"] != ACTIVE
        or source["inputs"]["protocol_sha256"] != PROTOCOL
        or sha256((root / "protocol.json").read_bytes()).hexdigest() != PROTOCOL
    ):
        raise ValueError("Les quatre comptes E74 attendent le modèle E49")
    if prior and (prior["inputs"]["batch"] != ACTIVE or set(prior["books"]) != set(E74)):
        raise ValueError("Historique E74 incompatible")
    index = prior["index"] + len(sessions) if prior else 0
    entry = date.fromisoformat(source["entry"])
    frame = pd.read_parquet(folder / "selection.parquet")
    if sha256((folder / "selection.parquet").read_bytes()).hexdigest() != inputs["selection_sha256"]:
        raise ValueError("Sélection E74 modifiée")
    slates, memory, trends = select(frame, prior["memory"] if prior else [], index)
    names = {"SPY", *(s for slate in slates.values() for s in slate.symbol)}
    if prior:
        for record in [*prior["guides"].values(), *prior["books"].values()]:
            names.update(record["state"]["held"])
            names.update(t["symbol"] for t in record["targets"])
    labels = sorted(names)
    weights = virtual_p2.resolve_model(root, day)
    ev = pilot.weights_file(root, ACTIVE, day)
    if weights[1] != source["inputs"]["p2_sha256"] or ev != source["inputs"]["ev_sha256"]:
        raise ValueError("Modèles de la sélection E74 incompatibles")
    guides, books = {}, {}
    breaks = load_security_discontinuities()
    with engine.connect() as conn:
        bars = pilot.daily_bars(conn, labels, dates[0], day)
        daily = {
            k: bars.pivot(index="date", columns="symbol", values=k)
            .astype(float)
            .reindex(index=pd.DatetimeIndex(dates), columns=labels)
            for k in ("open", "low", "high", "close")
        }
        prices = pilot.Prices(daily)
        high = daily["high"].values
        for name, slate in slates.items():
            previous = prior["guides"][name] if prior else None
            guides[name] = guide(
                engine, root, conn, day, entry, slate, previous, sessions, prices, high, index, weights
            )
        for mode in E74:
            previous = prior["books"][mode] if prior else None
            group = mode.split("-")[1]
            row = account(
                conn, mode, previous, sessions, prices, high, inputs, guides[group]["proposals"], trends, breaks
            )
            if row["index"] != index:
                raise ValueError("Compte E74 désynchronisé")
            row.update(day=str(day), entry=str(entry), ranking=guides[group]["ranking"])
            books[mode] = row
    if pilot.weights_file(root, ACTIVE, day) != ev:
        raise ValueError("Modèle E74 modifié")
    return {
        "books": books,
        "guides": guides,
        "memory": memory,
        "index": index,
        "ev_sha256": ev,
        "p2_sha256": weights[1],
    }
