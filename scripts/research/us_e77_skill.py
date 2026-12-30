"""E49 LONG skill on the E64 C5 and B5 slates, available only on day 11."""

from pathlib import Path

import numpy as np
import pandas as pd

from modelFactory.oracle.security_continuity import load_security_discontinuities
from modelFactory.oracle_path import directional
from scripts.research import us_e61_inputs as source
from scripts.research import us_e64_selection as selection

SLATES = selection.DOC / "selections.csv"
BARS = source.OUT / "labels_bars.parquet"
FILES = [
    SLATES,
    BARS,
    selection.prior.RANKS,
    Path("modelFactory/oracle_path/directional.py"),
    Path("modelFactory/oracle/security_continuity.py"),
]


def rolling_skill(labels, calendar):
    data = labels.copy()
    if data.duplicated(["arm", "date", "symbol"]).any() or not data.long_probability.between(0, 1).all():
        raise ValueError("Invalid prediction")
    i = calendar.get_indexer(data.date)
    j = calendar.get_indexer(data.available)
    valid = data.long.notna()
    if (i < 0).any() or (j[valid] != i[valid] + 11).any() or not data.loc[valid, "long"].isin([0, 1]).all():
        raise ValueError("Maturity or label")
    data["gain"] = 0.25 - (data.long_probability - data.long) ** 2
    group = data.groupby(["arm", "date"])
    daily = group.gain.mean().where(group.gain.count() == group.size()).unstack("arm").reindex(calendar)
    known = daily.shift(11)
    result = pd.DataFrame(index=calendar)
    result["latest_possible_signal"] = calendar.to_series().shift(11)
    for name in ("C5", "B5"):
        w = known[name].rolling(20, min_periods=10)
        result[name] = w.mean()
        result[name + "_n"] = known[name].rolling(20, min_periods=1).count().astype(int)
        result[name + "_last"] = known[name]
    return result, data


def build(out):
    pool = source.ranks()
    cal = pd.DatetimeIndex(sorted(pool.date.unique()))
    if len(cal) != 199:
        raise ValueError("Unexpected E49 dates")
    slate = pd.read_csv(SLATES, parse_dates=["trade_date"]).rename(columns={"trade_date": "date"})
    slate = slate[slate.arm.isin(["C5", "B5"])]
    fields = ["date", "symbol", "long_probability", "long_model_sha256", "long_auc_available_date"]
    chosen = slate[["date", "symbol", "arm", "long_probability"]].merge(
        pool[fields], on=["date", "symbol"], how="left", validate="m:1", suffixes=("_slate", "")
    )
    np.testing.assert_allclose(chosen.long_probability, chosen.long_probability_slate, atol=1e-12, rtol=0)
    if (
        chosen.long_model_sha256.isna().any()
        or not pd.to_datetime(chosen.long_auc_available_date).lt(chosen.date).all()
        or chosen.groupby("symbol").long_model_sha256.nunique().max() != 1
    ):
        raise ValueError("Unverified model or calibration")
    bars = pd.read_parquet(BARS)
    breaks = load_security_discontinuities()
    contract = directional.Settings(horizon_sessions=10)
    if contract.fee_per_leg != 0.0008 or contract.stop_loss_pct != 0.05:
        raise ValueError("Label change")
    results = [
        directional.labels(frame, cal, contract, breaks.get(s, ())).assign(symbol=s)
        for s, frame in bars[bars.symbol.isin(chosen.symbol)].groupby("symbol")
    ]
    labels = chosen.merge(
        pd.concat(results, ignore_index=True)[["date", "symbol", "available", "long"]],
        how="left",
        on=["date", "symbol"],
        validate="m:1",
    )
    skill, detail = rolling_skill(labels, cal)
    skill.to_csv(out / "skill.csv", index_label="signal")
    detail.to_csv(out / "labels.csv", index=False)
    print("Predictions", len(detail), "resolved", detail.long.count(), flush=True)
