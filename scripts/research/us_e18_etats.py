"""E18. Four causal exposure states, driven by frozen E16 and E17 votes."""

import json
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research import us_e17_propagation as prev
from scripts.research.us_e11_early import audit, data, digest

DOC = Path("doc/backtesting/us_e18_etats_20261223")
OUT = data.RESEARCH / "us_e18_etats/20261223-v1"
VOTERS = ["h3", "e16", "e17"]
SIZES = {"normal": 1.0, "watch": 0.85, "protect": 0.7, "recover": 0.85}
VARIANTS = {"slow": (False, True), "direct": (True, False), "e18": (True, True)}
ARMS = [*VOTERS, "instant", *VARIANTS]


def seal():
    prev.seal()
    OUT.mkdir(exist_ok=True, parents=True)
    prior = json.loads((prev.DOC / "manifest.json").read_bytes())["hashes"]
    for name in ("features.csv", "equity.csv", "daily.csv", "protocol.json"):
        path = prev.OUT / name
        if digest(path) != prior[path.as_posix()]:
            raise ValueError(f"Different E17 archive {name}")
    files = [
        Path(__file__),
        Path(__file__).with_name("us_e18_portfolio.py"),
        DOC / "protocole.md",
        prev.DOC / "manifest.json",
        prev.prev.DOC / "manifest.json",
    ]
    hashes = {p.resolve().relative_to(audit.ROOT).as_posix(): digest(p) for p in files}
    file = OUT / "protocol.json"
    if file.exists():
        if json.loads(file.read_bytes())["hashes"] != hashes:
            raise ValueError("Changed E18 protocol")
    else:
        with file.open("x", encoding="utf-8") as handle:
            json.dump({"utc": datetime.now(UTC).isoformat(), "hashes": hashes}, handle, indent=2)


def signals(d, x):
    """Use only the current close. The three prior models are correlated."""
    if not d.index.equals(x.index) or not d.index.is_unique or not d.index.is_monotonic_increasing:
        raise ValueError("Invalid signal calendar")
    if not d[VOTERS].isin([0.5, 0.7, 0.85, 1.0]).all().all():
        raise ValueError("Missing or invalid vote")
    rule = prev.prev.rule(x)
    votes = d[VOTERS].lt(1).sum(axis=1)
    deep = d[VOTERS].le(0.7).sum(axis=1)
    majority = votes >= 2
    broad = rule < 1
    alert = majority | broad
    strong = (deep >= 2) | (majority & broad)
    clear = x[[f"top_loss_{h}" for h in (1, 3, 5)]].le(0.4).sum(axis=1)
    return pd.DataFrame(
        {
            "votes": votes,
            "deep": deep,
            "broad": broad,
            "alert": alert,
            "strong": strong,
            "rebound": ~alert & (clear >= 2),
            "instant": np.select([strong, alert], [0.7, 0.85], default=1.0),
        }
    )


def transition(state, quiet, alert, strong, rebound, *, fast=True, ramp=True):
    """quiet counts consecutive calm closes since entry into this state."""
    if strong or alert:
        return ("protect" if strong or state != "normal" else "watch"), 0
    if state == "normal":
        return "normal", 0
    if (fast and rebound) or quiet >= 1:
        return ("recover" if state == "protect" and ramp else "normal"), 0
    return state, quiet + 1


def trace(observations, *, fast=True, ramp=True):
    state, quiet = "normal", 0
    records = []
    for row in observations[["alert", "strong", "rebound"]].itertuples(index=False):
        state, quiet = transition(state, quiet, *row, fast=fast, ramp=ramp)
        records.append((state, quiet, SIZES[state]))
    return pd.DataFrame(records, index=observations.index, columns=["state", "quiet", "factor"])


def inputs():
    d = pd.read_csv(prev.OUT / "daily.csv", index_col="date", parse_dates=["date"])
    x = pd.read_csv(prev.OUT / "features.csv", index_col="date", parse_dates=["date"])
    prior = pd.read_csv(prev.prev.OUT / "daily.csv", index_col="date", parse_dates=["date"])
    pd.testing.assert_frame_equal(d[["h3", "e16", "rule"]], prior[["h3", "e16", "rule"]])
    np.testing.assert_array_equal(prev.prev.rule(x), d.rule)
    return d, x


def calculate():
    seal()
    d, x = inputs()
    obs = signals(d.loc["2022":], x.loc["2022":])
    for arm, (fast, ramp) in VARIANTS.items():
        history = trace(obs, fast=fast, ramp=ramp)
        obs[arm] = history.factor
        obs[arm + "_state"] = history.state
        obs[arm + "_quiet"] = history.quiet
    result = d[["basket", "vs_oracle", "loss", "forward", "k", "big", *VOTERS]].join(obs)
    result.to_csv(OUT / "daily.csv", index_label="date")
    return result
