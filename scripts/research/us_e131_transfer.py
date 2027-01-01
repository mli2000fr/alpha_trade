"""Transfert manuel du lot E131 validé. Lecture MySQL uniquement."""
from datetime import date
import math
from pathlib import Path
import shutil

from sqlalchemy import text

from service.migration import model_only
from service.migration.mysql import identifier
from service.migration.storage import sha_file
from scripts.research.us_e131_data import NEW, NAMES, read

TARGET = Path("backups") / ("E131-" + NEW[-6:])
TABLE = "`alpha_trade`.`model_training_batch`"


def literal(value):
    # Hex for text with backslashes, line breaks or quotes, independent of sql_mode.
    if value is None:
        return "NULL"
    if isinstance(value, (int, float)) and math.isfinite(value):
        return str(value)
    if isinstance(value, date):
        value = str(value)
    if not isinstance(value, str):
        raise ValueError(f"Type SQL non prévu {type(value)}")
    if all(c.isascii() and c.isprintable() and c not in "'\\" for c in value):
        return "'" + value + "'"
    return "CONVERT(X'" + value.encode("utf-8").hex() + "' USING utf8mb4)"


def sql(conn):
    row = conn.execute(text(f"SELECT * FROM {TABLE} WHERE batch_id=:lot"),
                       {"lot": NEW}).mappings().one()
    if (row["status"] != "completed" or not row["finished_at"] or row["symbols_failed"]
            or row["market_code"] != "US_EQ" or row["benchmark_instrument_id"] is not None):
        raise ValueError("Lot incomplet ou référence externe à résoudre via T5.6")
    columns = ",\n  ".join(identifier(k) for k in row)
    values = ",\n  ".join(literal(v) for v in row.values())
    # Validate all literals on the source without executing the INSERT.
    decoded = conn.exec_driver_sql("SELECT " + values).one()
    if not all((a == b or (isinstance(b, date) and a == str(b))) for a, b in zip(decoded, row.values(), strict=True)):
        raise ValueError("Valeur SQL différente après conversion")
    where = f"batch_id = {literal(NEW)}"
    select = (f"SELECT\n  {values}\n"
              f"FROM (SELECT 1 AS n) AS source_e131 LEFT JOIN {TABLE} AS deja_sur_place\n"
              f"  ON deja_sur_place.{where}\nWHERE deja_sur_place.batch_id IS NULL")
    if conn.exec_driver_sql(select).first() is not None:
        raise ValueError("Protection contre les doublons incorrecte")
    insert = f"INSERT INTO {TABLE} (\n  {columns}\n)\n{select}"
    return (f"-- E131. MySQL. Une seule fiche. Aucune modification si le lot existe déjà.\n"
            f"{insert};\n"
            f"SELECT ROW_COUNT() AS lignes_inserees;\n"
            f"SELECT batch_id, status, market_code, training_end_date, finished_at, universe_fingerprint "
            f"FROM {TABLE} WHERE {where};\n")


def export():
    from database.connection import get_sqlalchemy_engine
    root = Path.cwd()
    if TARGET.exists():
        raise FileExistsError(TARGET)
    model_only._check(root, NEW)
    files = model_only._files(root, NEW)
    protocol = read(root / model_only._prefix(NEW) / "protocol.json")
    if protocol["universe"] != NAMES or len(NAMES) != 1626 or not files:
        raise ValueError("Univers de transfert incorrect")
    engine = get_sqlalchemy_engine(db_name="alpha_trade")
    with engine.connect() as conn:
        conn.execute(text("SET TRANSACTION READ ONLY"))
        statement = sql(conn)
    stage = TARGET.with_name(TARGET.name + ".en_cours")
    stage.mkdir(exist_ok=False, parents=True)
    digests = []
    for item in files:
        name = item["path"]
        dst = stage / name
        dst.parent.mkdir(exist_ok=True, parents=True)
        shutil.copyfile(root / name, dst)
        digest = sha_file(dst)
        if digest != sha_file(root / name):
            raise ValueError(name)
        digests.append(f"{digest}  {name}")
    model_only._check(stage.resolve(), NEW)
    script = stage / "model_training_batch.sql"
    script.write_text(statement, encoding="utf-8")
    digests.append(f"{sha_file(script)}  {script.name}")
    (stage / "SHA256SUMS.txt").write_text("\n".join(digests) + "\n", encoding="utf-8")
    (stage / "LIRE_MOI.txt").write_text(
        f"E131 — {NEW}\n\n"
        "Transfert manuel sur un autre PC avec le projet à jour et les listes E130.\n"
        f"1. Copier le sous-dossier {NEW} depuis artifacts/models dans artifacts/models du projet cible. "
        "Conserver les autres modèles. Si ce sous-dossier existe déjà, vérifier les empreintes avant toute copie.\n"
        "2. Exécuter model_training_batch.sql dans MySQL sur le PC cible. Il ajoute une ligne si elle est absente. "
        "Vérifier le statut completed. Si le lot existe déjà, aucune fiche ne sera remplacée.\n"
        "3. Relancer l’IHM et sélectionner ce lot pour les essais. L’import ne change pas us_pipeline.\n\n"
        "Copie de prédiction sans données d’entraînement, cours ou scores historiques. "
        "Pour reproduire la comparaison, vérifier aussi les données corrigées E129 sur le PC cible. "
        "Ce dossier manuel est en clair. Le conserver en lieu privé. Il ne se charge pas dans T5.6.\n",
        encoding="utf-8-sig")
    stage.rename(TARGET)
    print("Transfert vérifié", TARGET.resolve(), "fichiers modèle", len(files),
          "octets", sum(item["size"] for item in files), "lignes SQL", 1)


if __name__ == "__main__":
    export()
