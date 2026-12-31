"""Audit E26. Check matched starting books and separate exploratory results."""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.ticker import StrMethodFormatter
from sklearn.metrics import roc_auc_score

from scripts.research.us_e19_review import periods
from scripts.research.us_e26_models import MODELS, TARGETS, h
from scripts.research.us_e26_portfolio import (
    ARGS,
    ARMS,
    CFG,
    DOC,
    FEES,
    OUT,
    Book,
    advance,
    bootstrap,
    follow,
    guide_day,
    load,
    old,
    plan,
    ranking,
)


def resets(nav):
    pool = pd.read_parquet(OUT / "pilot.parquet")
    schedule = load()
    first = next(i for i, d in enumerate(schedule) if d.signal >= "2022-01-01")
    days = schedule[first:]
    arms = ["reference", "e25", "e26", "matched"]
    plans = {arm: plan(pool, pool[arm], len(days)) for arm in arms}
    pilot = Book("pilot", CFG, CFG.capital, 0.0008, ARGS.margin_interest_annual)
    books = {bp: Book("account", CFG, 4000, bp / 10000, ARGS.margin_interest_annual) for bp in FEES}
    history = []
    for d in schedule[:first]:
        guide = guide_day(pilot, history, d, ranking(d, pilot)[0])
        for b in books.values():
            advance(b, d, guide)
    rows = []
    dates = nav.index[1:]
    windows = {}
    for period, index in periods(dates):
        if period in ("all", "dec", "q1", "q2"):
            continue
        start = dates.get_loc(index[0]) + int(period in ("decline", "cycle", "rebound"))
        end = dates.get_loc(index[-1]) + 1
        windows.setdefault(start, []).append((period, end))
    for j, d in enumerate(days):
        for bp, book in books.items():
            assert abs(book.nav - nav[f"reference_{bp}"].iloc[j]) < 1e-6
            for period, end in windows.get(j, []):
                for arm in arms:
                    row, _, _ = follow(days[j:end], plans[arm][j:end], book, bp, arm, np.ones(end - j), 0)
                    if arm == "reference":
                        assert abs(row["end"] - nav[f"reference_{bp}"].iloc[end]) < 1e-6
                    rows.append({"period": period, "base": nav.index[j], "last": nav.index[end], **row})
            advance(book, d, plans["reference"][j])
    pd.DataFrame(rows).to_csv(DOC / "reset.csv", index=False)


def graph(nav, annual):
    fig, (ax, bx) = plt.subplots(2, 1, figsize=(10, 7), height_ratios=[1.8, 1], layout="constrained")
    colors = ["#304660", "#c35727", "#008574"]
    for name, label, color in zip(
        ["reference", "e26", "matched"], ["B29", "E26 principal", "Cinq indicateurs réentraînés"], colors, strict=True
    ):
        ax.plot(nav.index, nav[name + "_8"], color=color, lw=1.6, label=label)
    ax.legend(loc="upper left", frameon=False)
    ax.yaxis.set_major_formatter(StrMethodFormatter("{x:,.0f} $"))
    ax.set_title("Capital simulé aux clôtures  •  0,08 % de frais par côté", loc="left", weight="bold")
    x = np.arange(len(annual))
    for i, name in enumerate(["e26", "matched"]):
        y = (annual[name] - annual.reference) * 100
        rects = bx.bar(x + (i - 0.5) * 0.34, y, 0.32, color=colors[i + 1])
        bx.bar_label(rects, labels=[f"{v:+.1f}".replace(".", ",") for v in y], padding=2)
    bx.set_xticks(x, ["2022", "2023", "2024", "2025", "2026 au 1er oct."])
    bx.axhline(0, color="#304660", lw=0.8)
    bx.margins(y=0.25)
    bx.set_title(
        "Écart avec B29 en points de rendement, à portefeuille initial identique chaque année",
        loc="left",
        weight="bold",
        fontsize=12,
    )
    for a in [ax, bx]:
        a.spines[["top", "right", "left"]].set_visible(False)
        a.grid(axis="y", alpha=0.22)
        a.set_axisbelow(True)
    fig.savefig(DOC / "e26.png", dpi=130)
    plt.close(fig)


