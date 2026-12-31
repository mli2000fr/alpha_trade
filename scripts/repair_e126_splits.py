"""E126. Migration ponctuelle des deux séries 1D US auditées. Lecture seule par défaut."""
from __future__ import annotations

import argparse
from collections import Counter
from datetime import datetime, timezone
from decimal import Decimal, ROUND_HALF_UP
import gzip
from hashlib import sha256
import json
from pathlib import Path

from sqlalchemy import text

LIMITS = {"KLAC": "2026-06-18", "NVDA": "2024-06-10", "SBS": "2026-05-07"}
PRICES = ("open", "high", "low", "close", "adj_close", "vwap")
KLAC_ADJUSTED = {"2026-06-01", "2026-06-02", "2026-06-09", "2026-06-10", "2026-06-11"}
# Première séance cotée après chaque opération, diviseur cumulé AVANT la séance.
NVDA = (("2000-06-27", 480), ("2001-09-17", 240), ("2006-04-07", 120),
        ("2007-09-11", 60), ("2021-07-20", 40), ("2024-06-10", 10))
BEFORE = "7f867df9c9941f6cfd2771a79088c8b36c7a8d5c7ac1659b101b2d71c61c0e9e"
AFTER = "8a5fc11043564bfdd090faf18282decbf73dd8984ab01174a5a49b6c6860c68f"


def factors(symbol, day):
    """Diviseur des prix, multiplicateur des volumes (deux échelles indépendantes)."""
    if symbol == "NVDA":
        return next((n for boundary, n in NVDA if day < boundary), 1), 1
    if symbol == "SBS":
        return (5, 5) if day < "2026-05-07" else (1, 1)
    if symbol != "KLAC":
        raise ValueError(symbol)
    if day in KLAC_ADJUSTED:
        return 1, Decimal("0.1")
    return (10, 10) if day < "2026-06-12" else (1, 1)


def correct(rows):
    previous = {}
    result = []
    for row in rows:
        symbol, day = row["symbol"], row["day"]
        divisor, multiplier = factors(symbol, day)
        new = row.copy()
        for key in PRICES:
            if row[key] is not None:
                new[key] = (row[key] / divisor).quantize(Decimal("1e-8"), ROUND_HALF_UP)
        volume = row["volume"] * multiplier
        if volume != int(volume):
            raise ValueError(f"Volume non entier {symbol} {day}")
        new["volume"] = int(volume)
        if symbol == "KLAC" and day == "2026-06-18" and not volume:
            # OHLC concordants, volume manquant confirmé par ChartExchange et FinanceCharts.
            new["volume"] = 26_167_269
        if symbol in previous:
            prev, old_divisor = previous[symbol]
            if old_divisor != divisor and row["daily_return"] is not None:
                new["daily_return"] = (new["close"] / prev - 1).quantize(Decimal("1e-6"), ROUND_HALF_UP)
            if not Decimal(".65") < new["open"] / prev < Decimal("1.4"):
                raise ValueError(f"Rupture résiduelle {symbol} {day}")
        if not (0 < new["low"] <= min(new["open"], new["close"])
                <= max(new["open"], new["close"]) <= new["high"]
                and new["close"] == new["adj_close"]):
            raise ValueError(f"OHLC invalides {symbol} {day}")
        previous[symbol] = new["close"], divisor
        result.append(new)
    return result


def encode(rows):
    return json.dumps(rows, default=str, sort_keys=True, separators=(",", ":")).encode()


def digest(rows):
    return sha256(encode(rows)).hexdigest()


def read_rows(conn, lock=False):
    # Le miroir doit être strictement identique avant ET après, y compris les clés.
    daily = """SELECT symbol, DATE_FORMAT(date,'%Y-%m-%d') AS day, open, high, low,
        close, adj_close, volume, vwap, daily_return, instrument_id
        FROM stock_bars_daily WHERE symbol=:symbol AND date<=:end
        AND data_source='eodhd_eod' AND data_adjustment='split' AND is_filled=0 ORDER BY date"""
    mirror = """SELECT symbol, DATE_FORMAT(timestamp,'%Y-%m-%d') AS day, open_price AS open,
        high_price AS high, low_price AS low, close_price AS close, volume, vwa_price AS vwap, instrument_id
        FROM stock_bars WHERE symbol=:symbol AND timeframe='1D' AND timestamp<DATE_ADD(:end, INTERVAL 1 DAY)
        AND TIME(timestamp)='09:30:00' AND data_source='eodhd_eod' AND data_adjustment='split'
        ORDER BY timestamp"""
    rows = []
    for symbol, end in LIMITS.items():
        def fetch(query):
            stmt = text(query + (" FOR UPDATE" if lock else ""))
            return [dict(r) for r in conn.execute(stmt, dict(symbol=symbol, end=end)).mappings()]
        data, other = fetch(daily), fetch(mirror)
        if not data or len(data) != len(other) or any(
                any(a[k] != b[k] for k in b) for a, b in zip(data, other)):
            raise ValueError(f"Miroir 1D incohérent pour {symbol}")
        rows.extend(data)
    return rows


