"""Audit E61 trades, summarize launch sensitivity and plot matched comparisons."""

import json
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from scripts.research.us_e61_inputs import DOC, OUT, base, digest, src
from scripts.research.us_e61_selection import ARMS

COLORS = {"A": "#526477", "B": "#08775d", "C": "#346abc", "D": "#b95c25", "E": "#8c469c", "R": "#727749"}


def collect(name):
    return pd.concat([pd.read_csv(OUT / f"{arm}_{name}.csv") for arm in ARMS], ignore_index=True)


def trades(o, t):
    ids = ["arm", "entry", "symbol"]
    buys = o[o.reason.eq("OPEN")][["arm", "day", "symbol", "qty", "price"]].rename(columns={"day": "entry"})
    x = buys.merge(t, on=ids, validate="1:1", how="left")
    closed = o[o.pnl.notna()][ids + ["day", "pnl", "reason"]]
    x = x.merge(closed, on=ids, validate="1:1", how="left")
    if len(closed) != x.pnl.count() or x.score.isna().any():
        raise ValueError("Missing or repeated trade")
    x["gain"] = x.pnl / (x.qty * x.price)
    x["large"] = x.gain.ge(0.15)
    x["weak"] = x.score.le(0.5)
    x["positive"] = x.pnl.gt(0)
    x["daily"] = x.method.str.startswith("DAILY")
    return x


def sensitivity(runs):
    rows = []
    for group, names, n in (
        ("offset", ["continuous", "offset"], 25),
        ("winter_spring", ["winter_spring"], 75),
        ("summer", ["summer"], 45),
    ):
        pairs = runs[runs.period.isin(names) & runs.bp.eq(8)].pivot(
            index=["start", "last"], columns="arm", values="end"
        )
        if pairs.shape != (n, len(ARMS)) or pairs.isna().any().any():
            raise ValueError("Unpaired launches")
        for arm in ARMS:
            diff = pairs[arm] - pairs.A
            rows.append(
                {
                    "period": group,
                    "arm": arm,
                    "n": n,
                    "wins": diff.gt(0).sum(),
                    "profits": pairs[arm].gt(100000).sum(),
                    "median": pairs[arm].median(),
                    "median_gap": diff.median(),
                    "low": diff.min(),
                    "high": diff.max(),
                }
            )
    return pd.DataFrame(rows)


def decision(runs, sens):
    checks = {}
    omit = pd.read_csv(DOC / "omissions.csv")
    for arm in ARMS[1:]:
        c = {}
        for bp in (8, 18):
            r = runs[runs.bp.eq(bp)]
            for period in ("continuous", "reference", "fresh"):
                g = r[r.period.eq(period)].set_index("arm")
                c[period + str(bp)] = bool(g.at[arm, "end"] > g.at["A", "end"])
                if period == "continuous":
                    c["risk" + str(bp)] = bool(g.at[arm, "dd"] >= g.at["A", "dd"])
            o = omit[omit.bp.eq(bp) & omit.origin.eq(arm)].set_index("arm")
            c["omission" + str(bp)] = bool(o.at[arm, "end"] > o.at["A", "end"])
        for t in sens[sens.arm.eq(arm)].itertuples():
            c[t.period] = bool(t.wins > t.n / 2)
        c["eligible"] = all(c.values())
        checks[arm] = c
    return checks


