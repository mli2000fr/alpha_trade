import json

import pandas as pd
import pytest
from sqlalchemy import create_engine, inspect

from backtesting import per_symbol_selection
from backtesting.winner_pilot_sql import p2_replay_scores
from modelFactory.oracle_path import p2_predictions as p2
from service.q051_paper import virtual_p2


@pytest.fixture
def sample(tmp_path, monkeypatch):
    proto = {"universe": [str(i) for i in range(120)], "expected_value_contract": {"version": 1}}
    (tmp_path / "protocol.json").write_text(json.dumps(proto))

    def diagnostics(frame, root):
        return frame.assign(
            long_auc=0.5,
            long_auc_available_date="2025-01-01",
            long_auc_source="calibration",
            long_auc_model_sha256="b",
            long_model_sha256="b",
        )

    monkeypatch.setattr(per_symbol_selection, "attach_calibration_auc", diagnostics)
    monkeypatch.setattr(virtual_p2, "resolve_model", lambda root, day: (None, "a" * 64))

    def forecast(g, day, *, weights):
        assert weights[1] == "a" * 64 and day.year == 2026
        x = g.set_index("symbol").signal
        out = pd.DataFrame({"early": 1 - x, "win": x, "tail": x / 2})
        out["score"] = virtual_p2.joint_score(out)
        return out.to_dict("index")

    monkeypatch.setattr(virtual_p2, "predict", forecast)
    dates = pd.to_datetime(["2026-03-02", "2026-03-03"])
    df = pd.DataFrame(
        {
            "date": dates.repeat(3),
            "symbol": ["A", "B", "C"] * 2,
            "proba_extreme": [0.91, 0.8, 0.7] * 2,
            "long_probability": [0.7, 0.6, 0.5] * 2,
            "short_probability": 0.9,
            "selected": False,
        }
    )
    features = df[["date", "symbol"]].assign(signal=[0.1, 0.9, 0.4] * 2)
    return create_engine("sqlite://"), tmp_path, proto, df, features


def test_publish_complete_days_and_replay_read_only(sample):
    engine, root, proto, df, features = sample
    slate = p2.candidates(root, df, 120).merge(features.rename(columns={"date": "trade_date"}), on=p2.KEYS)
    assert set(slate.symbol) == {"A", "B"}
    with engine.connect() as conn:
        meta = {}
        fresh = p2_replay_scores(conn, root, "x", slate, meta)
        assert meta["p2_recomputed"] == 4 and not inspect(conn).get_table_names()
    assert p2.publish(engine, root, "x", proto, df.iloc[:3], [features]) == (2, 0)
    with engine.connect() as conn:
        assert p2.read(conn, "other", df.date).empty
        mixed = p2_replay_scores(conn, root, "x", slate, meta)
        assert meta["p2_stored"] == meta["p2_recomputed"] == 2
        pd.testing.assert_frame_equal(fresh, mixed)
        assert len(p2.read(conn, "x", df.date)) == 2
    assert p2.publish(engine, root, "x", proto, df, [features]) == (4, 0)
    assert p2.publish(engine, root, "x", proto, df.iloc[:3].assign(long_probability=0.5), []) == (0, 0)
    with engine.connect() as conn:
        rows = p2.read(conn, "x", df.date)
        assert rows.trade_date.eq(df.date.max()).all() and len(rows) == 2
        assert rows.set_index("symbol").p2_score.to_dict() == {"A": -1.0, "B": 1.0}
    assert not df.selected.any()


def test_refuse_stale_scores_and_partial_dates(sample):
    engine, root, proto, df, features = sample
    p2.publish(engine, root, "x", proto, df, [features])
    slate = p2.candidates(root, df, 120).merge(features.rename(columns={"date": "trade_date"}), on=p2.KEYS)
    with engine.begin() as conn:
        saved = p2.read(conn, "x", df.date)
        for bad in (
            saved.iloc[1:],
            saved.assign(p2_sha256="b" * 64),
            saved.assign(p2_score=0),
            saved.assign(oracle_rank=11),
            saved.assign(p2_win=1.1),
        ):
            with pytest.raises(ValueError):
                p2.verify(root, slate, bad)
        with pytest.raises(ValueError, match="variables B"):
            p2_replay_scores(conn, root, "x", slate.assign(signal=0.4), {})
        t = p2.table()
        conn.execute(t.delete().where(t.c.symbol == "B"))
        with pytest.raises(ValueError, match="classement B"):
            p2_replay_scores(conn, root, "x", slate, {})


