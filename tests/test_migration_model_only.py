"""T5.6 single model · encrypted fixtures and isolated transactional SQL."""

import json
import sqlite3
from contextlib import contextmanager

import pytest
from streamlit.testing.v1 import AppTest
from test_migration_us_daily import BATCH, PASSWORD, model_tree

from ihm.services import migration_runner
from service.migration import cli, engine, inventory, model_only, profiles
from service.migration.mysql import MySQL


class Database:
    """Adapt only the queries issued by the transfer to an in-memory schema."""

    def __init__(self, source=False):
        self.db = sqlite3.connect(":memory:", isolation_level=None)
        self.db.row_factory = sqlite3.Row
        self.db.executescript("""
        ATTACH DATABASE ':memory:' AS alpha_trade;
        CREATE TABLE alpha_trade.model_training_batch(
            batch_id TEXT PRIMARY KEY, status TEXT, market_code TEXT, benchmark_instrument_id INTEGER, comment TEXT);
        CREATE TABLE alpha_trade.markets(market_code TEXT);
        INSERT INTO alpha_trade.markets VALUES ('US_EQ');
        CREATE TABLE alpha_trade.instruments(instrument_uid TEXT, instrument_id INTEGER, market_code TEXT);
        INSERT INTO alpha_trade.model_training_batch VALUES ('other','completed','US_EQ',NULL,'untouched');
        """)
        self.db.execute("INSERT INTO alpha_trade.instruments VALUES ('SPY',?,'US_EQ')", (10 if source else 99,))
        if source:
            self.db.execute(
                "INSERT INTO alpha_trade.model_training_batch VALUES (?,'completed','US_EQ',10,'private-note')",
                (BATCH,),
            )
        self.fail = False

    @contextmanager
    def connect(self, name):
        assert name == "alpha_trade"
        yield self

    @contextmanager
    def cursor(self):
        yield self

    def execute(self, query, args):
        self.c = self.db.execute(query.replace("%s", "?").replace(" FOR UPDATE", ""), args)
        self.description = self.c.description

    def fetchone(self):
        row = self.c.fetchone()
        return dict(row) if row else None

    def begin(self):
        self.db.execute("BEGIN")

    def commit(self):
        if self.fail:
            raise RuntimeError("commit failed")
        self.db.commit()

    def rollback(self):
        self.db.rollback()


@pytest.fixture
def package(tmp_path, monkeypatch):
    src = tmp_path / "src"
    src.mkdir()
    m = model_tree(src)
    report = {"batch_id": BATCH, "status": "completed", "serving_ready": True, "n_folds": 1}
    for role in ("directional", "anti_sl"):
        manifest = m / role / "manifest.json"
        manifest.parent.mkdir(exist_ok=True)
        manifest.write_text(
            json.dumps({"models": [{"file": "weights.bin", "sha256": engine.sha_file(m / "weights.bin")}]})
        )
        report[role + "_manifest_sha256"] = engine.sha_file(manifest)
    (m / "report.json").write_text(json.dumps(report))
    (m / "feature_profile.json").write_text(json.dumps({"serving_ready": True, "feature_columns": ["feature"]}))
    fold = m / "folds/f"
    fold.mkdir(parents=True)
    (fold / "done.json").write_text('{"files":{}}')
    db = Database(True)
    dest = tmp_path / "dest"
    dest.mkdir()
    (dest / "config.yaml").write_text(
        "us_pipeline:\n  b_anti_sl_reference:\n    enabled: true\n    model_batch_id: old  # keep\n"
    )
    folder = tmp_path / "backup"
    monkeypatch.setattr(MySQL, "source", lambda *a, **kw: db)
    req = {
        "action": "export",
        "backup_profile": profiles.MODEL_ONLY,
        "root": str(src),
        "output": str(folder),
        "selected_model": BATCH,
        "password": PASSWORD,
    }
    result = cli.run_request(req, tmp_path / "job1")
    assert result["metadata_rows"] == 1
    assert b"private-note" not in (folder / "manifest.json").read_bytes()
    target = Database()
    monkeypatch.setattr(MySQL, "source", lambda *a, **kw: target)
    monkeypatch.setattr(inventory, "quiescent", lambda *a, **kw: [])
    return dest, folder, target