def chart(eq, sens):
    fig, (a, b) = plt.subplots(2, 1, figsize=(11, 8), height_ratios=[1.55, 1], layout="constrained")
    fig.suptitle(
        "E61   /   Combiner Oracle et Per Symbol avant le filtre LONG", weight="bold", fontsize=17, color="#122c42"
    )
    x = eq.pivot(index="date", columns="arm", values="nav")
    x.index = pd.to_datetime(x.index)
    labels = ["A   E49", "B   Seuil 50 %", "C   Sans seuil", "D   Deux places", "E   0 à 2 places", "R   E60"]
    a.set_title(
        "Capital en milliers de dollars   ·   Du 5 janvier au 16 octobre 2026   ·   Frais de 0,08 % par côté",
        loc="left",
        pad=12,
    )
    for k, title in zip(ARMS, labels, strict=True):
        a.plot(
            x.index,
            x[k] / 1000,
            label=title,
            color=COLORS[k],
            lw=2.65 if k in "AB" else 1.65,
            zorder=5 if k == "B" else 2,
            ls="--" if k == "R" else "-",
        )
    a.axhline(100, lw=1, color="#697580", ls=":")
    a.set_xticks(
        x.groupby(x.index.month).head(1).index,
        ["Janv.", "Févr.", "Mars", "Avr.", "Mai", "Juin", "Juil.", "Août", "Sept.", "Oct."],
    )
    a.margins(x=0.01)
    a.legend(ncol=3, loc="upper center", bbox_to_anchor=(0.5, -0.085), frameon=False)
    b.set_title("Part des simulations de 40 séances qui terminent devant E49", loc="left", pad=12)
    for i, period in enumerate(("winter_spring", "summer")):
        v = sens[sens.period.eq(period)].set_index("arm").loc[list(ARMS[1:])]
        bars = b.bar(
            np.arange(5) + (i - 0.5) * 0.33,
            100 * v.wins / v.n,
            width=0.32,
            color=["#2a6088", "#d57a35"][i],
            label=["Janvier à juin", "Juin à octobre"][i],
        )
        b.bar_label(bars, labels=[f"{t.wins}/{t.n}" for t in v.itertuples()], padding=3, fontsize=10)
    b.set_ylim(0, 108)
    b.axhline(50, lw=1, color="#657280", ls="--")
    b.set_xticks(np.arange(5), labels[1:])
    b.set_yticks([0, 25, 50, 75, 100], ["0 %", "25 %", "50 %", "75 %", "100 %"])
    b.legend(ncol=2, loc="upper center", bbox_to_anchor=(0.5, -0.12), frameon=False)
    for ax in (a, b):
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0, pad=7, colors="#425469")
        ax.grid(axis="y", color="#e2e8ee", lw=0.8)
        ax.set_axisbelow(True)
    fig.savefig(DOC / "e61.png", dpi=132)
    plt.close(fig)


def review():
    a = collect("runs")
    main = a[a.period.eq("continuous") & a.bp.eq(8)].set_index("arm")
    eq = collect("equity")
    s = sensitivity(a)
    x = trades(collect("orders"), collect("proposals"))
    pool = pd.read_parquet(
        src.OUT / "ranks.parquet", columns=["date", "symbol", "long_rank", "selected", "long_probability"]
    ).rename(columns={"date": "signal", "selected": "selected_A"})
    x["signal"] = pd.to_datetime(x.signal)
    x = x.merge(pool, on=["signal", "symbol"], how="left", validate="m:1")
    if x.long_rank.isna().any() or not x["new"].eq(~x.selected_A).all():
        raise ValueError("Incorrect E49 membership")
    np.testing.assert_allclose(x.score, x.long_probability, rtol=0, atol=1e-12)
    x = x.drop(columns="long_probability")
    summary = (
        x.groupby(["arm", "new", "weak"])
        .agg(
            buys=("score", "size"),
            closed=("pnl", "count"),
            positive=("positive", "sum"),
            large=("large", "sum"),
            pnl=("pnl", "sum"),
            daily=("daily", "sum"),
        )
        .reset_index()
    )
    np.testing.assert_array_equal(x.groupby("arm").size().reindex(main.index), main.buys)
    if len(a) != 900 or len(eq) != 198 * len(ARMS):
        raise ValueError("Incomplete E61 run")
    for name, frame in (("accounts", a), ("equity", eq), ("sensitivity", s), ("trades", x), ("summary", summary)):
        frame.to_csv(DOC / (name + ".csv"), index=False)
    chart(eq, s)
    checks = decision(a, s)
    files = [
        *Path("scripts/research").glob("us_e61_*.py"),
        Path("tests/test_us_e61_selection.py"),
        Path("scripts/research/us_e60_regimes.py"),
        Path("scripts/research/us_e54_consensus.py"),
        Path("scripts/research/us_e52_replay.py"),
        src.e49.ROOT / "protocol.json",
        src.OUT / "ranks.parquet",
        base.DOC / "runs.csv",
        base.DOC / "eligibility.csv",
        DOC / "protocole.md",
        DOC / "e61.png",
        *DOC.glob("*.csv"),
        *OUT.glob("*.parquet"),
        OUT / "tape.npz",
        OUT / "quality.csv",
    ]
    result = {"batch": src.e49.BATCH, "checks": checks, "sha256": {f.as_posix(): digest(f) for f in files}}
    (DOC / "manifest.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print({k: [name for name, passed in values.items() if not passed] for k, values in checks.items()})


if __name__ == "__main__":
    review()
