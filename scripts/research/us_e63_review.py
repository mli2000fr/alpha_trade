"""Audit E63 slates, portfolio robustness, matched trades and historical signal paths."""

import json
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd

from scripts.research import us_e61_review as prior
from scripts.research.us_e62_replay import SIP
from scripts.research.us_e63_selection import ARMS, DOC, OUT, RANKS, digest, old, src

LABELS = [
    "A · E62-F",
    "B · Rang LONG",
    "C · Rang Oracle",
    "D · Double hausse",
    "E · Probabilité",
    "F · 4 horizons",
    "G · Double baisse",
]
COLORS = ["#344c68", "#4d88b0", "#007656", "#aa6b00", "#90539d", "#bf492c", "#56968f"]


def chart(eq, sens):
    fig, (a, b) = prior.plt.subplots(2, 1, figsize=(12, 8.5), height_ratios=[1.6, 1], layout="constrained")
    fig.suptitle(
        "E63   /   Les trajectoires améliorent-elles la sélection LONG ?", weight="bold", fontsize=17, color="#122c42"
    )
    x = eq.pivot(index="date", columns="arm", values="nav")
    x.index = pd.to_datetime(x.index)
    a.set_title(
        "Capital en milliers de dollars   ·   Du 5 janvier au 16 octobre 2026   ·   Frais de 0,08 % par côté",
        loc="left",
        pad=12,
    )
    for k, title, color in zip(ARMS, LABELS, COLORS, strict=True):
        a.plot(
            x.index,
            x[k] / 1000,
            label=title,
            color=color,
            lw=2.6 if k in "AC" else 1.6,
            zorder=5 if k in "AC" else 2,
            ls="--" if k == "A" else "-",
        )
    a.axhline(100, lw=1, color="#697580", ls=":")
    a.set_xticks(
        x.groupby(x.index.month).head(1).index,
        ["Janv.", "Févr.", "Mars", "Avr.", "Mai", "Juin", "Juil.", "Août", "Sept.", "Oct."],
    )
    a.margins(x=0.01)
    a.legend(ncol=4, loc="upper center", bbox_to_anchor=(0.5, -0.085), frameon=False)
    b.set_title("Simulations de 40 séances qui terminent devant E62-F", loc="left", pad=12)
    for i, period in enumerate(("winter_spring", "summer")):
        v = sens[sens.period.eq(period)].set_index("arm").loc[list(ARMS[1:])]
        bars = b.bar(
            np.arange(6) + (i - 0.5) * 0.34,
            100 * v.wins / v.n,
            width=0.32,
            color=["#2a6088", "#d57a35"][i],
            label=["Janvier à juin", "Juin à octobre"][i],
        )
        b.bar_label(bars, labels=[f"{t.wins}/{t.n}" for t in v.itertuples()], padding=3, fontsize=10)
    b.set_ylim(0, 83)
    b.axhline(50, lw=1, color="#657280", ls="--")
    b.set_xticks(np.arange(6), LABELS[1:])
    b.set_yticks([0, 25, 50, 75], ["0 %", "25 %", "50 %", "75 %"])
    b.legend(ncol=2, loc="upper center", bbox_to_anchor=(0.5, -0.12), frameon=False)
    for ax in (a, b):
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0, pad=7, colors="#425469")
        ax.grid(axis="y", color="#e2e8ee", lw=0.8)
        ax.set_axisbelow(True)
    fig.savefig(DOC / "e63.png", dpi=125)
    prior.plt.close(fig)


def trades(slates):
    x = prior.trades(prior.collect("orders"), prior.collect("proposals"))
    keys = ["arm", "signal", "symbol"]
    slates = slates.rename(columns={"trade_date": "signal"})
    x = x.merge(slates, on=keys, how="left", validate="1:1", suffixes=("", "_slate"))
    ref = slates[slates.arm.eq("A")].set_index(keys[1:]).index
    if x.long_rank.isna().any() or x.weak.any() or not x.new.eq(~x.set_index(keys[1:]).index.isin(ref)).all():
        raise ValueError("Invalid E63 selection membership")
    np.testing.assert_allclose(x.score, x.long_probability, rtol=0, atol=1e-12)
    x = x.drop(columns=["long_probability", "new_slate", "oracle_rank_slate"])
    paths = pd.read_csv(DOC / "trajectories.csv").rename(columns={"date": "signal"})
    x = x.merge(paths[["signal", "symbol", "slope_long5", "slope_oracle5", "slope_prob5"]], on=keys[1:], validate="m:1")
    ref = x[x.arm.eq("A")].set_index(["entry", "symbol"]).index
    x["same_buy"] = x.set_index(["entry", "symbol"]).index.isin(ref)
    bars = pd.read_parquet(OUT / "bars.parquet", columns=["date", "symbol", "volume"])
    bars["entry"] = bars.date.dt.strftime("%Y-%m-%d")
    x = x.merge(bars.drop(columns="date"), on=["entry", "symbol"], how="left", validate="m:1")
    if not x.volume.gt(0).all():
        print("Check volume", x[~x.volume.gt(0)][["arm", "entry", "symbol"]])
    return x


def audit():
    runs = prior.collect("runs")
    equity = prior.collect("equity")
    slates = pd.read_csv(DOC / "selections.csv")
    sens = prior.sensitivity(runs)
    checks = prior.decision(runs, sens)
    x = trades(slates)
    main = runs[runs.period.eq("continuous") & runs.bp.eq(8)].set_index("arm")
    np.testing.assert_array_equal(x.groupby("arm").size().reindex(main.index), main.buys)
    if len(runs) != 1050 or len(equity) != 198 * len(ARMS) or len(pd.read_csv(DOC / "omissions.csv")) != 98:
        raise ValueError("Incomplete simulations")
    if pd.read_csv(DOC / "crossings.csv").crossings.sum():
        raise ValueError("Check extreme price movement on held securities")
    summary = (
        x.groupby(["arm", "new", "same_buy"])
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
    ref = pd.read_csv(old.DOC / "equity.csv")
    np.testing.assert_allclose(equity[equity.arm.eq("A")].nav, ref[ref.arm.eq("F")].nav, rtol=0, atol=1e-6)
    for name, frame in (
        ("accounts", runs),
        ("equity", equity),
        ("sensitivity", sens),
        ("trades", x),
        ("summary", summary),
    ):
        frame.to_csv(DOC / (name + ".csv"), index=False)
    chart(equity, sens)
    return checks


def review():
    previous = json.loads((old.DOC / "manifest.json").read_bytes())["sha256"]
    parents = [Path(f) for f in previous if f.endswith(".py")] + [
        SIP,
        RANKS,
        old.DOC / "equity.csv",
        old.DOC / "accounts.csv",
        old.DOC / "selections.csv",
        old.OUT / "F.parquet",
    ]
    if any(digest(f) != previous[f.as_posix()] for f in parents):
        raise ValueError("E62 sources changed")
    with patch.multiple(prior, DOC=DOC, OUT=OUT, ARMS=ARMS):
        checks = audit()
    files = [
        *parents,
        *Path("scripts/research").glob("us_e63_*.py"),
        Path("tests/test_us_e63_trajectoires.py"),
        src.e49.ROOT / "protocol.json",
        DOC / "protocole.md",
        DOC / "e63.png",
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
