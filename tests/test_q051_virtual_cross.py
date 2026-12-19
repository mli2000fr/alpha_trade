"""Paired virtual portfolios must stay independent of the P4 PAPER book."""
import json
from datetime import UTC, date, datetime
from unittest.mock import MagicMock

import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

from common.q051_paper import PILOT_IDS, profile_scope
from common.virtual_portfolios import MIXED, journal, settings
from ihm.components import pilot_performance as ui
from ihm.services.pilot_performance import load_pilot_history
from service.q051_paper import pilot, virtual_b, virtual_p2, virtual_p3b
from service.migration.profiles import file_included


def test_p3b_model_and_guardrails(tmp_path, monkeypatch):
    from modelFactory.oracle_path.expected_value import INPUTS
    for year in (2026, 2027):
        path = virtual_p3b.ROOT / f"{year}.json"
        assert file_included(path.relative_to(virtual_p3b.ROOT.parents[2]), "any")
        if not path.exists():
            pytest.skip("Modèle de recherche absent")
        day = date(year, 12, 14)
        frame = pd.DataFrame(0., index=[3, 1, 2], columns=INPUTS)
        frame = frame.assign(symbol=list("ABC"), oracle_rank=[1, 2, 3], ev=[.1, 0, -.2], trade_date=pd.Timestamp(day))
        adjusted, audit = virtual_p3b.adjust(frame, day)
        assert 0 < audit["A"]["lost"] <= 10
        assert adjusted.ev.tolist() == pytest.approx([.1/(1+audit["A"]["lost"]), 0, -.2])
        assert frame.ev.tolist() == [.1, 0, -.2]
    monkeypatch.setattr(virtual_p3b, "ROOT", tmp_path)
    (tmp_path / "2026.json").write_text("{}")
    with pytest.raises(ValueError, match="Empreinte"):
        virtual_p3b.adjust(pd.DataFrame(), date(2026, 12, 14))
    with pytest.raises(ValueError, match="indisponible"):
        virtual_p3b.model_id(date(2028, 1, 3))


