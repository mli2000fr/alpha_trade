"""E131 · Comparaison sans reprise de positions ni d’ordres archivés."""
import sys
from unittest.mock import patch

import pandas as pd
from threadpoolctl import threadpool_limits

from scripts.research import us_e127_replay as history
from scripts.research.us_e131_data import DATES, NAMES, ROOTS, WORK, US_RETIRED_SYMBOLS

sim = history.sim
CASES = {"principal": 5000., "daily": 5000., "capital15000": 15000.}


def inputs(arm):
    roots = dict(ROOTS, temoin163=ROOTS["reference"])
    with patch.multiple(history, WORK=WORK, ROOTS=roots, EXCLUDED=US_RETIRED_SYMBOLS):
        history.inputs(arm)
    folder = WORK / arm
    slates = pd.read_parquet(folder / "slates.parquet")
    used = slates[slates.date >= DATES[0]]
    assert set(used.symbol) <= set(NAMES) and used.date.max() <= DATES[-12]


def run(arm, case):
    folder = WORK / arm
    capital = CASES[case]
    origin, load = sim.get_slates, sim.tapes
    opening = pd.read_parquet(folder / "open.parquet")
    assert opening.index.intersection(DATES).equals(DATES)

    def signals(p):
        days = origin(p)
        for day in list(days):
            if day < DATES[0] or day > DATES[-12]:
                del days[day]
        return days

    def tapes(start, active):
        tape = load(start, active and case != "daily")
        # Never combine adjusted openings and intraday bars on incompatible scales.
        skipped = []
        for i, rows in tape.items():
            if opening.index[i] < DATES[0]:
                continue
            for symbol in list(rows):
                if symbol not in opening:
                    del rows[symbol]
                    continue
                quote = rows[symbol][0, 0]
                daily = opening[symbol].iloc[i]
                if not abs(quote / daily - 1) < .011:
                    skipped.append((opening.index[i], symbol, quote, daily))
                    del rows[symbol]
        if skipped:
            pd.DataFrame(skipped, columns=["date", "symbol", "archive", "daily"]).to_csv(
                folder / "intraday_incompatible.csv", index=False)
        return tape

    with (sim.profile_scope("q051_b_witness_v1"),
          patch.multiple(sim, OUT=folder, CAPITAL=capital, get_slates=signals, tapes=tapes),
          patch.object(history.e126, "CACHE", folder)):
        sim.run(case, str(DATES[0].date()))
        history.e126.extra(case, start=str(DATES[0].date()), last=DATES[-12])


if __name__ == "__main__":
    with threadpool_limits(limits=1):
        arm, case = sys.argv[1:]
        if case in {"inputs", "all"}:
            inputs(arm)
        if case == "all":
            for scenario in CASES:
                run(arm, scenario)
        elif case != "inputs":
            run(arm, case)
