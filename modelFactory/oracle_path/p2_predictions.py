"""P2 raw forecasts for the fixed B slate. No portfolio positions or order decisions."""

import json
import logging
from datetime import UTC, datetime
from math import ceil

import numpy as np
import pandas as pd
from sqlalchemy import Column, Date, DateTime, Double, Integer, MetaData, String, Table, inspect, select

from service.q051_paper import virtual_p2

FIELDS = ["p2_early", "p2_win", "p2_tail", "p2_score"]
KEYS = ["trade_date", "symbol"]
COLUMNS = [*KEYS, "oracle_rank", "long_probability", "p2_sha256", *FIELDS]


def enabled(protocol):
    if protocol.get("p2_contract"):
        return True
    if not protocol.get("expected_value_contract"):
        return False
    from common.virtual_portfolios import P2_MODES, settings
    from common.q051_paper import reference

    if reference().get("pilot", {}).get("sizing") == "P2-P4":
        return True
    try:
        return not set(P2_MODES).isdisjoint(settings().enabled)
    except (OSError, ValueError, TypeError):
        logging.getLogger(__name__).warning("Configuration virtuelle P2 indisponible.", exc_info=True)
        return False


def candidates(root, directional, universe_size):
    from backtesting.per_symbol_selection import PerSymbolSelection, attach_calibration_auc, select_per_symbol

    top = ceil(0.1 * universe_size)
    policy = PerSymbolSelection(oracle_top_n=top, long_top_n=min(10, top), min_long_probability=0.5, min_long_auc=0.5)
    ranked = select_per_symbol(attach_calibration_auc(directional, root), policy, apply_anti_sl=False)
    return ranked.loc[ranked.selected, ["date", "symbol", "oracle_rank", "long_probability"]].rename(
        columns={"date": "trade_date"}
    )


def years_available(root):
    protocol = json.loads((root / "protocol.json").read_bytes())
    if protocol.get("p2_contract"):
        from .p2 import load_manifest

        return {r["year"] for r in load_manifest(root)["models"]}
    return set(virtual_p2.HASHES)


def score(root, selected):
    """Normalize on the entire daily slate, even if a candidate cannot enter the book."""
    rows = []
    weights = {}
    for stamp, group in selected.groupby("trade_date"):
        day = pd.Timestamp(stamp).date()
        if day.year not in weights:
            weights[day.year] = virtual_p2.resolve_model(root, day)
        model = weights[day.year]
        scores = virtual_p2.predict(group, day, weights=model)
        for t in group.itertuples():
            rows.append(
                [
                    stamp,
                    t.symbol,
                    int(t.oracle_rank),
                    float(t.long_probability),
                    model[1],
                    *[scores[t.symbol][name] for name in (*virtual_p2.HEADS, "score")],
                ]
            )
    return pd.DataFrame(rows, columns=COLUMNS)


def table():
    return Table(
        "oracle_path_p2_predictions",
        MetaData(),
        Column("batch_id", String(255), primary_key=True),
        Column("trade_date", Date, primary_key=True),
        Column("symbol", String(20), primary_key=True),
        Column("oracle_rank", Integer, nullable=False),
        Column("long_probability", Double, nullable=False),
        Column("p2_sha256", String(64), nullable=False),
        *(Column(c, Double, nullable=False) for c in FIELDS),
        Column("updated_at", DateTime, nullable=False),
    )


def write(conn, batch, days, forecasts):
    t = table()
    t.create(conn, checkfirst=True)
    dates = sorted({pd.Timestamp(d).date() for d in days})
    now = datetime.now(UTC).replace(tzinfo=None)
    records = forecasts[COLUMNS].to_dict("records")
    for r in records:
        r.update(batch_id=batch, trade_date=pd.Timestamp(r["trade_date"]).date(), updated_at=now)
        if r["trade_date"] not in dates:
            raise ValueError("P2 hors période de publication")
    # Replace complete slates, including dates on which no LONG remains.
    conn.execute(t.delete().where(t.c.batch_id == batch, t.c.trade_date.in_(dates)))
    if records:
        conn.execute(t.insert(), records)


def read(conn, batch, dates):
    t = table()
    if not inspect(conn).has_table(t.name):
        return pd.DataFrame(columns=COLUMNS)
    days = sorted({pd.Timestamp(d).date() for d in dates})
    stmt = select(t).where(
        t.c.batch_id == batch,
        t.c.trade_date.in_(days),
        t.c.updated_at <= datetime.now(UTC).replace(tzinfo=None),
    )
    frame = pd.read_sql(stmt, conn)
    frame["trade_date"] = pd.to_datetime(frame.trade_date)
    return frame[COLUMNS]


def verify(root, selected, saved):
    """Reject partial or stale days. Caller decides whether an entirely absent day can be recomputed."""
    if saved.empty and selected.empty:
        return
    if saved.empty or selected.empty:
        raise ValueError("P2 manquant ou différent de la sélection B. Relancer ML Predict.")
    pairs = selected[KEYS + ["oracle_rank", "long_probability"]].merge(
        saved, on=KEYS, how="outer", validate="1:1", suffixes=("_b", "")
    )
    if (
        pairs.isna().any().any()
        or not pairs.oracle_rank.eq(pairs.oracle_rank_b).all()
        or not np.allclose(pairs.long_probability, pairs.long_probability_b, rtol=0, atol=1.0e-10)
        or not pairs[FIELDS[:3]].apply(lambda s: s.between(0, 1)).all().all()
    ):
        raise ValueError("P2 incohérent avec le classement B. Relancer ML Predict.")
    for year, group in pairs.groupby(pairs.trade_date.dt.year):
        _, expected = virtual_p2.resolve_model(root, group.trade_date.iloc[0].date())
        if not group.p2_sha256.eq(expected).all():
            raise ValueError(f"Poids P2 différents pour {year}. Relancer ML Predict.")
    for _, g in pairs.groupby("trade_date"):
        x = g[FIELDS[:3]].copy()
        x.columns = list(virtual_p2.HEADS)
        if not np.allclose(virtual_p2.joint_score(x), g.p2_score, atol=1.0e-12, rtol=0):
            raise ValueError("Rang P2 enregistré invalide. Relancer ML Predict.")


def publish(engine, root, batch, protocol, directional, features):
    selected = candidates(root, directional, len(protocol["universe"]))
    eligible = selected.trade_date.dt.year.isin(years_available(root))
    count = int((~eligible).sum())
    selected = selected.loc[eligible]
    forecasts = pd.DataFrame(columns=COLUMNS)
    if not selected.empty:
        if not features:
            raise ValueError("Variables B manquantes pour P2")
        panel = pd.concat(features, ignore_index=True).rename(columns={"date": "trade_date"})
        inputs = selected.merge(panel, on=KEYS, validate="1:1")
        if len(inputs) != len(selected):
            raise ValueError("Variables B manquantes pour P2")
        forecasts = score(root, inputs)
    with engine.begin() as conn:
        write(conn, batch, directional.date.unique(), forecasts)
    return len(forecasts), count
