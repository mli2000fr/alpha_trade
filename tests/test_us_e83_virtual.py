from contextlib import nullcontext
from datetime import date, timedelta
from hashlib import sha256
from types import SimpleNamespace

import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

from common.virtual_portfolios import E83, E98, journal, settings
from ihm.services import pilot_performance as performance
from service.paper_reset.files import plan
from service.q051_paper import e74, e80, e83, e98, pilot, virtual_p2
from service.q051_paper import virtual_followups as live


def test_settings_and_quarantine(tmp_path):
    with pytest.raises(ValueError, match="e83_enabled"):
        settings({"us_pipeline": {"virtual_portfolios": {"e83_enabled": 1}}})
    assert not settings({}).followups
    paths = {journal(tmp_path / "q051_paper", mode, 100000) for mode in E83}
    assert len(paths) == 1
    path = paths.pop()
    path.mkdir(parents=True)
    assert path.relative_to(tmp_path) in plan(tmp_path, set(), True)[0]
    assert path.relative_to(tmp_path) not in plan(tmp_path, set(), False)[0]
    pair = journal(tmp_path / "q051_paper", "E98-B", 100000)
    assert pair == journal(tmp_path / "q051_paper", "E105-B", 100000) and pair != path
    pair.mkdir()
    assert pair.relative_to(tmp_path) in plan(tmp_path, set(), True)[0]
    assert pair.relative_to(tmp_path) not in plan(tmp_path, set(), False)[0]


def test_archive_ui():
    app = AppTest.from_string(
        "from ihm.components.e74_comparison import render\nrender(include_e80=True,include_e83=True)"
    ).run(timeout=30)
    assert not app.exception and not app.warning
    assert set(E83.values()) <= set(app.multiselect[0].value)
    df = app.dataframe[0].value
    assert len(df) == 12 and df["Capital final ($)"].tolist()[-6:] == [
        128372.10,
        157800.42,
        111775.38,
        114058.88,
        119291.60,
        133053.52,
    ]
    assert set(E98.values()) <= set(app.multiselect[0].value)
    assert df["Solde initial ($)"].iloc[-1] == 100000 and df["Solde initial ($)"].iloc[-5] != 100000
    assert any("178 séances" in c.value for c in app.caption)
    app.multiselect[0].set_value([E83["E83-A"], E83["E83-D"]]).run()
    assert any("198 séances" in c.value for c in app.caption)
    assert E83["E87-B"] not in app.multiselect[0].value


