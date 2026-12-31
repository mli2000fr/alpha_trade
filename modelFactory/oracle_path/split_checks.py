"""Contrôle des ruptures E126 sur les cours sélectionnés pour un nouvel entraînement."""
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


def check_adjustments(engine, symbols, start, end):
    """Inclure les 1 100 jours d'amorçage des indicateurs, sans consulter de séance future."""
    first = pd.Timestamp(start) - pd.Timedelta(days=1100)
    last = pd.Timestamp(end)
    relevant = sorted(set(symbols).intersection(BOUNDARIES))
    if not relevant:
        return None
    bars = load_bars(engine, relevant, first.date(), last.date())
    for symbol in relevant:
        data = bars[bars.symbol == symbol].set_index("date").sort_index()
        for pair in BOUNDARIES[symbol]:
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
    return {"revision": "E126-1", "symbols": relevant}
