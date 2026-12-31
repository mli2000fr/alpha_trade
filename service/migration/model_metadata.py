"""One completed US training record. No dump, schema changes or upserts."""

from datetime import date

from .mysql import identifier

TABLE = "`alpha_trade`.`model_training_batch`"


def _read(cursor, batch, *, lock=False):
    cursor.execute(f"SELECT * FROM {TABLE} WHERE batch_id=%s" + (" FOR UPDATE" if lock else ""), (batch,))
    row = cursor.fetchone()
    if row is None:
        return None
    return {k: str(v) if isinstance(v, date) else v for k, v in row.items()}


def _validate(row, batch):
    if not row or row.get("batch_id") != batch or row.get("status") != "completed" or row.get("market_code") != "US_EQ":
        raise ValueError("Fiche model_training_batch absente ou incompatible avec ce modèle US terminé.")


def capture(db, batch):
    with db.connect("alpha_trade") as conn, conn.cursor() as cursor:
        row = _read(cursor, batch)
        _validate(row, batch)
        uid = None
        if row.get("benchmark_instrument_id") is not None:
            cursor.execute(
                "SELECT instrument_uid FROM alpha_trade.instruments WHERE instrument_id=%s AND market_code=%s",
                (row["benchmark_instrument_id"], row["market_code"]),
            )
            instrument = cursor.fetchone()
            if not instrument or not instrument["instrument_uid"]:
                raise ValueError("Instrument de référence source introuvable.")
            uid = instrument["instrument_uid"]
        return {"row": row, "benchmark_uid": uid}


def target_row(cursor, batch, metadata, *, lock=False):
    row = metadata["row"].copy()
    _validate(row, batch)
    cursor.execute("SELECT market_code FROM alpha_trade.markets WHERE market_code=%s", (row["market_code"],))
    if not cursor.fetchone():
        raise ValueError("Marché US_EQ absent sur la cible.")
    if row.get("benchmark_instrument_id") is not None:
        cursor.execute(
            "SELECT instrument_id FROM alpha_trade.instruments WHERE instrument_uid=%s AND market_code=%s",
            (metadata["benchmark_uid"], row["market_code"]),
        )
        instrument = cursor.fetchone()
        if not instrument:
            raise ValueError("Instrument de référence absent sur la cible.")
        row["benchmark_instrument_id"] = instrument["instrument_id"]
    existing = _read(cursor, batch, lock=lock)
    columns = [d[0] for d in cursor.description]
    if set(columns) != set(row):
        raise ValueError("Schémas model_training_batch différents. Aligner les versions avant import.")
    if existing is not None and existing != row:
        raise ValueError("Une fiche différente existe déjà pour ce batch. Import refusé.")
    return row, existing is None


def insert(cursor, row):
    columns = ", ".join(map(identifier, row))
    params = ", ".join(["%s"] * len(row))
    cursor.execute(f"INSERT INTO {TABLE} ({columns}) VALUES ({params})", tuple(row.values()))
    if _read(cursor, row["batch_id"]) != row:
        raise ValueError("Fiche de modèle différente après insertion. Import annulé.")
