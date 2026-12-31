"""Audit E62 against E61, including the uncapped 50/50 ranking as a paired comparator."""

import json
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd

from scripts.research import us_e61_review as prior
from scripts.research.us_e62_replay import SIP
from scripts.research.us_e62_selection import ARMS, DOC, OUT, inputs

LABELS = ["A · Top 10", "B · Top 15", "C · Top 20", "D · Top 25", "E · Deux places", "F · Rangs combinés"]
COLORS = ["#4c6077", "#136fc0", "#007962", "#bf501d", "#8a589d", "#9a7104"]


def chart(eq, sens):
    fig, (a, b) = prior.plt.subplots(2, 1, figsize=(11, 8), height_ratios=[1.55, 1], layout="constrained")
    fig.suptitle("E62   /   Jusqu’où élargir le classement LONG ?", weight="bold", fontsize=18, color="#122c42")
    x = eq.pivot(index="date", columns="arm", values="nav")
    x.index = pd.to_datetime(x.index)
    a.set_title(
        "Capital en milliers de dollars   ·   Du 5 janvier au 16 octobre 2026   ·   Frais de 0,08 % par côté",
        loc="left",
        pad=12,
    )
    for k, title, color in zip(ARMS, LABELS, COLORS, strict=True):
        a.plot(
            x.index, x[k] / 1000, label=title, color=color, lw=2 if k in "AF" else 1.65, ls="--" if k == "A" else "-"
        )
    a.axhline(100, lw=1, color="#697580", ls=":")
    a.set_xticks(
        x.groupby(x.index.month).head(1).index,
        ["Janv.", "Févr.", "Mars", "Avr.", "Mai", "Juin", "Juil.", "Août", "Sept.", "Oct."],
    )
    a.margins(x=0.01)
    a.legend(ncol=3, loc="upper center", bbox_to_anchor=(0.5, -0.085), frameon=False)
    b.set_title("Part des simulations de 40 séances qui terminent devant le top 10", loc="left", pad=12)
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
    b.set_ylim(0, 110)
    b.axhline(50, lw=1, color="#657280", ls="--")
    b.set_xticks(np.arange(5), LABELS[1:])
    b.set_yticks([0, 25, 50, 75, 100], ["0 %", "25 %", "50 %", "75 %", "100 %"])
    b.legend(ncol=2, loc="upper center", bbox_to_anchor=(0.5, -0.12), frameon=False)
    for ax in (a, b):
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0, pad=7, colors="#425469")
        ax.grid(axis="y", color="#e2e8ee", lw=0.8)
        ax.set_axisbelow(True)
    fig.savefig(DOC / "e62.png", dpi=132)
    prior.plt.close(fig)


def compare(runs, slates):
    old = pd.read_csv(inputs.DOC / "accounts.csv")
    old_slates = pd.read_csv(inputs.DOC / "selections.csv")
    keys = ["period", "start", "last", "offset", "bp"]
    a = runs[runs.arm.eq("A")].set_index(keys).sort_index()
    ref = old[old.arm.eq("A")].set_index(keys).sort_index()
    pd.testing.assert_frame_equal(a, ref, rtol=0, atol=1e-6)
    for k, arm in (("A", "A"), ("F", "B")):
        s = slates[slates.arm.eq(k)].set_index(inputs.KEY)
        r = old_slates[old_slates.arm.eq(arm)].set_index(inputs.KEY)
        if k == "A":
            pd.testing.assert_index_equal(s.index.sort_values(), r.index.sort_values())
        else:
            change = s.index.difference(r.index)
            print("F vs E61-B", len(change), "replacements,", change.get_level_values(0).nunique(), "days")
    diff = runs[runs.arm.eq("F")][keys + ["end"]].merge(
        old[old.arm.eq("B")][keys + ["end"]], on=keys, suffixes=("_F", "_E61B"), validate="1:1"
    )
    if len(diff) != 150:
        raise ValueError("Incomplete paired control")
    diff["gap"] = diff.end_F - diff.end_E61B
    diff.to_csv(DOC / "control.csv", index=False)


