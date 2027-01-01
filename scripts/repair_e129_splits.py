"""E129 · Réparation US ponctuelle, transactionnelle et bornée à la photographie auditée."""
import argparse
from collections import Counter
from datetime import datetime, timezone
from decimal import Decimal as D, ROUND_HALF_UP
import gzip
import json
from pathlib import Path

from sqlalchemy import text
from scripts.repair_e126_splits import PRICES, encode, digest

BEFORE = "b55c89d9b0118bcee89c6ad4307783ce0306489cf3248b50f37c4015bd417dd0"
AFTER = "ca28c76a15f5083aa563cd604dfba474b433d8269c3fea6ff9a89714d9fa2d94"
# Première rupture, séance ex, facteur de cotation constaté.
SPLITS = {
    "MNST": ("2026-07-13", "2026-08-11", "2"),
    "SFBS": ("2026-07-13", "2026-08-21", "2"),
    "RUSHA": ("2026-07-13", "2026-09-01", "1.5"),
    "SNEX": ("2026-06-09", "2026-07-20", "1.5"),
    "EMBJ": ("2026-11-09", "2026-11-16", "4"),
    "SITM": ("2026-11-30", "2026-12-07", "3"),
    "CLBK": ("2026-07-13", "2026-07-21", "2.2"),
    "ATRO": ("2026-06-01", "2026-06-15", "1.253"),
}
# Scissions et fusion. Défaire uniquement les blocs anticipés, sans créer de parts.
OTHER = {
    "AVB": ("2026-07-10", "2026-08-14"),
    "REZI": ("2026-07-10", "2026-08-04"),
    "SPGI": ("2026-05-29", "2026-07-01"),
}
# Cumul des anciennes opérations compté une seconde fois dans les volumes EOD.
EXCESS = {
    "SNEX": (("2023-11-27", "3.375"), ("2025-03-24", "2.25"), ("2026-03-23", "1.5")),
    "RUSHA": (("2020-10-13", "2.25"), ("2023-08-29", "1.5")),
    "MNST": (("2023-03-28", "2"),),
    "ATRO": (("2018-10-11", "1.182"),),
}
ONE = D(1)


def factors(s, day):
    """Multiplicateurs indépendants pour prix et volumes."""
    if s in OTHER:
        if s == "AVB" and "2026-07-13" <= day <= "2026-08-14":
            return D("2.793"), ONE / D("2.793")**2
        if s == "REZI" and "2026-07-13" <= day < "2026-08-04":
            return D("1.4377"), ONE / D("1.4377")
        if s == "SPGI":
            if day in ("2026-06-01", "2026-06-02"):
                return D("1.057"), ONE / D("1.057")**2
            if "2026-06-22" <= day < "2026-07-01":
                return D("1.057"), ONE / D("1.057")
        return ONE, ONE
    first, ex, n = SPLITS[s]
    f = D(n)
    if day >= ex:
        return ONE, ONE
    already = day >= first
    if s == "SNEX" and "2026-06-22" <= day < "2026-07-13":
        already = False
    if s == "ATRO" and "2026-06-03" <= day < "2026-06-09":
        already = False
    if already:
        if s in {"EMBJ", "SITM"} or (s == "SNEX" and day < "2026-06-22"):
            return ONE, ONE
        return ONE, ONE / f
    excess = next((D(r) for boundary, r in EXCESS.get(s, ()) if day < boundary), ONE)
    return ONE / f, f / excess


def correct(rows):
    out, last = [], {}
    for r in rows:
        s, day = r["symbol"], r["day"]
        p, v = factors(s, day)
        a = dict(r)
        for col in PRICES:
            if a[col] is not None:
                a[col] = (a[col] * p).quantize(D("1e-8"), ROUND_HALF_UP)
        a["volume"] = int((a["volume"] * v).quantize(ONE, ROUND_HALF_UP))
        if not (0 < a["low"] <= min(a["open"], a["close"]) <= max(a["open"], a["close"]) <= a["high"]
                and a["adj_close"] == a["close"] and (a["volume"] > 0) == (r["volume"] > 0)):
            raise ValueError(f"{s} {day} OHLCV")
        # Même source, sauf au premier jour du flux Alpaca dont les deux sources sont recalées.
        key = s, r["src"]
        if key in last:
            prev, old_p = last[key]
            if p != old_p:
                if a["daily_return"] is not None:
                    a["daily_return"] = (a["close"] / prev - 1).quantize(D(".000001"), ROUND_HALF_UP)
                if not D(".65") < a["open"] / prev < D("1.35"):
                    raise ValueError(f"{s} {day} discontinuité après correction")
        last[key] = a["close"], p
        out.append(a)
    return out


