"""Shared, non-tradable E42/E43 signal. Learn only from outcomes known before the quarter."""

import gzip
import hashlib
import json
from io import BytesIO
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from . import e28_scores, pilot
from .pilot_journal import read_record

HISTORY = Path(__file__).parent / "models/e42/history.csv.gz"
SHA = "7fb49a473ed4a03bc9ed2a1e318645964bb6470781ebbb9ec9329db62b35f0b1"
MODES = ("E42", "E43")


def initial():
    raw = gzip.decompress(HISTORY.read_bytes())
    if hashlib.sha256(raw).hexdigest() != SHA:
        raise ValueError("Historique E42 modifié")
    return pd.read_csv(BytesIO(raw), parse_dates=["date", "available"], float_precision="round_trip")


def score(train, x, day):
    from scripts.research.us_e42_risque import FULL, fit, sizes

    quarter = pd.Timestamp(day).to_period("Q")
    train = train.loc[train.available.lt(quarter.start_time) & train.net.notna()].sort_values(["date", "symbol"])
    if train.duplicated(["date", "symbol"]).any() or not train.date.lt(train.available).all():
        raise ValueError("Historique E42 incohérent")
    meta = {
        "quarter": str(quarter),
        "training": len(train),
        "last": str(train.available.max().date()),
        "history_sha256": SHA,
    }
    if not x:
        return {}, meta
    frame = pd.DataFrame.from_dict(x, orient="index").reindex(columns=FULL).astype(float)
    if not np.isfinite(frame[["current", "long_auc", "oracle_rank"]]).all().all():
        raise ValueError("Signal LONG incomplet")
    with threadpool_limits(limits=1):
        (loss, p_loss), (large, p_large) = fit(train, frame, FULL)
    risk = p_loss - 2 * p_large
    f, lo, hi = sizes(risk, loss - 2 * large)
    meta.update(q75=float(lo), q90=float(hi))
    decisions = {}
    for i, s in enumerate(frame.index):
        decisions[s] = {
            "E42": float(f[i]),
            "E43": 0.5 if f[i] == 0.5 else 1.0,
            "risk": float(risk[i]),
            "p_loss": float(p_loss[i]),
            "p_large": float(p_large[i]),
            "available": int(frame.loc[s].count()),
        }
    return decisions, meta


def trajectory(current, older):
    from scripts.research.us_e39_consensus import agreement
    from scripts.research.us_e40_degradation import trajectory as changes

    v = changes(current).iloc[-1].to_dict()
    if older is not None:
        old = older.reindex(current.index)
        if pd.notna(old.iloc[-1]):
            v.update(spread=current.iloc[-1] - old.iloc[-1], disagree=float(old.iloc[-1] <= 0.5))
        for n in (5, 10):
            v[f"prior{n}"] = agreement(current, old, n).iloc[-1]
    return v


def paths(row, selector, root, manifest, history, bench, calendar):
    from modelFactory.oracle_path.directional import panels
    from modelFactory.oracle_path.directional_metrics import predict

    s = row.symbol
    today = calendar[-1]
    current = selector.select(s, "long", today)
    if not current or current["sha256"] != row.long_model_sha256 or pd.Timestamp(current["available"]) >= today:
        raise ValueError(f"Modèle LONG incompatible pour {s}")
    previous = [
        m for m in selector.groups[s, "long"][1] if m["year"] < current["year"] and pd.Timestamp(m["available"]) < today
    ]
    dates = calendar[(calendar.year == today.year) & (calendar > pd.Timestamp(current["available"]))][-21:]
    panel = panels(history, bench, calendar, feature_mode="compact_volatility")
    panel = panel[panel.date.isin(dates)]

    def path(model):
        file = (root / model["file"]).resolve()
        if not file.is_relative_to(root.resolve()) or hashlib.sha256(file.read_bytes()).hexdigest() != model["sha256"]:
            raise ValueError("Modèle LONG modifié")
        weights = joblib.load(file)
        if weights["features"] != manifest["features"]:
            raise ValueError("Variables LONG incompatibles")
        return pd.Series(predict(weights, panel), index=panel.date).reindex(dates)

    values = path(current)
    if not np.isclose(values.iloc[-1], row.long_probability, rtol=0, atol=1e-8):
        raise ValueError(f"Score LONG non reproduit pour {s}")
    values.iloc[-1] = row.long_probability
    return trajectory(values, path(previous[-1]) if previous else None)


