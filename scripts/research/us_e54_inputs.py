"""Reproduce the live 60-return guard before computing cross-sectional P2 ranks."""

import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from backtesting.winner_pilot_sql import rescore
from database.connection import get_sqlalchemy_engine
from modelFactory.oracle_path.p2_predictions import score
from scripts.research.us_e52_oracle import OUT, e49
from scripts.research.us_e54_consensus import DOC, market, verify_sources
from service.q051_paper.e53 import PREVIOUS


def main():
    verify_sources()
    p = market().prices
    engine = get_sqlalchemy_engine(db_name="alpha_trade")
    rows = []
    for arm, batch in (("hybrid", PREVIOUS), ("E49", e49.BATCH)):
        root = e49.ROOT.parent.parent / batch / "oracle_path"
        x = pd.read_parquet(OUT / f"{arm}.parquet")
        x = x[x.trade_date < pd.Timestamp("2026-10-16")].copy()
        bad = []
        for r in x.itertuples():
            i = p.dates.get_loc(r.trade_date) + 1
            y = p.ret[i - 60 : i, p.cols[r.symbol]]
            bad.append(len(y) != 60 or not np.isfinite(y).all() or abs(y).max() > 0.45)
        x["excluded"] = bad
        x = x[x.trade_date.isin(x.loc[x.excluded, "trade_date"])].copy()
        inputs = rescore(
            engine,
            root,
            batch,
            x[["trade_date", "symbol", "rank", "oracle_rank", "long_probability"]],
            {},
            None,
            return_inputs=True,
        )
        keys = ["trade_date", "symbol"]

        def compare(df, field, x=x, keys=keys):
            check = df.merge(x, on=keys, validate="1:1", suffixes=("", "_old"))
            if len(check) != len(x):
                raise ValueError("Source changed")
            np.testing.assert_allclose(check[field], check[field + "_old"], rtol=0, atol=1.0e-9)

        compare(inputs, "ev")
        compare(score(root, inputs), "p2_score")
        ok = inputs.merge(x[keys + ["excluded"]], on=keys, validate="1:1")
        new = score(root, ok[~ok.excluded])[keys + ["p2_score"]].rename(columns={"p2_score": "adjusted"})
        rows.append(x[keys + ["excluded", "p2_score"]].merge(new, on=keys, how="left", validate="1:1").assign(arm=arm))
        print(arm, len(x), sum(bad), flush=True)
    engine.dispose()
    pd.concat(rows).to_csv(DOC / "eligibility.csv", index=False)


if __name__ == "__main__":
    with threadpool_limits(limits=2):
        main()