def read(conn, lock=False):
    sql = """SELECT d.symbol,DATE_FORMAT(d.date,'%Y-%m-%d') day,d.data_source src,
        d.open,d.high,d.low,d.close,d.adj_close,d.volume,d.vwap,d.daily_return,
        b.data_source mirror,b.open_price mo,b.high_price mh,b.low_price ml,
        b.close_price mc,b.volume mv,b.vwa_price mw,b.data_adjustment ma
        FROM stock_bars_daily d LEFT JOIN stock_bars b ON b.timeframe='1D'
        AND b.symbol=d.symbol AND b.timestamp=TIMESTAMP(d.date,'09:30:00')
        WHERE d.symbol=:s AND d.date BETWEEN :first AND :last
        AND d.data_adjustment='split' AND d.is_filled=0 ORDER BY d.date,d.data_source"""
    rows = []
    for s in sorted(set(SPLITS) | set(OTHER)):
        first, end = OTHER[s] if s in OTHER else ("1900-01-01", SPLITS[s][1])
        part = conn.execute(text(sql + (" FOR UPDATE" if lock else "")), dict(s=s, first=first, last=end))
        for row in part.mappings():
            a = dict(row)
            mirror = [a.pop(k) for k in ("mo", "mh", "ml", "mc", "mv", "mw")]
            same = a["src"] == a["mirror"]
            if not a["mirror"] or a.pop("ma") != "split" or a["src"] not in {"alpaca_sip", "eodhd_eod"}:
                raise ValueError((s, a["day"], "source"))
            if same and mirror != [a[k] for k in ("open", "high", "low", "close", "volume", "vwap")]:
                raise ValueError((s, a["day"], "miroir"))
            if not same and not (a["src"] == "eodhd_eod" and a["mirror"] == "alpaca_sip" and (
                    (s == "AVB" and a["day"] == "2026-08-14") or
                    (s in {"EMBJ", "SITM"} and "2026-10-12" <= a["day"] <= "2026-10-16"))):
                raise ValueError((s, a["day"], "chevauchement"))
            rows.append(a)
    return rows


def update(conn, changed, mirrors):
    daily = """UPDATE stock_bars_daily SET open=:open, high=:high, low=:low, close=:close,
        adj_close=:adj_close,volume=:volume,vwap=:vwap,daily_return=:daily_return
        WHERE symbol=:symbol AND date=:day AND data_source=:src AND data_adjustment='split' AND is_filled=0"""
    mirror = """UPDATE stock_bars SET open_price=:open, high_price=:high, low_price=:low,
        close_price=:close, volume=:volume,vwa_price=:vwap WHERE symbol=:symbol AND timeframe='1D'
        AND timestamp=TIMESTAMP(:day,'09:30:00') AND data_source=:src AND data_adjustment='split'"""
    for sql, rows in [(daily, changed), (mirror, mirrors)]:
        for i in range(0, len(rows), 500):
            part = rows[i:i+500]
            if conn.execute(text(sql), part).rowcount != len(part):
                raise ValueError("Nombre de lignes inattendu")


def run(conn, apply=False, restore=None):
    if conn.scalar(text("SELECT DATABASE()")) != "alpha_trade" or conn.scalar(text(
            """SELECT COUNT(*) FROM information_schema.tables WHERE table_schema=DATABASE()
            AND table_name IN ('stock_bars','stock_bars_daily') AND engine='InnoDB'""")) != 2:
        raise ValueError("Base ou moteur inattendu")
    rows = read(conn, lock=apply)
    origin, target = (AFTER, BEFORE) if restore else (BEFORE, AFTER)
    current = digest(rows)
    print("Source", current, len(rows), flush=True)
    if current == target:
        print("Déjà à la cible, aucune écriture")
        return
    if current != origin:
        raise ValueError("Photographie différente, opération refusée")
    if restore:
        with gzip.open(restore, "rb") as f:
            planned = json.load(f)
        for row in planned:
            for k in (*PRICES, "daily_return"):
                if row[k] is not None:
                    row[k] = D(row[k])
    else:
        planned = correct(rows)
    if digest(planned) != target:
        raise ValueError("Empreinte cible incorrecte")
    changes = [b for a, b in zip(rows, planned, strict=True) if a != b]
    mirrors = [b for a, b in zip(rows, planned) if b["src"] == b["mirror"] and
               any(a[k] != b[k] for k in ("open", "high", "low", "close", "volume", "vwap"))]
    for label, part in [("daily", changes), ("miroir", mirrors)]:
        print(label, len(part), Counter(r["symbol"] for r in part), flush=True)
    if not apply:
        return
    folder = Path("backups/e129_splits")
    folder.mkdir(exist_ok=True, parents=True)
    path = folder / (datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ_") + current[:12] + ".json.gz")
    with gzip.open(path, "xb") as f:
        f.write(encode(rows))
    with gzip.open(path, "rb") as f:
        if digest(json.load(f)) != current:
            raise ValueError("Sauvegarde invalide")
    print("Sauvegarde vérifiée", path, flush=True)
    update(conn, changes, mirrors)
    if digest(read(conn, lock=True)) != target:
        raise ValueError("Contrôle final en échec, annulation")


if __name__ == "__main__":
    from database.connection import get_sqlalchemy_engine
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--restore", type=Path)
    args = parser.parse_args()
    with get_sqlalchemy_engine(db_name="alpha_trade").begin() as connection:
        run(connection, args.apply, args.restore)
    print("Transaction terminée" if args.apply else "Simulation terminée")
