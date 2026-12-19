"""Only in-memory test tables, isolated files and mocked GET responses."""

import hashlib
import json
from datetime import datetime
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest
from sqlalchemy import create_engine, text

from service.paper_reset import files, guard, storage
from service.paper_reset import operation as op


@pytest.fixture
def isolated(tmp_path, monkeypatch):
    root = tmp_path / "artifacts"
    root.mkdir()
    for module in (op, guard):
        monkeypatch.setattr(module, "ROOT", root)
        monkeypatch.setattr(module, "MARKER", root / ".reset")
        monkeypatch.setattr(module, "EPOCH", root / ".epoch")
    cfg = {
        "enabled": True,
        "confirmation_code": "8765",
        "account_ids": list(guard.ACCOUNTS),
        "backup_before_reset": True,
        "reset_virtual_pilot": True,
    }
    monkeypatch.setattr(op, "load_config", lambda: {"us_pipeline": {"paper_account_reset": cfg}})
    monkeypatch.setattr(op, "get_sqlalchemy_engine", MagicMock(side_effect=AssertionError("no DB")))
    monkeypatch.setattr(
        op, "_registry", lambda: SimpleNamespace(resolve=lambda a: SimpleNamespace(api_key=a, secret_key=a))
    )
    return cfg


@pytest.mark.parametrize("code,confirmed", [("1234", True), ("8765", False), ("", True)])
def test_bad_confirmation_is_side_effect_free(isolated, code, confirmed):
    with pytest.raises(op.Blocked):
        op.reset(code, confirmed=confirmed, reset_virtual=True, progress=None)
    op.get_sqlalchemy_engine.assert_not_called()
    assert not list(op.ROOT.iterdir())


@pytest.mark.parametrize("change", [{"account_ids": ["default"]}, {"enabled": False}, {"backup_before_reset": False}])
def test_config_refusal(isolated, change):
    isolated.update(change)
    with pytest.raises(op.Blocked):
        op.config()


@pytest.mark.parametrize("scenario", ["position", "order", "duplicate", "error", "flat"])
@pytest.mark.parametrize("ignore_open", [False, True])
def test_read_only_preflight(isolated, monkeypatch, scenario, ignore_open):
    from common import verified_http

    requests = []

    def session():
        client = MagicMock()
        client.__enter__.return_value = client
        client.headers = {}

        def get(url, **kwargs):
            requests.append(url)
            assert url.startswith("https://paper-api.alpaca.markets/v2/")
            assert kwargs["allow_redirects"] is False
            account = client.headers["APCA-API-KEY-ID"]
            if scenario == "error":
                raise OSError()
            data = []
            if url.endswith("account"):
                data = {"id": "dup" if scenario == "duplicate" else account}
            if scenario == "position" and url.endswith("positions"):
                data = [{}]
            if scenario == "order" and "status=open" in url:
                data = [{}]
            return SimpleNamespace(status_code=200, json=lambda: data)

        client.get = get
        return client

    monkeypatch.setattr(verified_http, "verified_session", session)
    if scenario == "flat" or (ignore_open and scenario in {"position", "order"}):
        assert len(op.broker_state(ignore_open_positions_orders=ignore_open)) == 3
        assert len(requests) == (6 if ignore_open else 12)
    else:
        with pytest.raises(op.Blocked):
            op.broker_state(ignore_open_positions_orders=ignore_open)


def test_retired_account_and_old_selection(isolated):
    guard.EPOCH.write_text(
        json.dumps({"cutoff": "2026-12-13T21:00:00+00:00", "retired": [hashlib.sha256(b"old").hexdigest()]})
    )
    with pytest.raises(ValueError):
        guard.check_identity("default", lambda: {"id": "old"})
    guard.check_identity("default", lambda: {"id": "new"})
    with pytest.raises(ValueError):
        guard.check_selection("default", datetime(2026, 12, 13, 20))
    guard.check_selection("default", datetime(2026, 12, 13, 22))
    guard.MARKER.touch()
    with pytest.raises(RuntimeError):
        guard.check_available("test1")
    guard.check_available("other")


