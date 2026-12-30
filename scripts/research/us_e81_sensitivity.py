"""Post hoc test of dependence on each rule's own biggest realised contributors."""

from unittest.mock import patch

import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from scripts.research.us_e80_replay import with_missing_opens
from scripts.research.us_e81_replay import DOC, OUT, replay


def main():
    from functools import partial

    archive = pd.read_csv(DOC / "accounts.csv")
    engine = replay.engine
    e62 = engine.e62
    market_source = e62.replay.e52
    rows = []
    with (
        threadpool_limits(limits=1),
        patch.object(e62, "OUT", OUT),
        patch.object(e62.replay, "OUT", OUT),
        patch.object(market_source, "days_for", partial(with_missing_opens, market_source.days_for)),
    ):
        market, dates, _ = e62.market()
        crossings = set()
        with e62.audit_settlement(market, crossings):
            for arm in "ABCDEF":
                full = e62.replay.reset(e62.replay.prepare(market, arm, dates)[0])
                plans = engine.proposals(full)
                for bp in engine.FEES:
                    expected = archive[
                        (archive.arm == arm) & (archive.bp == bp) & (archive.period == "continuous")
                    ].end.item()
                    best = []
                    for n in (0, 1, 3):
                        storage = {name: [] for name in engine.FILES}
                        orders = engine.simulate(
                            full, plans, arm, bp, "stress", 0, storage, exclude=best[:n]
                        )
                        account = storage["accounts"][0]
                        if not n:
                            best = engine.most_profitable(orders)
                            np.testing.assert_allclose(account["end"], expected, rtol=0, atol=1e-6)
                        elif any(o["symbol"] in best[:n] for o in orders):
                            raise ValueError("Disallowed holding")
                        rows.append(dict(account, n=n))
        if crossings:
            raise ValueError(crossings)
    result = pd.DataFrame(rows)
    result.to_csv(DOC / "own_winners.csv", index=False)
    print(result.loc[result.bp.eq(8), ["arm", "n", "excluded", "end", "dd"]].round(4).to_string(index=False))


if __name__ == "__main__":
    main()