def test_publication_and_page(tmp_path, monkeypatch):
    cfg = settings(
        {"us_pipeline": {"virtual_portfolios": {"p2_p4_enabled": True, "e83_enabled": True, "e98_enabled": True}}}
    )
    assert cfg.followups == (*E83, *E98)
    monkeypatch.setattr(live, "settings", lambda: cfg)
    monkeypatch.setattr(performance, "BASE", tmp_path)
    monkeypatch.setattr("ihm.components.pilot_performance.settings", live.settings)
    app = AppTest.from_string(
        "from ihm.components.pilot_performance import render_pilot_performance\nrender_pilot_performance()"
    ).run(timeout=30)
    assert not app.exception and all(
        any(label in note.value for note in app.info) for label in (*E83.values(), *E98.values())
    )
    (tmp_path / "protocol.json").write_bytes(b"test")
    monkeypatch.setattr(e74, "PROTOCOL", sha256(b"test").hexdigest())
    monkeypatch.setattr(pilot, "weights_file", lambda *a: "ev")
    monkeypatch.setattr(virtual_p2, "resolve_model", lambda *a: (None, "p2"))
    monkeypatch.setattr(virtual_p2, "predict", lambda x, *a, **kw: {s: {"score": 0.0} for s in x.symbol})
    monkeypatch.setattr(pilot, "rescore", lambda e, r, b, x, *a, **kw: x.assign(ev=0.1))
    monkeypatch.setattr(pilot, "SqlIntradaySource", lambda *a, **kw: lambda *b: pd.DataFrame())
    monkeypatch.setattr(pilot, "dividends", lambda *a: [])

    def bars(conn, labels, start, end):
        idx = pd.MultiIndex.from_product([pd.bdate_range(start, end), labels], names=["date", "symbol"])
        return idx.to_frame(index=False).assign(open=100.0, close=100.0, low=99.0, high=101.0)

    monkeypatch.setattr(pilot, "daily_bars", bars)
    monkeypatch.setattr(e80, "observations", lambda e, r, d, x, m: (pd.DataFrame(index=x.symbol), {}))
    monkeypatch.setattr(
        e83,
        "predict",
        lambda x: pd.DataFrame(
            {name: (x.index == f"S{i}").astype(float) for i, name in enumerate(e83.NAMES)}, index=x.index
        ),
    )
    db = SimpleNamespace(connect=lambda: nullcontext(None))
    cal = pilot.get_market_calendar("US_EQ", allow_us_weekday_fallback=False)
    grid = [s for s in cal.sessions(date(2026, 11, 2), date(2026, 12, 23)) if s.is_open]
    for i in [i for i in range(33) if i != 3]:
        day = grid[i].session_date
        folder = tmp_path / str(day)
        folder.mkdir()
        slate = pd.DataFrame(
            {
                "date": pd.Timestamp(day),
                "symbol": [f"S{j}" for j in range(179)],
                "oracle_rank": range(1, 180),
                "long_rank": range(1, 180),
                "long_probability": [0.7] + [0.4] * 178,
                "long_auc": 0.61,
                "long_auc_available_date": "2025-12-24",
                "fold_start": "2026-01-01",
                "long_model_sha256": "a",
            }
        )
        path = folder / "selection.parquet"
        slate.to_parquet(path)
        source = {
            "inputs": {"batch": e74.ACTIVE, "protocol_sha256": e74.PROTOCOL, "ev_sha256": "ev", "p2_sha256": "p2"},
            "entry": str(grid[i + 1].session_date),
        }
        receipt = (day, [], {"sha256": "day", "data": source}, sha256(path.read_bytes()).hexdigest())
        monkeypatch.setattr(live.e28, "selection", lambda *a, receipt=receipt: receipt)
        args = (db, folder, tmp_path)
        stamp = grid[i].close_at_utc + timedelta(minutes=1)
        if i == 0:
            with pytest.raises(ValueError, match="ouverture"):
                live.publish(*args, "E83-A", now=grid[i].open_at_utc)
            source["inputs"]["batch"] = "old"
            with pytest.raises(ValueError, match="E49"):
                live.publish(*args, "E83-A", now=stamp)
            source["inputs"]["batch"] = e74.ACTIVE
        record = live.publish(*args, "E83-A", now=stamp)
        assert live.publish(*args, "E83-D") == record
        assert set(record["data"]["books"]) == set(E83)
        pair = live.publish(*args, "E98-B", now=stamp)
        assert live.publish(*args, "E105-B") == pair
        assert pair["data"]["inputs"]["e83_sha256"] == record["sha256"]
        first, second = pair["data"]["books"].values()
        assert first["state"] == second["state"]
        assert first["targets"] == second["targets"]
        assert first["preparation"] == second["preparation"] == max(0, 20 - i)
        if i <= 20:
            assert first["state"]["cash"] == 100000
        if i == 20:
            assert len(first["targets"]) == 5
        if i == 25:
            assert len(second["reviews"]) == 5 and first["reviews"] == []
        a, d, b, c = [record["data"]["books"][m] for m in E83]
        assert a["index"] == d["index"] == b["index"] == i
        assert b["preparation"] == max(0, 20 - i)
        assert b["local_index"] == max(0, i - 20)
        assert c["preparation"] == b["preparation"] and c["local_index"] == b["local_index"]
        assert c["targets"] == b["targets"] and c["state"] == b["state"]
        if i >= 20:
            assert c["dispersion"]["remaining"] == max(0, 30 - i)
            assert not c["dispersion"]["alert"]
        if i == 0:
            assert len(a["targets"]) == len(d["targets"]) == 5
            assert a["state"]["nav"] == d["state"]["nav"] == 100000
            app.run(timeout=30)
            assert not app.exception and any("20 séance(s)" in note.value for note in app.info)
        if i < 20:
            assert b["state"]["nav"] == 100000 and not b["targets"]
        elif i == 20:
            assert len(b["targets"]) == 5
        elif i <= 23:
            assert len(b["state"]["held"]) == 5
        else:
            assert len(b["state"]["held"]) <= 5
    shared = performance.common_period(performance.load_e83(cfg.capital))
    assert all(len(h) == 13 for h, _ in performance.load_e98(cfg.capital).values())
    assert len(shared) == 4 and all(len(h) == 13 for h, _ in shared.values())
    app.run(timeout=30)
    assert not app.exception and not app.warning
    assert all(label in app.get("plotly_chart")[0].proto.spec for label in (*E83.values(), *E98.values()))


def test_consensus_and_review():
    guides = {
        n: {"proposals": [{"symbol": str(j), "weight": 0.2} for j in range(i, 5)]} for i, n in enumerate(e83.NAMES)
    }
    cold = {"guides": guides, "marks": [[100] * 5] * 10 + [[97, 100, 100, 100, 103]], "levels": [0] * 5}
    prices = SimpleNamespace(
        cols={str(i): i for i in range(5)},
        close=pd.DataFrame([[105, 99, 100, 100, 100]]).values,
        dates=pd.to_datetime(["2026-03-06"]),
    )
    targets, status = e98.proposals(cold, [0.2] * 5, prices)
    assert status["alert"] and [t["votes"] for t in targets] == [5, 4, 3, 2, 1]
    assert [t["weight"] for t in targets] == pytest.approx([0.2, 0.2, 0.15, 0.1, 0.1])
    book = SimpleNamespace(
        held={s: {"entry": "2026-03-02", "index": 1, "price": 100, "stop": 95} for s in ("0", "1", "2")}
    )
    log = []
    for i in range(1, 8):
        e98.protect(book, i, 0, prices, log)
    assert len(log) == 3 and [r["level"] for r in log] == [97.5, 95, 95]


def test_reduce_without_reranking():
    plans = [{"A": 0.2, "B": 0.1}, {"A": 0.2}, {"B": 0.2}, {"C": 0.1}, {"B": 0.05}]
    out = e83.combine(plans, [0.2] * 5, [4, 4, 0, 0, 0])
    assert list(out) == ["A", "B", "C"] and out["A"] == pytest.approx(0.15)
    assert out["B"] == pytest.approx(0.325 / 3)
    with pytest.raises(ValueError):
        e83.combine(plans, [0.2] * 5, [0] * 4)