def market(bars, slate, calendar, bench):
    from scripts.research.us_e13_trajectoires import channels
    from scripts.research.us_e31_divergences import SPLITS, price_paths

    dates = calendar[-61:]
    b = bench.set_index("date").reindex(dates)
    spy = b.adj_close.fillna(b.close).where(b.is_filled.eq(0))
    recent = bars[bars.date.isin(dates)]
    splits = pd.read_csv(SPLITS).drop_duplicates(["symbol", "event_ex_date"])
    x = price_paths(recent, slate, dates, splits).set_index("symbol")
    for n in (5, 20):
        x[f"relative{n}"] = x[f"price{n}"] - (spy.iloc[-1] / spy.iloc[-1 - n] - 1)
    grid = recent.set_index(["symbol", "date"]).reindex(
        pd.MultiIndex.from_product([x.index, dates], names=["symbol", "date"])
    )
    channels_today = channels(grid, spy.pct_change(fill_method=None))[0].reshape(len(x), 61, -1)
    x["log_volume"] = channels_today[:, -1, 3]
    for n in (5, 20):
        data = channels_today[:, -n:, :]
        ret = np.clip((1 + data[:, :, 0]) * (1 + data[:, :, 1]) - 1, -0.3, 0.3)
        volume = data[:, :, 3]
        x[f"mean_log_volume_{n}"] = volume.mean(axis=1)
        x[f"price_volume_{n}"] = (ret * volume).mean(axis=1) - ret.mean(axis=1) * volume.mean(axis=1)
    return x.to_dict("index")


def resolve(engine, records, calendar):
    """Seal the outcomes of prior complete LONG slates, with no access to future sessions."""
    from modelFactory.oracle.security_continuity import load_security_discontinuities
    from modelFactory.oracle_path import directional
    from modelFactory.oracle_path.labels import load_bars

    done = {pd.Timestamp(d) for r in records.values() for d in r["settled"]}
    pending = [d for d in records if d not in done and len(calendar) >= 12 and d <= calendar[-12]]
    settled = {}
    if not pending:
        return settled
    breaks = load_security_discontinuities()
    for d in pending:
        i = calendar.get_loc(d)
        dates = calendar[i : i + 12]
        names = list(records[d]["features"])
        nets = {}
        if names:
            bars = load_bars(engine, names, str(d.date()), str(dates[-1].date()))
            for s, g in bars.groupby("symbol", observed=True):
                y = directional.labels(
                    g, dates, directional.Settings(horizon_sessions=10), breaks.get(s, ()), include_net=True
                )
                if len(y) and pd.notna(y.net.iloc[0]):
                    nets[s] = float(y.net.iloc[0])
        settled[d] = {"available": str(dates[-1].date()), "net": nets}
    return {str(d.date()): v for d, v in settled.items()}


def history(records, calendar):
    from scripts.research.us_e42_risque import matured

    rows = []
    for stamp, r in records.items():
        for label, info in r["settled"].items():
            d = pd.Timestamp(label)
            available = pd.Timestamp(info["available"])
            if available > stamp or calendar.get_loc(available) != calendar.get_loc(d) + 11:
                raise ValueError("Échéance LONG incohérente")
            for s, net in info["net"].items():
                rows.append(
                    {
                        **records[d]["features"][s],
                        "date": d,
                        "symbol": s,
                        "available": stamp,
                        "maturity": available,
                        "net": net,
                        "large": float(net >= 0.15),
                    }
                )
    train = initial()
    if not rows:
        return train, {}
    live = pd.DataFrame(rows)
    baskets = live.assign(available=live.maturity)
    features = matured(baskets, calendar).iloc[-1].to_dict()
    return pd.concat([train, live.drop(columns="maturity")], ignore_index=True), features