def test_mixed_files_and_rollback(isolated, tmp_path):
    root = op.ROOT
    paths = [
        "q051_paper/q051-" + "a" * 32 + "/risk.json",
        "q051_paper/pilot-v1/day.json",
        "q051_paper/pilot-p2-p4-v1/day.json",
        "q051_paper/p1-b-virtual-v1-400000c/day.json",
        "q051_paper/p2-signals-v1/day.json",
        "q051_paper/p2-virtual-v1/day.json",
        "q051_paper/p4-virtual-v1-400000c/day.json",
        "q051_paper/p3b-signals-v1/day.json",
        "q051_paper/p1-a-p3b-virtual-v1/day.json",
        "q051_paper/p2-p4-virtual-v1-400000c/day.json",
        "q051_paper/p2-p4-mixed-virtual-v1-400000c/day.json",
        "daily_reconciliation/reco_1_default.json",
        "protection_states/run.json",
        "risk_decision_audit/2026-11-17_run.json",
        "daily_reconciliation/reco_1_live.json",
        "protection_states/other.json",
        "models/file.json",
    ]
    for name in paths:
        (root / name).parent.mkdir(exist_ok=True, parents=True)
        (root / name).write_text("ok")
    planned, _ = files.plan(root, {"run"}, False)
    assert len(planned) == 4
    planned, _ = files.plan(root, {"run"}, True)
    assert len(planned) == 14
    index = root / "ihm_pipeline_runs/history_index.json"
    index.parent.mkdir()
    entries = {
        "x": {"step_key": "risk_management", "account_id": "test1"},
        "y": {"step_key": "ml_train", "account_id": "test1"},
        "z": {"step_key": "execution", "account_id": "test2", "command": ["live"]},
    }
    files.write_json(index, entries)
    q = files.Quarantine(root, tmp_path / "backup")
    q.dest.mkdir()
    q.archive(planned, set())
    assert set(json.loads(index.read_bytes())) == {"y", "z"}
    assert all(not (root / name).exists() for name in paths[:14])
    assert all((root / name).exists() for name in paths[14:])
    q.rollback()
    assert json.loads(index.read_bytes()) == entries and all((root / name).exists() for name in paths)
    with pytest.raises(op.Blocked):
        files.checked(root, root / ".." / "outside")


def test_watch_adoption_and_other_scopes():
    engine = create_engine("sqlite://")
    with engine.begin() as c:
        for t in storage.QUERIES:
            c.exec_driver_sql(
                f"CREATE TABLE {t} (account_id,broker_mode,exec_run_id,step_key,batch_name,run_kind,net_qty,watcher_name)"
            )
        for account, mode, run in [("default", "paper", "base"), ("other", "live", "live")]:
            c.execute(
                text("INSERT INTO execution_runs (account_id,broker_mode,exec_run_id) VALUES (:a,:m,:r)"),
                {"a": account, "m": mode, "r": run},
            )
        c.exec_driver_sql("INSERT INTO execution_broker_orders (account_id,exec_run_id) VALUES ('test1','adopt')")
        c.exec_driver_sql("INSERT INTO execution_events (exec_run_id) VALUES ('adopt'),('base'),('live')")
        c.exec_driver_sql(
            "INSERT INTO run_summaries (account_id,step_key) VALUES ('test2','risk_management'),('test2','ml_train')"
        )
        c.exec_driver_sql("INSERT INTO pit_collection_runs (batch_name) VALUES ('us_pipeline'),('cn_daily')")
        rows = storage.counts(c)
        assert rows["execution_events"] == 2
        storage.purge(c, rows, lambda *a: None)
        assert c.scalar(text("SELECT exec_run_id FROM execution_events")) == "live"
        assert c.scalar(text("SELECT step_key FROM run_summaries")) == "ml_train"
        assert c.scalar(text("SELECT batch_name FROM pit_collection_runs")) == "cn_daily"


@pytest.mark.parametrize("fail", [True, False])
def test_transaction_rollback_and_success(isolated, tmp_path, monkeypatch, fail):
    engine = create_engine("sqlite://")
    dest = tmp_path / "backup"
    dest.mkdir()
    file = op.ROOT / "q051_paper" / "pilot-v1" / "test.json"
    file.parent.mkdir(parents=True)
    file.write_text("inventory")
    with engine.begin() as conn:
        conn.exec_driver_sql("CREATE TABLE positions(id INTEGER)")
        conn.exec_driver_sql("INSERT INTO positions VALUES (1)")
    monkeypatch.setattr(storage, "validate_scope", lambda c: None)
    monkeypatch.setattr(storage, "verify_leases", lambda c, t: None)
    monkeypatch.setattr(storage, "file_ids", lambda c: set())
    monkeypatch.setattr(storage, "backup", lambda *a: {"positions": 1})

    def purge(c, *args):
        c.exec_driver_sql("DELETE FROM positions")

    monkeypatch.setattr(storage, "purge", purge)
    monkeypatch.setattr(op, "broker_state", lambda **kw: {} if fail else {"default": ("hash", True)})

    def run():
        return op._transaction(engine, dest, {"default": ("hash", True)}, True, lambda *a: None)

    if fail:
        with pytest.raises(op.Blocked):
            run()
    else:
        assert run()["replace"] == ["default"]
    with engine.connect() as conn:
        assert conn.scalar(text("SELECT COUNT(*) FROM positions")) == int(fail)
    assert file.exists() == fail
    assert guard.EPOCH.exists() != fail
    assert json.loads((dest / "manifest.json").read_bytes())["status"] == ("ROLLED_BACK" if fail else "COMPLETED")


