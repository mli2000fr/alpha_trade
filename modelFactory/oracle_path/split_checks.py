"""Contrôle des ruptures vérifiées et signalement des anomalies de l'univers."""
import json
from pathlib import Path

import numpy as np
import pandas as pd

from modelFactory.oracle_path.labels import load_bars

BOUNDARIES = {
    "KLAC": (("2026-05-29", "2026-06-01"), ("2026-06-02", "2026-06-03"),
             ("2026-06-08", "2026-06-09"), ("2026-06-11", "2026-06-12")),
    "SBS": (("2026-05-06", "2026-05-07"),),
    "NVDA": (("2000-06-26", "2000-06-27"), ("2001-09-10", "2001-09-17"),
             ("2006-04-06", "2006-04-07"), ("2007-09-10", "2007-09-11"),
             ("2021-07-19", "2021-07-20"), ("2024-06-07", "2024-06-10")),
}


REPAIRED = json.loads(Path(__file__).with_name("e129_boundaries.json").read_bytes())
VOLUME_REVIEW = json.loads(Path(__file__).with_name("e129_volumes.json").read_bytes())


def review_bars(bars, sessions, symbols):
    """Contrôles sans données futures. Un grand mouvement seul reste un avertissement."""
    if bars.duplicated(["symbol", "date"]).any():
        raise ValueError("Plusieurs cours par séance après sélection de la source")
    x = bars.sort_values(["symbol", "date"]).copy()
    prices = x[["open", "high", "low", "close"]]
    invalid = (~np.isfinite(prices).all(axis=1) | ~prices.gt(0).all(axis=1) | x.high.lt(prices.max(axis=1))
               | x.low.gt(prices.min(axis=1)) | x.volume.lt(0))
    if invalid.any():
        row = x.loc[invalid].iloc[0]
        raise ValueError(f"{row.symbol} {row.date} · OHLCV incohérents avant entraînement")
    x["date"] = pd.to_datetime(x.date)
    prev = x.groupby("symbol").close.shift()
    x["gap"] = x.open / prev
    x["zero"] = x.volume.le(0) | x.is_filled.ne(0)
    x["jump"] = x.gap.gt(1.4) | x.gap.lt(1 / 1.4)
    issues = {}
    for symbol in symbols:
        group = x[x.symbol == symbol]
        if group.empty:
            issues[symbol] = {"absent": True}
            continue
        dates = pd.DatetimeIndex(group.date)
        watch = []
        for day, turnover in VOLUME_REVIEW.get(symbol, []):
            # Alerte seulement si la séance est incluse et son anomalie toujours plausible.
            if pd.Timestamp(day) in dates:
                row = group.iloc[dates.get_loc(day)]
                if abs(float(row.close) * float(row.volume) / turnover - 1) < .03:
                    watch.append(day)
        median = group.volume.rolling(20, min_periods=20).median()
        ratio = median / median.shift(20).replace(0, np.nan)
        unusual = (ratio.gt(5) | ratio.lt(.2)) & median.gt(0)
        details = {"sans_volume_ou_remplies": int(group.zero.sum()),
                   "volumes_e129_a_verifier": watch,
                   "variations_volume_20_seances": group.loc[unusual & ~unusual.shift(fill_value=False), "date"].dt.strftime("%Y-%m-%d").tolist(),
                   "manquantes_internes": int(len(sessions[(sessions >= dates[0]) & (sessions <= dates[-1])].difference(dates))),
                   "retard": int((sessions > dates[-1]).sum()),
                   "hors_calendrier": int(len(dates.difference(sessions))),
                   "ruptures_a_verifier": group.loc[group.jump, "date"].dt.strftime("%Y-%m-%d").tolist()}
        if any(details.values()):
            issues[symbol] = details
    return issues


def check_adjustments(engine, symbols, start, end):
    """Inclure les 1 100 jours d'amorçage des indicateurs, sans consulter de séance future."""
    first = pd.Timestamp(start) - pd.Timedelta(days=1100)
    last = pd.Timestamp(end)
    reviewed = {s for s, dates in REPAIRED.items()
                if any(first <= pd.Timestamp(a) < pd.Timestamp(b) <= last for a, b, _, _ in dates)}
    relevant = sorted(set(symbols).intersection(set(BOUNDARIES) | reviewed))
    if not relevant:
        return None
    bars = load_bars(engine, relevant, first.date(), last.date())
    for symbol in relevant:
        data = bars[bars.symbol == symbol].set_index("date").sort_index()
        for a, b, ratio, turnover in REPAIRED.get(symbol, ()):
            before, day = map(pd.Timestamp, (a, b))
            if not first <= before < day <= last:
                continue
            if day not in data.index or before not in data.index:
                raise ValueError(f"{symbol} {day.date()} · séances manquantes E129")
            row, prev = data.loc[day], float(data.at[before, "close"])
            # Ces deux rapports résistent à un futur réajustement uniforme prix / volume.
            if not (prev > 0 and abs(float(row.open) / prev / ratio - 1) < .02
                    and abs(float(row.close) * float(row.volume) / turnover - 1) < .10):
                raise ValueError(f"{symbol} {day.date()} · prix ou volume E129 à contrôler avant entraînement")
        for pair in BOUNDARIES.get(symbol, ()):
            before, day = map(pd.Timestamp, pair)
            if not first <= before < day <= last:
                continue
            if day not in data.index or before not in data.index:
                raise ValueError(f"{symbol} {day.date()} · séances manquantes pour contrôler le split")
            row = data.loc[day]
            prev = float(data.at[before, "close"])
            if not all(prev > 0 and 0.75 < float(row[k]) / prev < 1.33
                       for k in ("open", "close", "adj_close")):
                raise ValueError(f"{symbol} {day.date()} · rupture de prix E126 avant entraînement")
        if symbol == "KLAC":
            # Le volume de cinq barres déjà ajustées était dix fois trop grand.
            for day in pd.to_datetime(["2026-06-01", "2026-06-02", "2026-06-09",
                                       "2026-06-10", "2026-06-11", "2026-06-18"]):
                if first <= day <= last and (day not in data.index or not
                        0 < data.at[day, "volume"] * data.at[day, "close"] < 10_000_000_000):
                    raise ValueError(f"KLAC {day.date()} · volume incohérent avant entraînement")
    # Versionner le protocole pour refuser une reprise sur les anciens fichiers de données.
    return {"revision": "E129-1" if reviewed.intersection(relevant) else "E126-1", "symbols": relevant}
