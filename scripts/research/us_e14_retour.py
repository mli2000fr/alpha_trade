"""Descriptive frozen-opportunity comparisons on E1-E12. No writes in the old studies."""

import json
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.us_e7_report import bootstrap
from scripts.research.us_e14_panel import DOC, KEY, OUT, data, digest

SOURCES = [
    "1_b29",
    "2_capacity",
    "3_tails",
    "4_rebound",
    "5_iv_spread",
    "6_complementarity",
    "7_calibration",
    "8_collectif",
    "9_hierarchy",
    "10_suivi",
    "11_early",
    "12_regimes",
]
DIR = {i: data.RESEARCH / ("us_e" + name) / ("20261222" if i <= 6 else "20261223") for i, name in enumerate(SOURCES, 1)}
DIR = {i: p.with_name(p.name + ("-v2" if i in (3, 10) else "-v1")) for i, p in DIR.items()}
COLUMNS = ["old_day", "old_summary", "old_e13"]


def opportunities(i, calendar):
    if i == 2:
        x = pd.read_csv(DIR[2] / "decisions.csv", parse_dates=["signal"])
        x = x[(x.bp == 8) & (x.capital == 4000) & x.status.eq("EXECUTED")]
        return x.assign(date=x.signal, symbol=x.new, ret=x.delta_bp / 10000)
    if i in (7, 8, 9):
        name, pick = {7: ("predictions", "shared"), 8: ("slates", "ridge"), 9: ("scores", "hierarchy")}[i]
        x = pd.read_parquet(DIR[i] / (name + ".parquet"))
        return x[x["pick_" + pick].eq(True)].assign(ret=x.net)
    x = pd.read_csv(DIR[i] / ("E1_8_orders.csv" if i == 1 else "orders.csv"), parse_dates=["entry"])
    if i != 1:
        key, arm = ("rule", "events") if i == 3 else ("arm", {10: "adaptive", 11: "e11", 12: "e12"}[i])
        x = x[(x.bp == 8) & x[key].eq(arm)]
    x = x[x.pnl.notna()].copy()
    x["date"] = x.entry.map(calendar.to_series().shift(1))
    x["ret"] = x.pnl / (x.entry_price * x.initial_qty.fillna(x.qty))
    return x


def fixed(i, factors, calendar):
    x = opportunities(i, calendar)
    x = x[x.date.ge("2022-01-01") & x.ret.notna()][[*KEY, "ret"]].merge(factors, on=KEY, how="left", validate="1:1")
    if x[COLUMNS].isna().any().any():
        raise ValueError(f"Unknown decision E{i}")
    f = x[COLUMNS].to_numpy()
    if i == 2:
        f = (f == 1).astype(float)
    obs = pd.DataFrame(f * x.ret.to_numpy()[:, None], columns=["day", "summary", "path"])
    obs["base"] = x.ret
    obs["date"] = x.date
    return obs.groupby("date").mean(), len(x)


def iv(i):
    if i == 6:
        frame = pd.read_parquet(DIR[5] / "candidates.parquet")
        members = pd.read_csv(DIR[6] / "signals.csv", parse_dates=["date"]).set_index("date")
        frame = frame[frame.date.isin(members[members.common].index)]
    else:
        frame = pd.read_parquet(DIR[i] / "panel.parquet")
    if i == 5:
        triples = pd.read_parquet(DIR[5] / "triples_qualified.parquet")
        frame = frame.join(triples.groupby(KEY).spread.mean().rename("last"), on=KEY)
    rows = []
    for date, g in frame.groupby("date"):

        def rank(values):
            return values.rank(pct=True) * 100

        base = rank(-g.ret5)
        if i == 5:
            base = base + rank(-g.iv3)
            today = base + rank(g["last"])
            path = base + rank(g.change)
        else:
            today = base + rank(-g.iv_last)
            path = base + rank(-g.iv3)

        def select(score, group=g):
            return group.assign(signal=score).sort_values(["signal", "symbol"], ascending=[False, True]).head(20)

        a, b = select(today), select(path)
        if i == 6 and set(b.symbol) != set(members.at[date, "IV_symbols"].split()):
            raise ValueError("Changed E6 IV selection")
        if min(a.net10.count(), b.net10.count()) == 20:
            rows.append(
                {
                    "date": date,
                    "day": a.net10.mean(),
                    "path": b.net10.mean(),
                    "overlap": len(set(a.symbol) & set(b.symbol)),
                }
            )
    return pd.DataFrame(rows).set_index("date"), len(rows) * 20


def main():
    calendar = pd.read_parquet(data.DATA / "open.parquet").index
    factors = pd.read_parquet(OUT / "panel.parquet", columns=[*KEY, *COLUMNS])
    rows = []
    for i in range(1, 13):
        short = i in (4, 5, 6)
        daily, n = iv(i) if short else fixed(i, factors, calendar)
        dates = calendar[(calendar >= pd.Timestamp("2022-01-03")) & (calendar <= pd.Timestamp("2026-09-30"))]
        if short:
            dates = pd.read_csv(DIR[6] / "signals.csv", parse_dates=["date"]).date
        if not daily.index.isin(dates).all():
            raise ValueError("Unmatched session")
        diff = (daily.path - daily.day).reindex(dates)
        p = bootstrap(diff.to_frame("delta"), 10 if short else 20).p.iloc[0]
        rows.append(
            {
                "experiment": f"E{i}",
                "days": len(daily),
                "observations": n,
                **{k: daily[k].mean() * 10000 for k in ("base", "day", "summary", "path") if k in daily},
                "delta": diff.mean() * 10000,
                "p": p,
            }
        )
        daily.to_csv(OUT / f"return_e{i}.csv")
    result = pd.DataFrame(rows)
    order = result.p.sort_values().index
    result.loc[order, "holm"] = np.minimum(
        1, np.maximum.accumulate(result.p.loc[order].to_numpy() * np.arange(12, 0, -1))
    )
    result.to_csv(DOC / "retour.csv", index=False)
    files = [
        Path(__file__),
        DOC / "protocole.md",
        OUT / "panel.parquet",
        DIR[1] / "E1_8_orders.csv",
        DIR[2] / "decisions.csv",
        DIR[4] / "panel.parquet",
        DIR[5] / "panel.parquet",
        DIR[5] / "candidates.parquet",
        DIR[5] / "triples_qualified.parquet",
        DIR[6] / "signals.csv",
        DIR[7] / "predictions.parquet",
        DIR[8] / "slates.parquet",
        DIR[9] / "scores.parquet",
        *(DIR[i] / "orders.csv" for i in [3, 10, 11, 12]),
    ]
    (OUT / "retour.json").write_text(json.dumps({str(f): digest(f) for f in files}, indent=2))
    print(result.round(4).to_string(index=False))


if __name__ == "__main__":
    main()
