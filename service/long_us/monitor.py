"""Cohortes locales figées avant de mesurer les résultats à dix séances."""

import json
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import pandas as pd

from .data import prices
from .detector import TOP, VERSION, latest

ROOT = Path("artifacts/research") / VERSION
MORNING_ROOT = ROOT.with_name(VERSION + "-matin")
COST_PCT = 0.20


def publish(folder, name, content):
    with NamedTemporaryFile(mode="w", dir=folder, encoding="utf-8", newline="", delete=False) as tmp:
        tmp.write(content)
    Path(tmp.name).replace(folder / name)


def freeze(root, report, frame):
    key = root / report["mode"] / report["session"]
    key.parent.mkdir(parents=True, exist_ok=True)
    if not key.exists():
        with TemporaryDirectory(dir=key.parent) as temp:
            path = Path(temp)
            (path / "manifest.json").write_text(json.dumps(report, indent=2, allow_nan=False), encoding="utf-8")
            frame.to_csv(path / "scores.csv", encoding="utf-8-sig")
            frame[frame.selected].to_csv(path / "selection.csv", encoding="utf-8-sig")
            path.rename(key)
    return key


def read(key):
    report = json.loads((key / "manifest.json").read_text(encoding="utf-8"))
    if report["version"] != VERSION or report["mode"] != key.parent.name or report["session"] != key.name:
        raise ValueError(f"Cohorte incohérente {key}")
    frame = pd.read_csv(
        key / "scores.csv", dtype={"symbol": str}, keep_default_na=False, na_values=[""], index_col="symbol"
    )
    if (
        len(frame) != (0 if report["status"] == "ABSTENTION_COUVERTURE" else report["eligible"])
        or not frame.index.is_unique
    ):
        raise ValueError(f"Classement incomplet {key}")
    return report, frame


def outcomes(scores, dates, bars, events):
    if len(dates) != 10:
        raise ValueError("Échéance incorrecte")
    bars = latest(bars[bars.d.isin(dates)], ["symbol", "d"])

    def panel(field):
        return bars.pivot(index="symbol", columns="d", values=field).reindex(index=scores.index, columns=dates)

    close, volume = panel("c"), panel("v")
    entry = panel("o").iloc[:, 0]
    broken = scores.index.isin(events.loc[events.d.isin(dates[1:]), "symbol"])
    valid = (close > 0).all(axis=1) & (volume > 0).all(axis=1) & entry.gt(0) & ~broken
    net = ((close.iloc[:, -1] / entry - 1) * 100 - COST_PCT).where(valid)
    result = pd.DataFrame({"entry": entry, "exit": close.iloc[:, -1], "rupture": broken, "net_pct": net})
    for arm, mask in {
        "detector": scores.selected,
        "iv": scores.iv_score_rank.le(TOP),
        "dip_iv": scores.dip_iv_rank.le(TOP),
    }.items():
        result[arm] = mask
    return result


def measures(evaluated):
    info = {"status": "MESURE" if evaluated.net_pct.notna().all() else "INCOMPLET"}
    for arm in ("detector", "iv", "dip_iv", "universe"):
        net = evaluated.net_pct if arm == "universe" else evaluated.loc[evaluated[arm], "net_pct"]
        info[arm + "_n"] = net.count()
        info[arm + "_missing"] = net.isna().sum()
        info[arm + "_net"] = net.mean()
        info[arm + "_win"] = 100 * net.dropna().gt(0).mean()
    return info


def follow(con, root, now):
    rows = []
    for path in sorted(root.glob("*/*/manifest.json")):
        key = path.parent
        rep, frame = read(key)
        info = {
            "mode": rep["mode"],
            "session": rep["session"],
            "exit_day": rep["exit_day"],
            "selected": rep["selected"],
            "status": rep["status"],
        }
        rows.append(info)
        if frame.empty:
            continue
        days = pd.to_datetime(rep["sessions"])
        if now < pd.Timestamp(rep["exit_close_utc"]):
            info["status"] = "EN_ATTENTE"
            continue
        bars, events = prices(con, days[0], days[-1], now)
        evaluated = outcomes(frame, days, bars, events)
        info.update(measures(evaluated))
        publish(key, "outcomes.csv", evaluated.to_csv())
    summary = pd.DataFrame(rows)
    publish(root, "suivi.csv", summary.to_csv(index=False))
    return summary
