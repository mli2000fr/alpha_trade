from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from common.virtual_portfolios import MODES, TRACKED, journal, pair_directory, settings
from service.q051_paper import virtual_reset as vr


@pytest.fixture
def local(tmp_path, monkeypatch):
    cfg = tmp_path / "config.yaml"
    cfg.write_bytes(
        b"other: 100000\r\nus_pipeline:\r\n  virtual_portfolios:\r\n    initial_capital: 100000  # USD\r\n    t3_enabled: true\r\n"
    )
    # Keep the staging path below MAX_PATH on Windows sandbox installations.
    base = tmp_path / "a" / "q"
    monkeypatch.setenv("ALPHA_TRADE_CONFIG_PATH", str(cfg))
    monkeypatch.setattr(vr, "BASE", base)
    monkeypatch.setattr("ihm.services.pilot_performance.BASE", base)
    monkeypatch.setattr("service.paper_reset.guard.MARKER", tmp_path / "paper.guard")
    base.mkdir(parents=True)
    return cfg, base


def record(p):
    p.mkdir(exist_ok=True)
    f = p / "2026-12-29.json"
    f.write_bytes(b"test")
    return f


@pytest.mark.parametrize("amount", [100000, 12000.23, 1000, 1e9])
def test_reset_all_capitals(local, amount):
    cfg, base = local
    old = cfg.read_bytes()
    names = {journal(base, m, c).name for m in (*MODES.values(), *TRACKED) for c in (100000, 1234.56)}
    names.update({pair_directory(4000), pair_directory(100000), "e42-risk-v1-123456c", *vr.SOURCES})
    for n in names:
        record(base / n)
    keep = [
        record(base / n) for n in ("pilot-p2-p4-v1", "pilot-v1", "q051-" + "a" * 32, "e98-virtual-v1-copy", "model")
    ]
    view = vr.preview()
    assert view.files == len(names)
    assert vr.reset(amount, confirmed=True, expected=view) == len(names)
    assert settings().capital == amount and settings().enabled == ("T3",)
    assert cfg.read_bytes() == old.replace(b"100000  #", f"{amount:.2f}  #".encode())
    assert {p.parent for p in keep} == set(base.iterdir())
    assert all(f.read_bytes() == b"test" for f in keep)
    assert vr.preview().files == 0


@pytest.mark.parametrize("amount", [0, True, None, 1e10, 999.99, 1234.567, float("nan"), float("inf")])
def test_bad_capital(local, amount):
    f = record(local[1] / "e98-virtual-v1")
    with pytest.raises(ValueError):
        vr.reset(amount, confirmed=True, expected=vr.preview())
    assert f.exists()


def test_stale_confirmation_and_lock(local):
    cfg, base = local
    f = record(base / "b-witness-v1")
    view = vr.preview()
    with pytest.raises(ValueError):
        vr.reset(2000, confirmed=False, expected=view)
    with vr.publication(base) as publishing:
        assert publishing
        with pytest.raises(RuntimeError):
            vr.reset(2000, confirmed=True, expected=view)
    record(base / "e83-virtual-v1")
    with pytest.raises(ValueError):
        vr.reset(2000, confirmed=True, expected=view)
    (cfg.parent / "paper.guard").touch()
    with pytest.raises(RuntimeError):
        vr.reset(2000, confirmed=True, expected=vr.preview())
    assert f.exists() and settings().capital == 100000


def test_unknown_file_and_rollback(local, monkeypatch):
    cfg, base = local
    f = record(base / "b-witness-v1")
    other = f.with_name("keep.txt")
    other.touch()
    with pytest.raises(ValueError):
        vr.preview()
    other.unlink()
    old = Path.replace

    def fail(self, target):
        if target == cfg:
            raise PermissionError
        return old(self, target)

    monkeypatch.setattr(Path, "replace", fail)
    with pytest.raises(PermissionError):
        vr.reset(3000, confirmed=True, expected=vr.preview())
    assert f.read_bytes() == b"test" and settings().capital == 100000
    assert not (base / vr.STAGING).exists()


def test_incomplete_reset_blocks_only_virtual_writes(local):
    _, base = local
    (base / vr.STAGING).mkdir()
    with pytest.raises(RuntimeError, match="incomplète"):
        vr.preview()
    with vr.publication(base) as publishing:
        assert not publishing


def test_reset_ui(local):
    cfg, base = local
    f = record(base / "e98-virtual-v1")
    app = AppTest.from_string("from ihm.pages.virtual_portfolios import render\nrender()").run(timeout=25)
    assert not app.exception and app.button[0].disabled and f.exists()
    app.number_input[0].set_value(23500.25).run()
    app.checkbox[0].check().run()
    assert not app.button[0].disabled and f.exists()
    app.number_input[0].set_value(23600.25).run()
    assert app.button[0].disabled
    app.checkbox[0].check().run()
    app.button[0].click().run()
    assert not app.exception and app.success and not f.exists()
    assert settings().capital == 23600.25 and app.button[0].disabled
    assert "23 600,25" in app.success[0].value
