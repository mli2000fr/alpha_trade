"""Post-hoc sensitivity to the EXPI / AGNT ticker change. No replacement buys."""

import numpy as np
import pandas as pd

from scripts.research.us_e47_essoufflement import ARMS, DOC, OUT, archive, e
from scripts.research.us_e47_replay import prior, verify

CHANGE = "2026-05-08"


def exclusions(z):
    wrong = (z.symbol.eq("AGNT") & z.entry.lt(CHANGE)) | (z.symbol.eq("EXPI") & z.entry.ge(CHANGE))
    issuer = z.symbol.isin(["AGNT", "EXPI"])
    both = issuer & z[issuer].duplicated("entry", keep=False).reindex(z.index, fill_value=False)
    return {
        "original": pd.Series(False, index=z.index),
        "drop_duplicate": wrong & both,
        "drop_stale": wrong,
        "exclude_pair_day": both,
    }


def evidence(orders):
    lots = orders.query('period=="main" and bp==8 and arm=="E44" and reason=="OPEN"')
    pairs = lots[lots.duplicated(["day", "price"], keep=False)]
    if set(pairs.symbol) != {"EXPI", "AGNT"} or len(pairs) != 2:
        raise ValueError("Check all same-price pairs")
    x = pd.read_parquet(
        archive.BARS[0].parent,
        columns=["date", "symbol", "instrument_id", "open", "close", "volume"],
        filters=[
            ("symbol", "in", ["AGNT", "EXPI"]),
            ("date", ">=", pd.Timestamp("2026-04-08")),
            ("date", "<=", pd.Timestamp("2026-04-22")),
        ],
    )
    p = x.pivot(index="date", columns="symbol", values=["open", "close", "volume"])
    if len(p) != 11 or not p.xs("AGNT", axis=1, level=1).equals(p.xs("EXPI", axis=1, level=1)):
        raise ValueError("Prices do not match")
    x.sort_values(["date", "symbol"]).to_csv(DOC / "duplicate_bars.csv", index=False)
    trades = orders.query('period=="main" and symbol in ["EXPI","AGNT"] and "2026-04-08"<=day<="2026-04-22"')
    trades.to_csv(DOC / "duplicate_orders.csv", index=False)


def main():
    verify()
    evidence(pd.read_csv(OUT / "orders.csv"))
    ref = pd.read_csv(e.e41.e40.REF, index_col=0, parse_dates=True)
    days, pilot, past, initial = e.e41.setup(ref)
    guides = e.e41.guide_path(pilot, past, days, [set() for _ in days])
    first = ref.index.searchsorted(e.START)
    books = prior.snapshots(ref, days, guides, initial, {first})[first]
    z = pd.read_csv(DOC / "proposals.csv", float_precision="round_trip")
    runs = pd.read_csv(DOC / "accounts.csv").query('period=="main"').set_index(["bp", "arm"])
    rows = []
    for mode, mask in exclusions(z).items():
        for arm in ARMS:
            weights = prior.allocate(guides, z, z[arm].mask(mask, 0).to_numpy())
            for bp, book in books.items():
                row, _, events = e.e41.account(days[first:], weights[first:], book, bp, arm)
                if mode == "original":
                    np.testing.assert_allclose(row["end"], runs.at[(bp, arm), "end"], rtol=0, atol=1e-6)
                forbidden = set(zip(z.entry[mask], z.symbol[mask], strict=True))
                if any((o["day"], o["symbol"]) in forbidden for o in events if o["reason"] == "OPEN"):
                    raise ValueError("Excluded purchase")
                rows.append(dict(row, mode=mode, removed=int(mask.sum())))
    a = pd.DataFrame(rows)
    a.to_csv(DOC / "identity.csv", index=False)
    print(
        a[a.arm.isin(["E47", "E44", "E43", "E42", "switch"])]
        .pivot(index=["mode", "bp"], columns="arm", values="end")
        .round(2)
    )


if __name__ == "__main__":
    main()