def update(conn, changed, mirror_changes):
    daily = text("""UPDATE stock_bars_daily SET open=:open, high=:high, low=:low, close=:close,
        adj_close=:adj_close, volume=:volume, vwap=:vwap, daily_return=:daily_return
        WHERE symbol=:symbol AND date=:day AND data_source='eodhd_eod'
        AND data_adjustment='split' AND is_filled=0""")
    mirror = text("""UPDATE stock_bars SET open_price=:open, high_price=:high, low_price=:low,
        close_price=:close, volume=:volume, vwa_price=:vwap
        WHERE symbol=:symbol AND timeframe='1D' AND timestamp=TIMESTAMP(:day,'09:30:00')
        AND data_source='eodhd_eod' AND data_adjustment='split'""")
    for stmt, data in ((daily, changed), (mirror, mirror_changes)):
        for i in range(0, len(data), 500):
            batch = data[i:i+500]
            if conn.execute(stmt, batch).rowcount != len(batch):
                raise ValueError("Nombre de lignes inattendu")


def run(conn, apply=False, restore=None):
    if conn.scalar(text("SELECT DATABASE()")) != "alpha_trade":
        raise ValueError("Base inattendue")
    if conn.scalar(text("""SELECT COUNT(*) FROM information_schema.tables
            WHERE table_schema=DATABASE() AND table_name IN ('stock_bars','stock_bars_daily')
            AND engine='InnoDB'""")) != 2:
        raise ValueError("Tables non transactionnelles")
    rows = read_rows(conn, lock=apply)
    origin, target = (AFTER, BEFORE) if restore else (BEFORE, AFTER)
    current = digest(rows)
    print("Empreinte lue", current, len(rows), flush=True)
    if current == target:
        print("Déjà à la cible, aucune écriture")
        return
    if current != origin:
        raise ValueError("Historique différent de la version auditée. Migration refusée.")
    if restore:
        with gzip.open(restore, "rb") as f:
            planned = json.load(f)
        for row in planned:
            for field in (*PRICES, "daily_return"):
                if row[field] is not None:
                    row[field] = Decimal(row[field])
    else:
        planned = correct(rows)
    if digest(planned) != target:
        raise ValueError("Empreinte cible incorrecte")
    changes = [b for a, b in zip(rows, planned, strict=True) if a != b]
    mirror_changes = [b for a, b in zip(rows, planned)
                      if any(a[k] != b[k] for k in ("open", "high", "low", "close", "volume", "vwap"))]
    print("Daily", Counter(r["symbol"] for r in changes), len(changes),
          "Miroir", len(mirror_changes), flush=True)
    if not apply:
        return
    directory = Path("backups/e126_splits")
    directory.mkdir(parents=True, exist_ok=True)
    backup = directory / (datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ_") + current[:12] + ".json.gz")
    with gzip.open(backup, "xb") as f:
        f.write(encode(rows))
    with gzip.open(backup, "rb") as f:
        if sha256(f.read()).hexdigest() != current:
            raise ValueError("Sauvegarde invalide")
    print("Sauvegarde", backup, flush=True)
    update(conn, changes, mirror_changes)
    if digest(read_rows(conn, lock=True)) != target:
        raise ValueError("Échec du contrôle final, transaction annulée")


if __name__ == "__main__":
    from database.connection import get_sqlalchemy_engine

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", action="store_true", help="Valider les écritures après sauvegarde")
    parser.add_argument("--restore", type=Path, help="Revenir à la version auditée depuis la sauvegarde")
    args = parser.parse_args()
    with get_sqlalchemy_engine(db_name="alpha_trade").begin() as connection:
        run(connection, args.apply, args.restore)
    print("Transaction terminée" if args.apply else "Simulation terminée")
