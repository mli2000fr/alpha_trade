"""Feed the four prospective E74 books archived slates, EV/P2 scores and tapes. No SQL or publication."""

from copy import copy
from unittest.mock import patch

import numpy as np
import pandas as pd

from scripts.research.us_e72_replay import DOC, cap
from service.q051_paper import e74, pilot, virtual_p2


def main():
    m, dates, _, paths = cap.load()
    frame = pd.read_parquet(cap.source.prior.RANKS)
    pool = dict(tuple(frame.groupby("date")))
    curves = pd.read_csv(DOC / "equity.csv")
    curves = curves[(curves.period == "continuous") & (curves.bp == 8)].set_index(["selection", "arm", "date"])
    decisions = pd.read_csv(DOC / "decisions.csv")
    decisions = decisions[(decisions.period == "continuous") & (decisions.bp == 8)].groupby(
        ["selection", "arm", "entry"]
    )
    breaks = e74.load_security_discontinuities()

    def tape(_, prices, high, session, i, names):
        return {s: (False, m.t[str(session.session_date)][s]) for s in names}

    def dividends(_, day, held):
        return m.div[day]

    for name, adaptive in (("C5", "E71D"), ("B5", "C")):
        days = cap.prepare(m, dates, paths, name)
        memory = []
        prior = None
        books = {}
        for d in days:
            slates, memory, trends = e74.select(pool[d.signal], memory, d.j)
            slate = slates[name]
            if set(slate.symbol) != set(d.slate.symbol):
                raise ValueError(f"Different slate {d.signal}")
            prices = copy(d.prices)
            for k in ("close", "open", "low", "split", "ret", "dates"):
                setattr(prices, k, getattr(d.prices, k)[: d.i])
            sessions = [m.sessions[d.i - 1]] if d.j else []
            scored = d.slate[d.slate.allowed]
            with (
                patch.object(pilot, "daily_tape", tape),
                patch.object(pilot, "dividends", dividends),
                patch.object(pilot, "SqlIntradaySource", return_value=None),
                patch.object(pilot, "rescore", return_value=scored),
                patch.object(virtual_p2, "predict", return_value=d.scores),
            ):
                prior = e74.guide(
                    None, None, None, d.signal.date(), d.day, slate, prior, sessions, prices, None, d.j, None
                )
                for arm in ("N", adaptive):
                    mode = "E74-" + name + ("" if arm == "N" else "-" + arm[-1])
                    row = e74.account(
                        None,
                        mode,
                        books.get(arm),
                        sessions,
                        prices,
                        None,
                        {"capital": 100000.0},
                        prior["proposals"],
                        trends,
                        breaks,
                    )
                    row["entry"] = str(d.day)
                    books[arm] = row
                    expected = 100000.0 if not d.j else curves.loc[(name, arm, str(d.signal.date())), "nav"]
                    np.testing.assert_allclose(
                        row["state"]["nav"], expected, atol=1e-6, rtol=0, err_msg=f"{name} {arm} {d.signal}"
                    )
                    ref = decisions.groups.get((name, arm, str(d.day)), [])
                    targets = decisions.obj.loc[ref]
                    if targets.symbol.tolist() != [t["symbol"] for t in row["targets"]]:
                        raise ValueError(f"Other candidates {name} {d.signal}")
                    np.testing.assert_allclose(
                        [t["weight"] for t in row["targets"]],
                        targets.target,
                        rtol=0,
                        atol=1e-10,
                        err_msg=f"{name} {arm} {d.signal}",
                    )
        with (
            patch.object(pilot, "daily_tape", tape),
            patch.object(pilot, "dividends", dividends),
            patch.object(pilot, "SqlIntradaySource", return_value=None),
        ):
            for arm, record in books.items():
                final, _, _, _ = pilot.advance(None, record, [m.sessions[d.i]], d.prices, None, simulation=e74.MIXED)
                np.testing.assert_allclose(final.nav, curves.loc[(name, arm, str(d.day)), "nav"], atol=1e-6, rtol=0)
                print(name, arm, round(final.nav, 2))
        print(name, len(days), "slates, decisions and closing values match", flush=True)


if __name__ == "__main__":
    main()
