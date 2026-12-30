"""Post-hoc control. Shuffle the same number of alerts per quarter on eligible pilot orders."""

import numpy as np
import pandas as pd

from scripts.research.us_e25_portfolio import (
    ARGS,
    CFG,
    DOC,
    FEES,
    OUT,
    Book,
    advance,
    apply,
    follow,
    guide_day,
    load,
    ranking,
)


def controls():
    scores = pd.read_parquet(OUT / "scores.parquet")
    schedule = load()
    first = next(i for i, d in enumerate(schedule) if d.signal >= "2022-01-01")
    days = schedule[first:]
    pilot = Book("pilot", CFG, CFG.capital, 0.0008, ARGS.margin_interest_annual)
    books = {bp: Book("account", CFG, 4000, bp / 10000, ARGS.margin_interest_annual) for bp in FEES}
    history = []
    guides = []
    for j, d in enumerate(schedule):
        g = guide_day(pilot, history, d, ranking(d, pilot)[0])
        if j < first:
            for book in books.values():
                advance(book, d, g)
        else:
            guides.append(g)
    targets = pd.DataFrame(
        [(i, pd.Timestamp(day.signal), s) for i, (day, g) in enumerate(zip(days, guides, strict=True)) for s in g],
        columns=["i", "date", "symbol"],
    )
    pool = targets.merge(scores[scores.eligible], on=["symbol", "date"], validate="1:1")
    rng = np.random.default_rng(252612)
    log = []
    ref = pd.read_csv(DOC / "portfolios.csv").set_index(["arm", "bp"])
    for arm, flag, scale in [("accounts_half", "accounts", 0.5), ("combined", "combined", 0)]:
        quarters = list(pool.groupby(pool.date.dt.to_period("Q")).groups.values())
        for n in range(101):
            mask = pool[flag].to_numpy(copy=True)
            if n:
                for group in quarters:
                    mask[group] = rng.permutation(mask[group])
            flags = {i: set(chunk.symbol) for i, chunk in pool[mask].groupby("i")}
            plan = [apply(g, flags.get(i, set()), scale) for i, g in enumerate(guides)]
            for bp, b in books.items():
                row, _, _ = follow(days, plan, b, bp, arm, np.ones(len(days)), 0)
                if n == 0:
                    assert abs(row["end"] - ref.at[(arm, bp), "end"]) < 1e-6
                log.append({"trial": n, "alerts": mask.sum(), **row})
            if n % 25 == 0:
                print(arm, n, flush=True)
    table = pd.DataFrame(log)
    table.to_csv(OUT / "controls.csv", index=False)
    rows = []
    for (arm, bp), z in table.groupby(["arm", "bp"]):
        base = z.iloc[0]
        other = z.iloc[1:]
        rows.append(
            {
                "arm": arm,
                "bp": bp,
                "alerts": base.alerts,
                "end": base.end,
                "random_median": other.end.median(),
                "random_ge": other.end.ge(base.end).sum(),
                "random_dd_median": other.intraday_dd.median(),
                "random_exposure": other.exposure.median(),
            }
        )
    pd.DataFrame(rows).to_csv(DOC / "controls.csv", index=False)


if __name__ == "__main__":
    controls()
