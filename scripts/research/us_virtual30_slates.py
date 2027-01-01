"""Form slates at the close. Personal model feedback uses only matured trades."""

import pandas as pd

from scripts.research.us_virtual30_data import HEADS, KEY, OUT, b, read
from service.q051_paper import e74, e80, e83


def form_slates(x, cal):
    labels = {}
    trajectory = []
    feedback = {}
    result = []
    for j, (day, g) in enumerate(x.groupby("date")):
        i = cal.get_loc(day)
        g = g.sort_values("oracle_rank")
        # The frozen pre-E49 top 179 lacks the next name after each deletion.
        # Empty ranks cannot be traded and do not enter any LONG percentile.
        if len(g) < 179:
            tail = pd.DataFrame(
                [{"date": day, "symbol": f"__empty{k}", "oracle_rank": k} for k in range(len(g) + 1, 180)]
            )
            g = pd.concat([g, tail], ignore_index=True)
        branches, trajectory, trend = e74.select(g, trajectory, j)
        pool = g[g.long_probability.notna() & g.long_auc.ge(0.5)]
        base = pool[pool.long_rank.le(10) & pool.long_probability.gt(0.5)].sort_values("long_rank")
        k = len(base)
        assert k == len(branches["C5"])
        labels[day] = pool.dropna(subset=["long", "available"])[["symbol", "available", "long"]]
        mature = labels.pop(cal[i - 11], None)
        outcomes = {} if mature is None else mature[mature.available <= day].set_index("symbol").long.to_dict()
        adaptive, feedback = e80.select(pool, k, cal[i - 71 : i + 1], feedback, pool.C, outcomes)
        families = e83.select(pool, k, pool.set_index("symbol")[list(e83.NAMES)])
        if k:
            for tag, f in dict(base=base, **branches, **adaptive, **families).items():
                a = f[
                    KEY
                    + [
                        "oracle_rank",
                        "long_probability",
                        "long_model_sha256",
                        "fold_start",
                        "ev",
                        "old_ev",
                        "lost",
                        "long_rank",
                        "e26",
                        "cap33",
                        "pct126",
                        "E42",
                        "E43",
                        *HEADS,
                    ]
                ].copy()
                a["signal"] = tag
                a["trend"] = f.symbol.map(trend)
                a["old_score"] = f.p2_score
                result.append(a)
        if j % 250 == 0:
            print(day, j, k, flush=True)
    slates = pd.concat(result, ignore_index=True)
    return slates


def build():
    x = pd.read_parquet(OUT / "scores.parquet")
    cal = pd.read_parquet(OUT / "close.parquet", columns=["SPY"]).index
    older = read("us_e52_hybride/*/hybrid.parquet").rename(columns={"trade_date": "date"})
    x = x.merge(older[KEY + ["p2_score"]], on=KEY, how="left", validate="1:1")
    risk = pd.read_csv(next(b.RESEARCH.glob("us_e49_univers/*/risk.csv")), parse_dates=["date"])
    x = x.set_index(KEY)
    x.update(risk.set_index(KEY)[["E42", "E43"]])
    x = x.reset_index()
    slates = form_slates(x, cal)
    slates.to_parquet(OUT / "slates.parquet", index=False)
    print(slates.groupby("signal").size())


if __name__ == "__main__":
    build()