def audit():
    runs = prior.collect("runs")
    equity = prior.collect("equity")
    slates = pd.read_csv(DOC / "selections.csv")
    compare(runs, slates)
    sens = prior.sensitivity(runs)
    checks = prior.decision(runs, sens)
    x = prior.trades(prior.collect("orders"), prior.collect("proposals"))
    original = slates.rename(columns={"trade_date": "signal"})
    keys = ["arm", "signal", "symbol"]
    x = x.merge(original[keys + ["long_rank", "long_probability"]], on=keys, how="left", validate="1:1")
    if x.long_rank.isna().any() or not x["new"].eq(x.long_rank.gt(10)).all() or x.weak.any():
        raise ValueError("Invalid admission")
    np.testing.assert_allclose(x.score, x.long_probability, rtol=0, atol=1e-12)
    x["band"] = pd.cut(x.long_rank, [0, 10, 15, 20, 25], labels=["01-10", "11-15", "16-20", "21-25"])
    prices = pd.read_parquet(OUT / "bars.parquet", columns=["date", "symbol", "volume"])
    prices["entry"] = pd.to_datetime(prices.date).dt.strftime("%Y-%m-%d")
    x = x.merge(prices.drop(columns="date"), on=["entry", "symbol"], how="left", validate="m:1")
    x["no_volume"] = ~x.volume.gt(0)
    main = runs[runs.period.eq("continuous") & runs.bp.eq(8)].set_index("arm")
    np.testing.assert_array_equal(x.groupby("arm").size().reindex(main.index), main.buys)
    if len(runs) != 900 or len(equity) != 198 * len(ARMS) or len(pd.read_csv(DOC / "omissions.csv")) != 72:
        raise ValueError("Incomplete simulations")
    summary = (
        x.groupby(["arm", "band"], observed=True)
        .agg(
            buys=("score", "size"),
            closed=("pnl", "count"),
            positive=("positive", "sum"),
            large=("large", "sum"),
            pnl=("pnl", "sum"),
            daily=("daily", "sum"),
            no_volume=("no_volume", "sum"),
        )
        .reset_index()
    )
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
    old = json.loads((inputs.DOC / "manifest.json").read_bytes())["sha256"]
    parents = [inputs.DOC / f for f in ("accounts.csv", "selections.csv")]
    parents.extend([inputs.src.OUT / "ranks.parquet", inputs.OUT / "features.parquet"])
    parents.extend(Path("scripts/research").glob("us_e61_*.py"))
    if any(inputs.digest(f) != old[f.as_posix()] for f in parents):
        raise ValueError("Reference archive changed")
    with patch.multiple(prior, DOC=DOC, OUT=OUT, ARMS=ARMS):
        checks = audit()
    files = [
        SIP,
        *parents,
        *Path("scripts/research").glob("us_e62_*.py"),
        Path("tests/test_us_e62_selection.py"),
        Path("scripts/research/us_e54_consensus.py"),
        Path("scripts/research/us_e52_replay.py"),
        Path("service/q051_paper/virtual_p2.py"),
        Path("modelFactory/oracle_path/p2_predictions.py"),
        inputs.ROOT / "protocol.json",
        inputs.base.DOC / "runs.csv",
        inputs.base.DOC / "eligibility.csv",
        DOC / "protocole.md",
        DOC / "e62.png",
        *DOC.glob("*.csv"),
        *OUT.glob("*.parquet"),
        OUT / "tape.npz",
        OUT / "quality.csv",
    ]
    result = {
        "batch": inputs.src.e49.BATCH,
        "checks": checks,
        "sha256": {f.as_posix(): inputs.digest(f) for f in files},
    }
    (DOC / "manifest.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print({k: [name for name, passed in values.items() if not passed] for k, values in checks.items()})


if __name__ == "__main__":
    review()
