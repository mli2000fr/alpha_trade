"""Read the published virtual book. Do not mix in broker, replay or P5 values."""
from datetime import date
import math
from pathlib import Path

import pandas as pd

from common.virtual_portfolios import DEFAULT_CAPITAL, journal
from service.q051_paper.pilot_journal import read_record


BASE = Path(__file__).resolve().parents[2] / "artifacts" / "q051_paper"


def load_virtual_history(mode, capital):
    return load_pilot_history(journal(BASE, mode, capital))


def load_b_history():
    return load_virtual_history("B", DEFAULT_CAPITAL)


def load_pilot_history(directory: Path = None):
    if directory is None:
        directory = journal(BASE, "T3", DEFAULT_CAPITAL)
    rows = []
    transactions = []
    previous = None
    latest = None
    for path in sorted(directory.glob("????-??-??.json")):
        try:
            record = read_record(path)
            data = record["data"]
            day = date.fromisoformat(data["day"])
            index = data["index"]
            state = data["state"]
            nav, cash = float(state["nav"]), float(state["cash"])
            if (data["parent"] != previous or type(index) is not int
                    or (index <= rows[-1]["index"] if rows else index != 0)
                    or not math.isfinite(nav) or nav <= 0 or not math.isfinite(cash)
                    or not isinstance(state["held"], dict) or not isinstance(data["targets"], list)):
                raise ValueError("État ou enchaînement invalide")
            rows.append(dict(day=day, index=index, nav=nav, cash=cash, positions=len(state["held"]),
                             proposals=len(data["targets"])))
            transactions.extend(data.get("transactions", []))
            previous = record["sha256"]
            latest = data
        except (KeyError, ValueError, TypeError, OverflowError) as exc:
            raise ValueError(f"Journal du pilote incomplet ou incohérent au {path.stem}.") from exc
    frame = pd.DataFrame(rows)
    if rows:
        frame["return_pct"] = (frame.nav / frame.nav.iloc[0] - 1) * 100
        frame["dd_pct"] = (frame.nav / frame.nav.cummax() - 1) * 100
    frame.attrs["transactions"] = transactions
    return frame, latest