@pytest.mark.parametrize("with_p2, paper", [(False,"p4"), (True,"p4"), (True,"p2_p4")])
def test_three_sessions_with_both_combinations(tmp_path, monkeypatch, with_p2, paper):
    flags = dict(p4_enabled=paper=="p2_p4", p1_a_p3_b_enabled=True, p2_p4_enabled=True, p2_enabled=with_p2, initial_capital=4000)
    cfg = {"us_pipeline": {"virtual_portfolios": flags}}
    monkeypatch.setattr(virtual_b, "load_config", lambda: cfg)
    monkeypatch.setattr(ui, "settings", lambda: settings(cfg))
    monkeypatch.setattr(ui, "load_virtual_history", lambda mode, capital: load_pilot_history(journal(tmp_path, mode, capital)))
    (tmp_path/"protocol.json").write_text("{}")

    def bars(conn, names, start, end):
        return pd.DataFrame([dict(date=d, symbol=s, open=100., high=101.,
                                   close=101. if d==pd.Timestamp("2026-12-03") else 100.,
                                   low=94. if s=="A" and d.day==8 else 99.)
                             for d in pd.bdate_range(start, end) for s in names])

    monkeypatch.setattr(pilot, "daily_bars", bars)
    monkeypatch.setattr(pilot, "SqlIntradaySource", lambda *a, **k: lambda *x: pd.DataFrame())
    monkeypatch.setattr(pilot, "dividends", lambda *a: [])
    monkeypatch.setattr(pilot, "weights_file", lambda *a: "ev")
    monkeypatch.setattr(pilot, "rescore", lambda e,r,b,c,*a,**kw: c.assign(ev=10-c["rank"], inputs=kw.get("return_inputs")))
    monkeypatch.setattr(virtual_p2, "predict", lambda frame, *a, **kw: {s: {"score": 1.} for s in frame.symbol})

    def penalty(frame, day):
        assert frame.inputs.all()
        audit = {s:dict(raw_ev=v, adjusted_ev=v/10 if s=="B" else v, lost=9 if s=="B" else 0)
                 for s,v in zip(frame.symbol, frame.ev)}
        return frame.assign(ev=frame.symbol.map({s:x["adjusted_ev"] for s,x in audit.items()})), audit

    monkeypatch.setattr(virtual_p3b, "adjust", penalty)
    prepare = pilot.prepare
    monkeypatch.setattr(pilot, "prepare", lambda *a,**k: prepare(
        *a, now=datetime(2026, 12, a[5].day, 23, tzinfo=UTC), **k))
    monkeypatch.setattr(virtual_p2, "paper_model", lambda root,batch,day: virtual_p2.resolve_model(root,day))
    with profile_scope(PILOT_IDS[paper]):
        for d in [7, 8, 9]:
            day = date(2026, 12, d)
            names = list("ABCDEF" if d == 7 else "F")
            slate = pd.DataFrame(dict(symbol=names, rank=range(1,len(names)+1),
                                 oracle_rank=list(range(1,7)) if d==7 else [7],
                                 long_probability=.8 if d==7 else .6, selected=True, date=day,
                                 fold_start="2026-01-02", long_model_sha256="a"*64))
            args = (MagicMock(), tmp_path/"q051-test", slate, tmp_path, "batch", day)
            main = pilot.prepare(*args)
            virtual_b.observe(*args, names, signals=main)
            file = f"{day}.json"
            source = pilot.read_record(tmp_path/"p3b-signals-v1"/file)
            one = pilot.read_record(journal(tmp_path, "P1-A-P3B", 4000)/file)
            two = pilot.read_record(journal(tmp_path, "P2-P4", 4000)/file)
            mixed = pilot.read_record(journal(tmp_path, MIXED, 4000)/file)
            assert mixed["data"]["targets"] == two["data"]["targets"]
            assert len(mixed["data"]["state"]["mixed"]["closes"]) == d-6
            assert "mixed" not in two["data"]["state"]
            with pytest.raises(ValueError, match="réservé"):
                pilot.apply(slate, mixed, "P2-P4")
            assert one["data"]["inputs"]["source_sha256"] == source["sha256"]
            assert two["data"]["inputs"]["source_sha256"] == pilot.read_record(tmp_path/"p2-signals-v1"/file)["sha256"]
            with pytest.raises(ValueError, match="réservé"):
                pilot.apply(slate, source, "P4")
            with pytest.raises(ValueError, match="incompatible"):
                pilot.prepare(*args, signals=source, simulation="P2-P4")
            virtual_b.observe(*args, names, signals=main)
            main_dir = pilot.PAPER_P2_JOURNAL if paper=="p2_p4" else "pilot-v1"
            assert main == pilot.read_record(tmp_path/main_dir/file)
            if paper=="p2_p4":
                report = dict(pilot_sha256=main["sha256"], protocol_sha256=main["data"]["inputs"]["protocol_sha256"],
                              p2_sha256=virtual_p2.model_id(day), batch_id="batch", trade_date=str(day), selected=[])
                selected = pilot.apply(slate, main, "P2-P4")
                weights = pilot.validate(args[1], report, selected)
                assert weights == {t["symbol"]:t["weight"] for t in two["data"]["targets"]}
                with pytest.raises(ValueError, match="réservé"):
                    pilot.apply(slate, two, "P2-P4")
                with pytest.raises(ValueError, match="Modèle P2"):
                    pilot.validate(args[1],dict(report,p2_sha256="b"*64),selected)
                regular = pilot.read_record(journal(tmp_path, "P4", 4000)/file)
                assert "p2_sha256" not in regular["data"]["inputs"]
                if d == 8:
                    assert weights["F"] == pytest.approx(regular["data"]["targets"][0]["weight"]*1.2)
                    altered=json.loads(json.dumps(main))
                    altered["data"]["targets"][0]["coeff"]["P2"] = .75
                    with pytest.raises(ValueError, match="Coefficient P2"):
                        pilot.apply(slate,altered,"P2-P4")
            assert one == pilot.read_record(journal(tmp_path, "P1-A-P3B", 4000)/file)
            assert two == pilot.read_record(journal(tmp_path, "P2-P4", 4000)/file)
            if d == 7:
                assert one["data"]["ranking"][-1] == "B"
                assert main["data"]["ranking"][-1] == two["data"]["ranking"][-1] == "F"
            if d == 8:
                target, = two["data"]["targets"]
                assert target["symbol"]=="F" and target["p4_factor"]==.5
                assert target["coefficient"] == pytest.approx(.75 * 1.2 * .5)
            if d == 9:
                assert two["data"]["state"]["held"]["F"]["qty"] == 3
                if with_p2:
                    # The stop on A reduced both the pilot's available weight and follower NAV.
                    prior = pilot.read_record(journal(tmp_path, "P2", 4000)/"2026-12-08.json")["data"]
                    expected = int(prior["state"]["nav"] * prior["targets"][0]["weight"] / 100.)
                    assert expected == 6
                    assert pilot.read_record(journal(tmp_path,"P2",4000)/file)["data"]["state"]["held"]["F"]["qty"] == expected
                else:
                    assert not journal(tmp_path,"P2",4000).exists()
    app = AppTest.from_string(
        "from ihm.components.pilot_performance import render_pilot_performance\nrender_pilot_performance()"
    ).run(timeout=30)
    assert not app.exception
    traces = json.loads(app.get("plotly_chart")[0].proto.spec)["data"]
    assert [t["name"] for t in traces][-6:] == [ui.P1A_P3B]*2 + [ui.P2_P4]*2 + [ui.MIXED_LABEL]*2
    assert len(app.get("download_button")) == len(settings(cfg).enabled)
    flags.update(p2_p4_mixed_enabled=False)
    assert MIXED not in settings(cfg).enabled and "P2-P4" in settings(cfg).enabled