def test_dialog(isolated, monkeypatch):
    from streamlit.testing.v1 import AppTest

    report = dict.fromkeys(storage.QUERIES, 0)
    report.update(open_positions=7, execution_broker_orders=2302)
    monkeypatch.setattr(op, "preview", lambda: (report, True))
    app = AppTest.from_string("from ihm.pages.batches import _paper_reset_preview\n_paper_reset_preview()").run(
        timeout=25
    )
    assert not app.exception and len(app.metric) == 6 and app.metric[0].value == "2 302"
    assert app.text_input[0].value == ""
    app.checkbox[-1].check()
    app.text_input[0].set_value("bad")
    next(b for b in app.button if "définitivement" in b.label).click().run(timeout=20)
    assert not app.exception and any("code incorrect" in x.value for x in app.error)
    op.get_sqlalchemy_engine.assert_not_called()


def test_streamed_backup(tmp_path, monkeypatch):
    import gzip

    import pymysql

    raw = pymysql.connect(defer_connect=True, charset="utf8mb4")
    raw.server_status = 0
    conn = MagicMock()
    conn.connection.driver_connection = raw
    conn.scalar.return_value = ""
    rows = conn.execute.return_value.__enter__.return_value
    rows.keys.return_value = ("id", "details")
    rows.__iter__.return_value = [(1, "l'ordre coté"), (2, None)]
    monkeypatch.setattr(storage, "QUERIES", {"execution_events": "1=1"})
    assert storage.backup(conn, tmp_path, lambda *a: None) == {"execution_events": 2}
    with gzip.open(tmp_path / "execution_events.sql.gz", "rt", encoding="utf-8") as dump:
        sql = dump.read()
    assert sql.count("INSERT INTO") == 2 and "NULL" in sql and "coté" in sql
    assert "FOR UPDATE" in str(conn.execute.call_args.args[0])


def test_exclusive_release_on_conflict(monkeypatch, isolated):
    from execution_engine import db_io
    from ihm.services import pipeline_lock

    monkeypatch.setattr(op, "_idle", lambda *a, **k: None)
    monkeypatch.setattr(op, "_stop_watchers", lambda e: None)
    monkeypatch.setattr(op, "broker_state", lambda **kw: {})
    monkeypatch.setattr(pipeline_lock, "acquire_lock", lambda *a, **kw: "lock")
    release = MagicMock()
    monkeypatch.setattr(pipeline_lock, "release_lock", release)
    repo = MagicMock()
    repo.acquire_execution_lock.side_effect = [True, True, False]
    monkeypatch.setattr(db_io, "ExecutionRepository", lambda e: repo)
    with pytest.raises(op.Blocked), op._exclusive(None, "test", lambda *a: None):
        pytest.fail("No transaction when a lock is held")
    assert not guard.MARKER.exists()
    assert repo.release_execution_lock.call_count == 2
    release.assert_called_once_with("lock")


def test_reject_live_registry(monkeypatch):
    registry = SimpleNamespace(
        list_account_ids=lambda: list(guard.ACCOUNTS),
        resolve=lambda a: SimpleNamespace(mode="live" if a == "test2" else "paper"),
    )
    factory = MagicMock(return_value=registry)
    factory.get.return_value = registry
    monkeypatch.setattr(op, "AccountRegistry", factory)
    with pytest.raises(op.Blocked, match="test2"):
        op._registry()


def test_all_six_locks_required():
    conn = MagicMock()
    accounts = list(guard.ACCOUNTS)
    conn.scalars.return_value = accounts + [f"watcher:{a}" for a in accounts]
    storage.verify_leases(conn, "test")
    conn.scalars.return_value = accounts
    with pytest.raises(op.Blocked):
        storage.verify_leases(conn, "test")


def test_confirm_success_in_ui(isolated, monkeypatch):
    from streamlit.testing.v1 import AppTest

    report = dict.fromkeys(storage.QUERIES, 0)
    report["open_positions"] = 0
    monkeypatch.setattr(op, "preview", lambda: (report, True))
    reset = MagicMock(return_value={"backup": "fake-backup"})
    monkeypatch.setattr(op, "reset", reset)
    app = AppTest.from_string(
        "import streamlit as st\nfrom ihm.pages.batches import _paper_reset_preview\n"
        "if 'paper_reset_receipt' not in st.session_state: _paper_reset_preview()\n"
        "if 'paper_reset_receipt' in st.session_state: st.write(st.session_state.paper_reset_receipt['backup'])"
    ).run(timeout=25)
    app.checkbox[-1].check()
    app.checkbox[-2].check()
    app.checkbox[-3].uncheck()
    app.text_input[0].set_value("8765")
    next(b for b in app.button if "définitivement" in b.label).click().run(timeout=25)
    assert not app.exception
    reset.assert_called_once()
    assert not reset.call_args.kwargs["reset_virtual"]
    assert reset.call_args.kwargs["ignore_open_positions_orders"] is True
    assert app.session_state["paper_reset_receipt"]["backup"] == "fake-backup"
