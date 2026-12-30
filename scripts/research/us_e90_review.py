"""Audit E90 with a separate vectorized implementation of the signal clock."""

import json
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd

from scripts.research import us_e89_review as prior
from scripts.research.us_e89_sensitivity import sensitivity as single_entry
from scripts.research.us_e90_episodes import episodes, repeats, sensitivity
from scripts.research.us_e90_phases import split_replay
from scripts.research.us_e90_replay import ARMS, DOC, KEY, e, previous, source

check = prior.check


def audit_signals(pilots, recorded):
    capital = pilots[list(e.SOLO)].sum(axis=1).shift(1, fill_value=100000.0)
    weak = (capital < capital.shift(5)) & (capital < capital.shift(10))
    change = capital.pct_change(fill_method=None)
    up = (change > 0) & weak
    ease = (change < 0) & (change > change.shift())
    first = up & (change.shift() < 0)
    # A ladder must start on an easing day, then every subsequent day must be up and weak.
    block = (~up).cumsum()
    level = (weak & ease).groupby(block).transform("first") * (up.groupby(block).cumsum() + 1).clip(upper=4)
    recent = capital.pct_change(2, fill_method=None)
    early = recent.shift(2)
    fraction = (1 - recent / early.where(early < 0)).clip(0, 1).fillna(0)
    np.testing.assert_array_equal(recorded.completed, np.arange(len(capital)))
    np.testing.assert_array_equal(recorded.prior, capital)
    np.testing.assert_array_equal(recorded.signal, pilots.signal)
    np.testing.assert_array_equal(recorded.entry, pilots.entry)
    np.testing.assert_array_equal(recorded.weak, weak)
    np.testing.assert_allclose(recorded.ret1, change.fillna(0), atol=1e-14, rtol=0)
    np.testing.assert_array_equal(recorded.A, 0)
    np.testing.assert_array_equal(recorded.N, 1)
    np.testing.assert_array_equal(recorded.B, 0.5 * (first & ease.shift(fill_value=False)))
    np.testing.assert_array_equal(recorded.C, level / 4)
    np.testing.assert_allclose(recorded.D, weak * fraction, atol=1e-12, rtol=0)
    np.testing.assert_array_equal(recorded.U, 0.5 * first)


def audit():
    with patch.multiple(prior, DOC=DOC, audit_signals=audit_signals):
        daily, orders, signals, pilots, requests = prior.audit()
    old = check.read("requests", previous.DOC)
    cols = [*prior.DAY, "rank", "symbol", "A", "N"]
    pd.testing.assert_frame_equal(requests[cols], old[cols], check_exact=True)
    if len(signals) != len(pilots):
        raise ValueError("Incomplete panel")
    return daily, orders, signals, pilots, requests


def main():
    from scripts.research.us_e90_chart import plot

    report = json.loads((DOC / "replay.json").read_bytes())
    for name, value in report["sha256"].items():
        if e.digest(Path(name)) != value:
            raise ValueError(name)
    daily, orders, signals, pilots, requests = audit()
    refs = check.read("horizons", source.DOC)
    external = refs[refs.arm.isin(["T", "E86-D", *e.REF])]
    frame = pd.concat([check.prior.base.prefixes(daily), external], ignore_index=True)
    with patch.object(prior.baseline.review, "ARMS", ARMS):
        winners = prior.baseline.review.capture(orders)
    retention = check.contributions(orders)
    pairs, decision = check.compare(frame, retention)
    events = prior.outcomes(signals, pilots, orders, requests)
    spells = episodes(signals, pilots, events)
    stress = sensitivity(spells, requests, daily)
    recurring = repeats(signals, orders, requests)
    single = single_entry(events[events.qty_new > events.qty_base], requests, daily)
    plot(decision, single, DOC / "e90.png")
    outputs = {
        "phases": split_replay(pilots, daily),
        "horizons": frame,
        "comparisons": pairs,
        "decision": decision,
        "contributions": retention,
        "winners": winners,
        "activity": prior.summarize(events),
        "events": events,
        "episodes": spells,
        "sensitivity": stress,
        "single_entry": single,
        "repeats": recurring,
        "controls": prior.controls(frame),
    }
    for name, data in outputs.items():
        path = DOC / f"{name}.csv"
        data.to_csv(path, index=False)
        report["sha256"][path.as_posix()] = e.digest(path)
    passed = decision.groupby("arm").passed.all()
    report["eligible"] = passed[passed].index.tolist()
    report["accounts"] = daily.groupby(KEY).ngroups
    for path in (
        DOC / "replay.json",
        DOC / "e90.png",
        Path("scripts/research/us_e90_episodes.py"),
        Path("scripts/research/us_e90_phases.py"),
        Path("scripts/research/us_e90_chart.py"),
        Path("scripts/research/us_e90_review.py"),
        Path("tests/test_us_e90_ralentissement.py"),
    ):
        report["sha256"][path.as_posix()] = e.digest(path)
    (DOC / "manifest.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(report["accounts"], report["eligible"])


if __name__ == "__main__":
    main()
