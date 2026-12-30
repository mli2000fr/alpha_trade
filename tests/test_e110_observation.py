from datetime import date, timedelta

import pytest
from streamlit.testing.v1 import AppTest

from common.virtual_portfolios import E83, E98, VirtualPortfolios, journal
from ihm.components import e110_observation as ui
from service.paper_reset.files import plan
from service.q051_paper import e110, pilot, virtual_followups, virtual_reset

CFG = VirtualPortfolios(100000.0, ("P2-P4",), True, (*E83, *E98))


def make_day(base, n, parents, warm=0, *, partial=False):
    day = str(date(2027, 1, 1) + timedelta(days=n))
    pair = []
    for i, group in enumerate([("E87-B", "E96-C"), ("E98-B", "E105-B")]):
        inputs = {"batch": "sample", "source_sha256": "src", "selection_sha256": "selection", "capital": 100000.0}
        inputs["mode"] = "E98" if i else "E83"
        if i:
            inputs["e83_sha256"] = pair[0]["sha256"]
        books = {}
        for mode in group:
            transactions = []
            if n == 2:
                transactions = [
                    {"day": day, "symbol": "A", "qty": 3 if mode == "E105-B" else 1, "price": 100, "reason": "OPEN"}
                ]
            if n == 3 and mode == "E105-B":
                transactions = [{"day": day, "symbol": "A", "qty": 3, "price": 110, "reason": "STOP", "pnl": 29.5}]
            books[mode] = {
                "inputs": {**inputs, "mode": mode},
                "index": n,
                "day": day,
                "preparation": warm,
                "state": {"nav": 100000.0 if n != 2 else 95000.0},
                "transactions": transactions,
                "settlements": [],
            }
        data = {
            "version": 1,
            "parent": parents[i],
            "run_id": "run",
            "day": day,
            "entry": "next",
            "index": n,
            "pilot_index": n,
            "inputs": inputs,
            "books": books,
        }
        path = journal(base, group[0], CFG.capital)
        path.mkdir(exist_ok=True)
        record = pilot.publish(path / f"{day}.json", data)
        parents[i] = record["sha256"]
        pair.append(record)
        if partial:
            break
    return day, pair


@pytest.fixture
def local(tmp_path, monkeypatch):
    base = tmp_path / "q051_paper"
    base.mkdir()
    monkeypatch.setattr(e110, "signature", lambda *_: "rules")
    monkeypatch.setattr(ui, "settings", lambda: CFG)
    monkeypatch.setattr(ui.pilot_performance, "BASE", base)
    return base


def test_two_frozen_reports_and_dashboard(local):
    parents = [None, None]
    for n in range(122):
        day, _ = make_day(local, n, parents, warm=int(n == 0))
        row = e110.observe(local, local, day, CFG)
        assert row["sessions"] == max(0, n - 1)
        assert ("report" in row) == (n in (61, 121))
    rows = e110.history(local, CFG.capital)
    assert e110.observe(local, local, day, CFG) == rows[-1]
    result = rows[61]["report"]["results"]["E105-B"]
    assert result["fees"] == pytest.approx(0.504)
    assert result["dd_pct"] == pytest.approx(-5)
    assert result["different_qty"] == 1 and result["different_entries"] == 0
    assert result["top3_pct"] == 100
    assert rows[-1]["report"]["sessions"] == 120 and len(rows) == 122
    app = AppTest.from_string("from ihm.components.e110_observation import render\nrender()").run(timeout=20)
    assert not app.exception and not app.warning
    assert len(app.dataframe) == 2 and len(app.get("download_button")) == 2
    assert app.dataframe[0].value.iloc[0, 0] == "E98-B"
    folder = e110.directory(local, CFG.capital)
    assert virtual_reset.virtual_directory(folder.name)
    assert folder.relative_to(local.parent) in plan(local.parent, set(), True)[0]
    assert folder.relative_to(local.parent) not in plan(local.parent, set(), False)[0]


def test_gaps_preserve_actual_fills_without_counting_missing_close(local, monkeypatch):
    parents = [None, None]
    day, _ = make_day(local, 1, parents)
    first = e110.observe(local, local, day, CFG)
    assert e110.observe(local, local, day, CFG) == first
    day, _ = make_day(local, 2, parents, partial=True)
    with pytest.raises(FileNotFoundError):
        e110.observe(local, local, day, CFG)
    day, _ = make_day(local, 3, parents)
    current = e110.observe(local, local, day, CFG)
    assert current["sessions"] == 1
    summary = e110.report([first, current])
    assert summary["unpublished"] == 1
    assert summary["results"]["E87-B"]["different_entries"] == 1
    monkeypatch.setattr(e110, "signature", lambda *_: "changed")
    day, _ = make_day(local, 4, parents)
    with pytest.raises(ValueError, match="suspendu"):
        e110.observe(local, local, day, CFG)
    assert len(e110.history(local, CFG.capital)) == 2


def test_step10_hook_and_isolation(local, monkeypatch):
    day, pair = make_day(local, 0, [None, None], warm=20)
    monkeypatch.setattr(virtual_followups, "settings", lambda: CFG)
    monkeypatch.setattr(virtual_followups, "publish", lambda engine, folder, root, mode: pair[int(mode in E98)])
    virtual_followups.observe(None, local / "run", local)
    assert e110.history(local, CFG.capital)[0]["remaining"] == 20

    def error(*args):
        raise ValueError("unavailable")

    monkeypatch.setattr(e110, "observe", error)
    virtual_followups.observe(None, local / "run", local)
    assert e110.history(local, CFG.capital)[0]["day"] == day
    pair[1]["data"]["inputs"]["e83_sha256"] = "wrong"
    with pytest.raises(ValueError, match="sélection"):
        e110.build(local, *pair, None, 100000, "rules")
