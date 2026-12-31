from datetime import date

import pytest
from streamlit.testing.v1 import AppTest

from ihm.components import pilot_performance as ui
from ihm.services.pilot_performance import common_period, load_pilot_history
from service.q051_paper.pilot import publish


def save(folder, day, index, nav, parent=None):
    target = dict(symbol='XYZ', weight=.2, coeff={'T3':1.,'P1-A':.75,'P1-B':.75})
    held = {'ABC': dict(qty=200.,price=100.,stop=95.,entry='2026-12-08')} if index else {}
    data = dict(day=day, entry='2026-12-11', index=index, version=1, parent=parent,
                state=dict(nav=nav,cash=nav-len(held)*20000,held=held), targets=[target])
    return publish(folder / (day+'.json'), data)['sha256']


def test_history_and_breaks(tmp_path):
    parent = save(tmp_path, '2026-12-07', 0, 100000.)
    parent = save(tmp_path, '2026-12-08', 1, 110000., parent)
    save(tmp_path, '2026-12-10', 3, 99000., parent)
    frame, latest = load_pilot_history(tmp_path)
    assert frame.return_pct.tolist() == pytest.approx([0,10,-1])
    assert frame.dd_pct.tolist() == pytest.approx([0,0,-10])
    assert frame.positions.tolist() == [0,1,1]
    assert latest['day']=='2026-12-10'
    fig = ui.build_pilot_figure(frame,dollars=True)
    assert list(fig.data[0].y) == [100000,110000,None,99000]
    assert fig.data[1].y[2] is None
    assert fig.data[1].y[-1] == pytest.approx(-10)
    (tmp_path/'2026-12-08.json').unlink()
    with pytest.raises(ValueError,match='2026-12-10'):
        load_pilot_history(tmp_path)


def test_common_period_rebases_at_newest_start_and_uses_last_shared_state(tmp_path):
    books = {}
    for mode, dates in {
        "T3": [(7, 100000), (8, 90000), (9, 130000), (10, 99000), (11, 70000)],
        "B": [(8, 100000), (10, 95000)],
    }.items():
        folder = tmp_path / mode
        folder.mkdir()
        parent = None
        for day, nav in dates:
            parent = save(folder, f"2026-12-{day:02}", day - dates[0][0], nav, parent)
        books[mode] = load_pilot_history(folder)
    original = books["T3"][0]
    original.attrs["transactions"] = [{"day": f"2026-12-{d:02}"} for d in (8, 10, 11)]
    aligned = common_period(books)
    for frame, latest in aligned.values():
        assert frame.day.tolist() == [date(2026, 12, 8), date(2026, 12, 10)]
        assert frame["index"].tolist() == [0, 2]
        assert latest["day"] == "2026-12-10" and latest["state"]["nav"] == frame.nav.iloc[-1]
    t3, b = aligned["T3"][0], aligned["B"][0]
    assert t3.nav.tolist() == [90000, 99000]
    assert t3.return_pct.tolist() == pytest.approx([0, 10])
    assert t3.dd_pct.tolist() == [0, 0]
    assert b.dd_pct.tolist() == pytest.approx([0, -5])
    assert t3.attrs["transactions"] == [{"day": "2026-12-10"}]
    assert len(original) == 5 and len(original.attrs["transactions"]) == 3
    assert common_period({"T3": (original.iloc[:1], None), "B": books["B"]}) == {}


def test_pilot_view_is_read_only_and_handles_first_day(tmp_path, monkeypatch):
    # Keep other virtual journals on the workstation out of this single-book fixture.
    cfg = ui.settings({"us_pipeline": {"virtual_portfolios": {"t3_enabled": True}}})
    monkeypatch.setattr(ui, 'settings', lambda: cfg)
    monkeypatch.setattr(ui,'load_virtual_history',lambda mode,capital:load_pilot_history(tmp_path/'absent'))
    monkeypatch.setattr('ihm.services.pilot_performance.BASE',tmp_path)
    tmp_path = tmp_path / 'pilot-v1'
    monkeypatch.setattr(ui,'load_pilot_history',lambda:load_pilot_history(tmp_path))
    monkeypatch.setattr(ui,'load_b_history',lambda:load_pilot_history(tmp_path / 'absent'))
    app = AppTest.from_string('from ihm.pages.virtual_portfolios import render\nrender()').run(timeout=20)
    assert [h.value for h in app.header] == ["💼 Portefeuilles virtuels"]
    assert not app.exception and not app.get('plotly_chart') and 'Aucune clôture' in app.info[0].value
    assert not tmp_path.exists()
    tmp_path.mkdir()
    first = save(tmp_path, '2026-12-07', 0, 100000.)
    app.run()
    assert not app.exception and not app.warning and not app.get('plotly_chart')
    assert app.metric[-1].value=='0 / 5' and len(app.get('download_button'))==1
    save(tmp_path, '2026-12-08', 1, 99500., first)
    app.run()
    assert not app.exception and not app.warning and len(app.get('plotly_chart'))==1
    assert app.metric[1].value=='-0,50 %' and app.metric[-1].value=='1 / 5'
    app.radio[0].set_value('Capital ($)').run()
    assert not app.exception and not app.warning and 'Capital ($)' in app.get('plotly_chart')[0].proto.spec
    assert app.dataframe[0].value.iloc[0]['Entrée']==date(2026,12,8)
    assert app.dataframe[1].value.iloc[0]['Poids P1-A (%)']==15.
    path=tmp_path/'2026-12-08.json'
    path.write_text(path.read_text().replace('99500','99999'))
    app.run()
    assert not app.exception and not app.get('plotly_chart') and '2026-12-08' in app.warning[0].value