def test_model_worker_roundtrip_and_optional_activation(package, tmp_path):
    root, folder, db = package
    req = {"root": str(root), "folder": str(folder), "password": PASSWORD}
    with pytest.raises(ValueError, match="modèle seul"):
        engine.verify(folder, PASSWORD)
    with pytest.raises(ValueError, match="Prévisualiser"):
        cli.run_request(dict(action="import_model", **req), tmp_path / "j0")
    plan = cli.run_request(dict(action="plan_model", **req), tmp_path / "j1")
    assert plan["insert"] and plan["install"] and not plan["activate"]
    assert not (root / "artifacts").exists()
    assert db.db.execute("SELECT COUNT(*) FROM alpha_trade.model_training_batch").fetchone()[0] == 1
    cli.run_request(dict(action="import_model", approved_plan=plan["fingerprint"], **req), tmp_path / "j2")
    path = root / "artifacts/models" / BATCH / "oracle_path"
    assert (path / "weights.bin").read_bytes() == b"test-model"
    assert not (path / "chunks").exists() and not (root / "app.py").exists()
    assert "old  # keep" in (root / "config.yaml").read_text()
    assert [
        tuple(r)
        for r in db.db.execute(
            "SELECT benchmark_instrument_id,comment FROM alpha_trade.model_training_batch ORDER BY rowid"
        )
    ] == [(None, "untouched"), (99, "private-note")]
    plan = model_only.transfer(root, folder, PASSWORD, db, activate=True)
    assert not plan["insert"] and not plan["install"]
    model_only.transfer(root, folder, PASSWORD, db, activate=True, approved_plan=plan["fingerprint"])
    assert BATCH + "  # keep" in (root / "config.yaml").read_text()
    (path / "weights.bin").write_bytes(b"other")
    with pytest.raises(ValueError, match="différent"):
        model_only.transfer(root, folder, PASSWORD, db)


def test_failed_commit_rolls_back_both_and_conflicting_row_refused(package):
    root, folder, db = package
    plan = model_only.transfer(root, folder, PASSWORD, db)
    db.fail = True
    with pytest.raises(RuntimeError, match="commit failed"):
        model_only.transfer(root, folder, PASSWORD, db, approved_plan=plan["fingerprint"])
    assert not (root / "artifacts/models" / BATCH).exists()
    assert db.db.execute("SELECT COUNT(*) FROM alpha_trade.model_training_batch").fetchone()[0] == 1
    db.db.execute(
        "INSERT INTO alpha_trade.model_training_batch VALUES (?,'completed','US_EQ',99,'different')", (BATCH,)
    )
    with pytest.raises(ValueError, match="fiche différente"):
        model_only.transfer(root, folder, PASSWORD, db)


def test_model_plan_checks_target_package_and_foreign_key(package):
    root, folder, db = package
    plan = model_only.transfer(root, folder, PASSWORD, db, activate=True)
    (root / "config.yaml").write_text((root / "config.yaml").read_text() + "# change")
    with pytest.raises(ValueError, match="prévisualisation"):
        model_only.transfer(root, folder, PASSWORD, db, activate=True, approved_plan=plan["fingerprint"])
    cfg = root / "config.yaml"
    cfg.write_text(cfg.read_text().replace("b_anti_sl_reference", "p2_p4"))
    with pytest.raises(ValueError, match="reclassement"):
        model_only.transfer(root, folder, PASSWORD, db, activate=True)
    db.db.execute("DELETE FROM alpha_trade.instruments")
    with pytest.raises(ValueError, match="Instrument"):
        model_only.transfer(root, folder, PASSWORD, db)
    with pytest.raises(ValueError, match="Mot de passe"):
        model_only.transfer(root, folder, PASSWORD + "!", db)
    next((folder / "model").glob("*.part*")).write_bytes(b"damaged")
    with pytest.raises(ValueError, match="empreinte"):
        model_only.transfer(root, folder, PASSWORD, db)


def test_canceled_transfer_is_not_published(tmp_path):
    model_tree(tmp_path)
    output = tmp_path / "backups" / "incomplete"
    with pytest.raises(InterruptedError):
        model_only.export(tmp_path, output, PASSWORD, Database(True), BATCH, cancel=lambda: True)
    assert json.loads((output / "progress.json").read_bytes())["status"] == "CANCELED"
    assert not (output / "manifest.json").exists()


def test_model_ui(tmp_path, monkeypatch):
    model_tree(tmp_path)
    monkeypatch.setattr(migration_runner, "PROJECT_ROOT", tmp_path)
    calls = []
    monkeypatch.setattr(migration_runner, "start_job", lambda r, **kw: calls.append(r) or str(tmp_path / "job"))
    app = AppTest.from_string(
        "from ihm.components.migration_panel import render_migration_panel\nrender_migration_panel()"
    ).run(timeout=20)
    app.selectbox(key="t56_backup_profile").select("model_only").run()
    assert not app.exception and not app.checkbox(key="t56_model_activate").value
    app.text_input(key="t56_password").set_value(PASSWORD)
    app.text_input(key="t56_password_confirm").set_value(PASSWORD)
    app.run()
    app.button(key="t56_model_export").click().run()
    assert not app.exception and calls[-1]["backup_profile"] == "model_only"
    app.text_input(key="t56_password").set_value(PASSWORD)
    app.text_input(key="t56_model_folder").set_value(str(tmp_path / "export"))
    app.run()
    app.button(key="t56_preview_model").click().run()
    assert not app.exception and calls[-1]["action"] == "plan_model"
    monkeypatch.setattr(
        migration_runner,
        "job_state",
        lambda *_: {
            "result": {"fingerprint": "preview", "batch": BATCH, "file_count": 8, "install": True, "insert": True}
        },
    )
    app.run()
    app.button(key="t56_import_model").click().run()
    assert not app.exception and calls[-1]["approved_plan"] == "preview" and not calls[-1]["activate"]