def features(engine, root, day, calendar, slate, records, collective, report):
    from modelFactory.data_loader import load_benchmark_bars
    from modelFactory.oracle_path.directional import ModelSelector, load_manifest
    from modelFactory.oracle_path.labels import load_bars
    from scripts.research.us_e42_risque import FULL

    if slate.empty:
        return {}
    raw = (root / "protocol.json").read_bytes()
    manifest, checksum = load_manifest(root)
    if (
        hashlib.sha256(raw).hexdigest() != report["protocol_sha256"]
        or checksum != report["directional_manifest_sha256"]
        or manifest["contract"]["feature_mode"] != "compact_volatility"
    ):
        raise ValueError("Sélection LONG E42 incompatible")
    cfg = json.loads(raw)["training_config"]["data"]
    start = str(calendar[0].date())
    bench = load_benchmark_bars(engine, benchmark_symbol=cfg["benchmark_symbol"], start_date=start, end_date=str(day))
    bars = load_bars(engine, sorted(slate.symbol), start, str(day))
    prices = market(bars, slate, calendar, bench)
    index = e28_scores.sec_index()
    selector = ModelSelector(manifest)
    result = {}
    with threadpool_limits(limits=1):
        for row in slate.itertuples():
            s = row.symbol
            v = {
                **prices[s],
                **collective,
                "current": row.long_probability,
                "long_auc": row.long_auc,
                "oracle_rank": row.oracle_rank,
            }
            for n in (5, 20):
                prev = records.get(calendar[-1 - n], {}).get("ranks", {}).get(s)
                if prev is not None:
                    v[f"shift{n}"] = row.oracle_rank - prev
            v.update(paths(row, selector, root, manifest, bars[bars.symbol.eq(s)], bench, calendar))
            statement = e28_scores.filing(s, day, index, include_path=True)
            if statement["reason"] == "SCORED":
                for key in ("growth", "op_change"):
                    first, second, third = statement[key]
                    v.update({key: third, key + "_step": third - second, key + "_prev": second - first})
            result[s] = {key: float(v[key]) for key in FULL if key in v and np.isfinite(v[key])}
    return result


def shared(engine, root, folder, day, source, inputs, guard):
    from modelFactory.oracle.build_labels import nyse_sessions

    report = json.loads((folder / "selection.json").read_bytes())
    base = folder.parent / f"e42-risk-v1-{round(inputs['capital'] * 100)}c"
    base.mkdir(exist_ok=True)
    file = base / f"{day}.json"
    key = {k: v for k, v in inputs.items() if k != "mode"}
    if file.exists():
        record = read_record(file)
        if record["data"]["inputs"] != key:
            raise ValueError("Signal E42 déjà figé pour une autre sélection")
        return record
    records = {}
    parent = None
    for p in sorted(base.glob("????-??-??.json")):
        r = read_record(p)
        if p >= file or r["data"]["parent"] != parent:
            raise ValueError("Historique E42 incompatible")
        parent = r["sha256"]
        records[pd.Timestamp(p.stem)] = r["data"]
    cfg = json.loads((root / "protocol.json").read_bytes())["training_config"]["data"]
    start = pd.Timestamp(cfg["training_start_date"]).date()
    calendar = pd.DatetimeIndex(nyse_sessions(min(start, min(records).date()) if records else start, day))
    if calendar[-1].date() != day:
        raise ValueError("Calendrier E42 incohérent")
    ranked = pd.read_parquet(folder / "selection.parquet")
    slate = ranked[ranked.selected_before_pilot].copy()
    if set(slate.symbol) != {r["symbol"] for r in json.loads(source["inputs"]["candidates"])}:
        raise ValueError("Population B29 incompatible")
    train, collective = history(records, calendar)
    x = features(engine, root, day, calendar[calendar >= pd.Timestamp(start)], slate, records, collective, report)
    decisions, meta = score(train, x, day)
    settled = resolve(engine, records, calendar)
    ranks = {r.symbol: int(r.oracle_rank) for r in ranked.itertuples() if pd.notna(r.oracle_rank)}
    data = {
        "version": 1,
        "day": str(day),
        "inputs": key,
        "parent": parent,
        "features": x,
        "ranks": ranks,
        "settled": settled,
        "decisions": decisions,
        "model": meta,
        "frozen_at": guard(),
    }
    return pilot.publish(file, data)


def evaluate(engine, root, folder, day, source, inputs, guard):
    shared_record = shared(engine, root, folder, day, source, inputs, guard)
    data = shared_record["data"]
    decisions = {s: {**v, "factor": v[inputs["mode"]]} for s, v in data["decisions"].items()}
    return decisions, {"model": data["model"], "risk_sha256": shared_record["sha256"]}