def test_missing_year_and_incomplete_inputs(sample):
    engine, root, proto, df, features = sample
    assert p2.enabled({"p2_contract": {"version": 1}})
    assert not p2.enabled({})
    with pytest.raises(ValueError, match="Variables B"):
        p2.publish(engine, root, "x", proto, df, [features.iloc[1:]])
    assert p2.publish(
        engine, root, "x", proto, df.assign(date=pd.Timestamp("2025-01-17") + (df.date - df.date.min())), []
    ) == (0, 4)


def test_hist_predict_automatically_publishes_virtual_scores(sample, monkeypatch):
    import lightgbm as lgb

    from modelFactory.oracle_path import directional
    from modelFactory.oracle_path import predict as serving

    engine, root, proto, df, features = sample
    proto.update(
        universe=[f"T{i:02}" for i in range(20)],
        horizon=10,
        target="fixture",
        training_config={"oracle_path_directional_enabled": True},
        p2_contract={"version": 1},
    )
    profile = {"feature_columns": ["x"], "generator_options": {}}
    (root / "feature_profile.json").write_text(json.dumps(profile))
    x = pd.DataFrame({"x": range(20)})
    model = lgb.train(
        {"objective": "binary", "verbosity": -1, "num_threads": 1, "min_data_in_leaf": 2},
        lgb.Dataset(x, label=(x.x > 9).astype(int)),
        num_boost_round=2,
    )
    model.save_model(str(root / "weights"))
    folds = {
        "fold": {
            "model_file": str(root / "weights"),
            "backend": "lightgbm",
            "model_sha256": "a" * 64,
            "metrics": {"train_available_max": "2025-02-01", "val_available_max": "2025-06-01"},
        }
    }
    monkeypatch.setattr(serving, "load_contract", lambda *a: (root, proto, profile, folds))
    monkeypatch.setattr(serving, "select_fold", lambda *a: "fold")
    monkeypatch.setattr(
        serving, "build_inference_features", lambda e, u, s, t, o: x.assign(date=pd.Timestamp(s), symbol=u)
    )
    monkeypatch.setattr(serving, "write_path_predictions", lambda e, s, b, **kw: len(s))

    def infer(e, r, s, *, p2_inputs):
        p2_inputs.append(s[["symbol", "date"]].assign(signal=0.5))
        return s.assign(long_probability=0.6, short_probability=0.4)

    monkeypatch.setattr(directional, "infer", infer)
    monkeypatch.setattr(directional, "write_predictions", lambda *a: None)
    result = serving.predict_oracle_path_history(engine, "x", "2026-03-02", "2026-03-03", persist_chunk_dates=1)
    assert result["p2_rows"] == 4 and result["p2_failed_chunks"] == 0 and result["n_rows"] == 40
    with engine.connect() as conn:
        assert len(p2.read(conn, "x", df.date)) == 4


def test_daily_review_is_separate_and_linked_to_batch(tmp_path, monkeypatch):
    from ihm.components import oracle_path_directional_review as review
    from service.q051_paper.pilot_journal import fingerprint

    folder = tmp_path / "p2-signals-v1"
    folder.mkdir()
    data = {
        "day": "2026-03-02",
        "version": 1,
        "inputs": {"batch": "a", "protocol_sha256": "hash"},
        "ranking": ["B", "A"],
        "targets": [{"symbol": "B"}],
        "p2_scores": {s: {"early": 0.3, "win": 0.5, "tail": 0.1, "score": 0} for s in ("A", "B")},
    }
    (folder / "2026-03-02.json").write_text(json.dumps({"data": data, "sha256": fingerprint(data)}))
    shown = []
    monkeypatch.setattr(review.st, "dataframe", lambda frame, **kw: shown.append(frame))
    record = {"batch_id": "other", "trade_date": data["day"], "protocol_sha256": "hash"}
    review.render_daily_p2(tmp_path, record)
    assert not shown
    review.render_daily_p2(tmp_path, dict(record, batch_id="a"))
    assert shown[0]["Titre"].tolist() == ["B", "A"]
    assert shown[0]["Cible virtuelle"].tolist() == [True, False]


def test_batch_dates_keep_first_signal_inside_trained_year(tmp_path):
    from datetime import date

    from ihm.components.winner_pilot import p2_default_dates

    folder = tmp_path / "batch/oracle_path"
    (folder / "expected_value").mkdir(parents=True)
    (folder / "report.json").write_text(json.dumps({"p2_years": [2026, 2027]}))
    (folder / "expected_value/manifest.json").write_text(json.dumps({"models": [{"year": 2026}]}))
    assert p2_default_dates(tmp_path, "batch", date(2027, 3, 5)) == (date(2026, 1, 5), date(2026, 12, 31))
    (folder / "report.json").write_text(json.dumps({"p2_years": [2025]}))
    with pytest.raises(ValueError, match="Aucune année commune"):
        p2_default_dates(tmp_path, "batch", date(2027, 3, 5))