def test_mixed_signal_round_trip_and_lot_accounting():
    import numpy as np

    book = pilot.restore(simulation=MIXED, capital=10000)
    def settle(i, price, targets):
        book.settle(date(2026, 12, 1+i), i, {"A":price}, {"A":np.full((1,3),price)}, 1, [], targets)

    settle(0, 100., {"A":.15})
    book.mixed.closes = [[10000., 100.]]*10
    book.mixed.stops = [True]*6 + [False]*4
    settle(1, 98., {})
    book.mixed.observe(book, 105., {"A":98.})
    assert book.mixed.factor == .75 and book.mixed.pending == {"A":-7}
    book = pilot.restore(json.loads(json.dumps(pilot.snapshot(book))), simulation=MIXED, capital=10000)
    settle(2, 97., {})
    assert book.held["A"]["qty"] == 8 and book.held["A"]["stop"] == 95.
    book.mixed.observe(book, 106., {"A":97.})
    settle(3, 98., {})
    assert book.held["A"]["qty"] == 8
    book.mixed.observe(book, 100., {"A":98.})
    settle(4, 99., {})
    assert book.held["A"]["qty"] == 15 and book.mixed.factor == 1.
    settle(10, 101., {})
    assert [o["reason"] for o in book.orders] == ["MIXED_TRIM","MIXED_RESTORE","HORIZON_OPEN"]
    assert book.closed == 1 and book.orders[-1]["pnl"] == pytest.approx(book.nav-10000)
    assert book.nav == pytest.approx(10001 - .0008*(1500+679+693+1515))


def test_mixed_boundary_and_gap_priority():
    import numpy as np

    book = pilot.restore(simulation=MIXED, capital=10000)
    book.settle(date(2026,12,1),0,{"A":100.},{"A":np.full((1,3),100.)},1,[],{"A":.15})
    book.mixed.closes = [[10000., 100.]]*10
    book.mixed.stops = [True]*6 + [False]*3
    book.nav = 9900.
    book.mixed.observe(book, 104., {"A":99.})
    assert not book.mixed.active
    book.mixed.stops.append(False)
    book.mixed.observe(book, 104., {"A":99.})
    assert book.mixed.pending == {"A":-7}
    book.settle(date(2026,12,2),1,{"A":94.},{"A":np.full((1,3),94.)},1,[],{})
    assert book.orders[-1]["reason"] == "STOP_GAP" and len(book.orders) == 2
    assert not book.mixed.pending and not book.held
    with pytest.raises(ValueError,match="SPY"):
        book.mixed.observe(book, float("nan"), {})

