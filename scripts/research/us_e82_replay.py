"""Run E79's portfolio engine with the common model as the reference for restarts."""

import json
from concurrent.futures import ProcessPoolExecutor
from contextlib import contextmanager
from copy import copy
from pathlib import Path
from shutil import copyfile
from unittest.mock import patch

import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from scripts.research import us_e80_replay as runner
from scripts.research.us_e82_selection import ARMS, DOC, KEY, OUT, digest, old

CONTROLS = {"A": "B", "F": "A", "R81": "E"}


def verify_score(frame, arm="A"):
    cols = ["allowed", "ev", "rank", "p2_score", "long_probability", "p2_sha256"]
    expected = pd.read_csv(old.DOC / "scores.csv", parse_dates=["trade_date"])

    def ordered(z):
        return z.set_index(KEY, verify_integrity=True).sort_index()[cols].astype({"p2_sha256": "string"})

    pd.testing.assert_frame_equal(ordered(frame), ordered(expected[expected.arm == CONTROLS[arm]]), atol=1e-10, rtol=0)


def prepare():
    # The historical engine checks A and F by name before returning. Remap its
    # reference archive in the scratch directory without changing the source.
    for source, target in [("accounts", "accounts"), ("daily", "equity")]:
        ref = pd.read_csv(old.DOC / f"{source}.csv")
        if source == "daily":
            ref = ref[ref.period.eq("continuous") & ref.bp.eq(8)]
        ref = ref[ref.arm.isin(["A", "B"])].replace({"arm": {"B": "A", "A": "F"}})
        ref.to_csv(OUT / f"{target}.csv", index=False)
    copyfile(DOC / "selections.csv", OUT / "selections.csv")
    copyfile(runner.src.OUT / "features.parquet", OUT / "features.parquet")
    with threadpool_limits(limits=1), patch.multiple(runner.scores, ARMS=ARMS, DOC=DOC, OUT=OUT, check=verify_score):
        runner.scores.score()
    for arm in ("F", "R81"):
        verify_score(pd.read_parquet(OUT / f"{arm}.parquet"), arm)


def provenance():
    with patch.multiple(runner, OUT=OUT, DOC=DOC, ARMS=ARMS):
        hashes = runner.provenance()
    for f in [
        *(Path(f"scripts/research/us_e82_{name}.py") for name in ("prices", "replay")),
        old.DOC / "scores.csv",
        OUT / "accounts.csv",
        OUT / "equity.csv",
        OUT / "selections.csv",
    ]:
        hashes[f.as_posix()] = digest(f)
    old.base.checked(old.DOC, old.DOC / "scores.csv")
    return hashes


def verified_zd(prices):
    """Verified cash-equity move on the Ziff Davis announcement, not a split."""
    i = prices.dates.get_loc(pd.Timestamp("2026-03-03"))
    j = prices.cols["ZD"]
    if prices.dates[i - 1] != pd.Timestamp("2026-03-02") or prices.split[i, j] != 1:
        raise ValueError("ZD date or split")
    np.testing.assert_allclose(
        [prices.close[i - 1, j], prices.open[i, j], prices.close[i, j], prices.ret[i, j]],
        [28.01, 44.76, 41.48, 41.48 / 28.01 - 1],
        atol=1e-10,
        rtol=0,
    )
    return i, j


@contextmanager
def documented_move():
    """R85 only. Validate the specific held position and keep its exact risk series."""
    e62 = runner.engine.e62
    pilot = e62.replay.base.pilot
    forecast, priority, audit = pilot.forecast, pilot.priority, e62.audit_settlement

    @contextmanager
    def checked(m, crossings):
        verified_zd(m.prices)
        with audit(m, crossings):
            yield
        crossings.discard(("2026-03-03", "ZD"))

    def qualified(book, index, prices, entry, scored, history, **kw):
        if "ZD" not in book.held or pd.Timestamp("2026-03-03") not in prices.dates:
            return forecast(book, index, prices, entry, scored, history, **kw)
        i, j = verified_zd(prices)
        if i < len(prices.dates) - 60 or "ZD" in set(scored.symbol):
            return forecast(book, index, prices, entry, scored, history, **kw)
        # The pilot has an unconditional 45% guard. Only its validation view
        # gets a bounded value. Restore the original series for the risk calculation.
        validation = copy(prices)
        validation.ret = prices.ret.copy()
        validation.ret[i, j] = 0.45

        def exact(names, ev, returns, weights):
            return priority(names, ev, {**returns, "ZD": prices.ret[-60:, j]}, weights)

        with patch.object(pilot, "priority", exact):
            return forecast(book, index, validation, entry, scored, history, **kw)

    with patch.object(e62, "audit_settlement", checked), patch.object(pilot, "forecast", qualified):
        yield


def run(arm, omit):
    with patch.object(runner, "OUT", OUT), patch.object(runner.engine.e62, "DOC", OUT):
        if arm == "R85":
            with documented_move():
                return runner.run(arm, omit)
        return runner.run(arm, omit)


def main():
    prepare()
    hashes = provenance()
    omit = run("A", {})
    with ProcessPoolExecutor(max_workers=3) as pool:
        list(pool.map(run, ARMS[1:], [omit] * (len(ARMS) - 1)))
    (OUT / "replay.json").write_text(json.dumps(hashes, indent=2))


if __name__ == "__main__":
    main()