def review():
    scores = pd.read_parquet(OUT / "scores.parquet")
    p = pd.read_parquet(OUT / "purchases.parquet")
    v = pd.read_csv(DOC / "portfolios.csv")
    fits = pd.read_csv(DOC / "fits.csv", parse_dates=["known"])
    assert len(fits) == 60 and fits.known.dt.year.lt(fits.year).all()
    assert not scores.duplicated(["symbol", "date"]).any()
    assert scores.loc[scores.ready, "age"].between(1, 130).all()
    assert p.loc[~p.ready, ["e26", "matched", "single", "no_cash"]].eq(1).all().all()
    nav = pd.read_csv(OUT / "equity.csv", index_col=0, parse_dates=[0]).loc["2022-01-03":]
    resets(nav)
    reset = pd.read_csv(DOC / "reset.csv")
    annual = reset[reset.period.str.isdigit() & reset.bp.eq(8)].pivot(index="period", columns="arm", values="ret")
    graph(nav, annual)
    periods_out = []
    for period, index in periods(nav.index[1:]):
        start = index[0] if period in ("decline", "cycle", "rebound") else nav.index[nav.index.get_loc(index[0]) - 1]
        periods_out.append(
            {"period": period, "base": start, "last": index[-1], **(nav.loc[index[-1]] / nav.loc[start] - 1).to_dict()}
        )
    pd.DataFrame(periods_out).to_csv(DOC / "periods.csv", index=False)
    ret = nav.pct_change().iloc[1:]
    diff = pd.DataFrame(
        {f"{name}_{bp}": ret[f"{name}_{bp}"] - ret[f"reference_{bp}"] for name in ARMS[1:] for bp in FEES}
    )
    bootstrap(diff, 20).to_csv(DOC / "exploratory.csv", index=False)
    fixed = []
    for bp, g in p.groupby("bp"):
        for arm in ARMS[1:]:
            for f, m in g[g[arm] < 1].groupby(arm):
                fixed.append(
                    {
                        "bp": bp,
                        "arm": arm,
                        "weight": f,
                        "buys": len(m),
                        "closed": m.pnl.count(),
                        "pnl": m.pnl.sum(),
                        "large": m.pnl.ge(0.15 * m.qty * m.entry_price).sum(),
                        "early": (m.reason.str.startswith("STOP") & m.holding_days.lt(3)).sum(),
                    }
                )
    pd.DataFrame(fixed).to_csv(DOC / "fixed.csv", index=False)
    quality = []
    for name, sub in [
        ("oracle", scores),
        ("selected", scores[scores.selected]),
        ("bought", scores.merge(p.loc[p.bp.eq(8), ["symbol", "date"]], on=["symbol", "date"], validate="1:1")),
    ]:
        g = sub[sub.ready & sub.known.notna() & sub.net.notna()]
        for model in MODELS:
            for t in TARGETS:
                y = g[t]
                a = g[model + "_" + t]
                quality.append(
                    {
                        "sample": name,
                        "model": model,
                        "target": t,
                        "n": len(g),
                        "rate": y.mean(),
                        "auc": roc_auc_score(y, a),
                        "brier": ((y - a) ** 2).mean(),
                    }
                )
    pd.DataFrame(quality).to_csv(DOC / "quality.csv", index=False)
    tests = pd.read_csv(DOC / "bootstrap.csv")
    controls = pd.read_csv(DOC / "controls.csv")
    criteria = {
        "paired": bool(tests.loc[tests.block.eq(20), "passed"].all()),
        "random": bool(controls.loc[controls.arm.eq("e26"), "ge"].lt(5).all()),
    }
    for bp, g in v.groupby("bp"):
        z = g.set_index("arm")
        a = z.loc["e26"]
        b = z.loc["reference"]
        criteria.update(
            {
                f"end_{bp}": bool(a.end > z.loc[["reference", "e25", "single"], "end"].max()),
                f"dd_{bp}": bool(a.intraday_dd >= b.intraday_dd),
                f"large_{bp}": bool(a.large >= 0.95 * b.large),
                f"impact_{bp}": bool(p.loc[p.bp.eq(bp), "e26"].lt(1).sum() >= 50),
            }
        )
    files = [
        *sorted(Path("scripts/research").glob("us_e26_*.py")),
        Path("tests/test_us_e26_trimestres.py"),
        old.DOC / "manifest.json",
        DOC / "protocole.md",
        DOC / "e26.png",
        *sorted(DOC.glob("*.csv")),
        *sorted(OUT.glob("*.*")),
    ]
    audit = {
        "passed": all(criteria.values()),
        "criteria": criteria,
        "closed": int(v.closed.sum()),
        "scored": int(scores.ready.sum()),
        "hashes": {str(path): h.digest(path) for path in files},
    }
    (DOC / "manifest.json").write_text(json.dumps(audit, indent=2), encoding="utf-8")


if __name__ == "__main__":
    review()
