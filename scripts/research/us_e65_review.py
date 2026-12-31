"""E65 account checks and paired attribution against the five-slot guide."""

import json
from copy import deepcopy
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd

from scripts.research import us_e64_review as audit
from scripts.research import us_e65_capacity as cap
from scripts.research.us_e65_capacity import ARMS, DOC, LISTS, OUT, settings, source
from scripts.research.us_e65_replay import verify_reference

LABELS = ["A · 5 places", "C · 7 places", "D · 10 places", "E · Réserve", "F · Taille 75 %", "G · Rotation"]
COLORS = ["#173b57", "#488dab", "#ae5239", "#907124", "#087653", "#7a5d89"]


def collect(name):
    parts = []
    for selection in LISTS:
        for arm in ARMS:
            file = OUT / f"{selection}_{arm}_{name}.csv"
            parts.append(pd.read_csv(file).assign(selection=selection, arm=arm))
    return pd.concat(parts, ignore_index=True)


def trades(orders):
    keys = ["selection", "arm", "symbol", "entry"]
    buys = orders[orders.reason.eq("OPEN")].drop(columns="entry").rename(columns={"day": "entry"})
    sales = orders[orders.pnl.notna()][keys + ["day", "reason", "pnl", "holding_days", "replacement"]]
    result = buys[keys + ["price", "qty", "weight"]].merge(sales, how="left", on=keys, validate="1:1")
    if result.pnl.count() != len(sales):
        raise ValueError("Unpaired sales")
    result["net"] = result.pnl / (result.qty * result.price)
    result["large"] = result.net.ge(0.15)
    result["positive"] = result.pnl.gt(0)
    for row in sales[sales.reason.eq("E65_SWITCH")].itertuples():
        match = buys[
            (buys.selection == row.selection)
            & (buys.arm == row.arm)
            & (buys.entry == row.day)
            & (buys.symbol == row.replacement)
        ]
        if len(match) != 1 or row.arm != "G" or not 2 <= row.holding_days < 10:
            raise ValueError("Unpaired switch")
    quality = pd.read_csv(source.OUT / "quality.csv")
    result = result.merge(quality, on=["entry", "symbol"], how="left", validate="m:1")
    if result.method.isna().any():
        raise ValueError("Unpriced entry")
    result["daily"] = result.method.str.startswith("DAILY")
    return result


def chart(eq, summary):
    fig, (a, b) = audit.core.plt.subplots(2, 1, figsize=(11.5, 8), height_ratios=[1.6, 1], layout="constrained")
    fig.suptitle(
        "E65   /   Combien de places pour la sélection Oracle B5 ?", weight="bold", fontsize=17, color="#16344a"
    )
    a.set_title(
        "Capital en milliers de dollars   ·   Du 5 janvier au 16 octobre 2026   ·   0,08 % de frais par côté",
        loc="left",
        pad=12,
    )
    x = eq[eq.selection.eq("B5")].pivot(index="date", columns="arm", values="nav")
    x.index = pd.to_datetime(x.index)
    for arm, label, color in zip(ARMS, LABELS, COLORS, strict=True):
        a.plot(
            x.index,
            x[arm] / 1000,
            color=color,
            label=label,
            lw=2.5 if arm in "AF" else 1.6,
            zorder=4 if arm in "AF" else 2,
        )
    a.axhline(100, lw=1, color="#596975", ls=":")
    a.set_xticks(
        x.groupby(x.index.month).head(1).index,
        ["Janv.", "Févr.", "Mars", "Avr.", "Mai", "Juin", "Juil.", "Août", "Sept.", "Oct."],
    )
    a.margins(x=0.01)
    a.legend(ncol=3, loc="upper center", bbox_to_anchor=(0.5, -0.075), frameon=False)
    b.set_title(
        "Pire recul depuis un sommet en séance   ·   Plus la barre est courte, plus le recul est faible",
        loc="left",
        pad=13,
    )
    series = summary[summary.selection.eq("B5")].set_index("arm").loc[list(ARMS)]
    bars = b.bar(np.arange(6), -series.dd8 * 100, color=COLORS, width=0.65)
    b.bar_label(bars, labels=[f"{100 * v:.2f} %".replace(".", ",") for v in series.dd8], padding=4)
    b.set_xticks(np.arange(6), LABELS)
    b.set_ylim(0, 27)
    b.set_yticks([0, 5, 10, 15, 20, 25], ["0 %", "5 %", "10 %", "15 %", "20 %", "25 %"])
    for ax in (a, b):
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0, pad=7, colors="#425469")
        ax.grid(axis="y", color="#e2e8ee", lw=0.8)
        ax.set_axisbelow(True)
    fig.savefig(DOC / "e65.png", dpi=126)
    audit.core.plt.close(fig)


def rotation_audit(metrics):
    """Matched three-session forks after observation. Suppress further new entries in both branches."""
    m, dates, _, paths = cap.load()
    rows = []
    for selection in LISTS:
        days = cap.prepare(m, dates, paths, selection)
        plans = cap.guides(days, "A")
        book = cap.Book("account", settings("G"), cap.TOTAL, 0.0008, 0.065)
        book.mixed.observe(book, days[0].spy_open, {})
        count = 0
        for i, (d, plan) in enumerate(zip(days, plans, strict=True)):
            previous = book
            k = len(book.orders)
            book, _ = cap.settle(book, d, plan, "G", ())
            book.mixed.observe(book, d.spy, {s: d.tape[s][-1, 2] for s in book.held})
            if previous is book:
                continue
            count += 1
            sale = book.orders[k]
            old, new = sale["symbol"], sale["replacement"]
            if i + 2 >= len(days):
                continue
            branches = {"keep": previous, "switch": deepcopy(book)}
            for label, branch in branches.items():
                for day in days[i + int(label == "switch") : i + 3]:
                    branch.settle(*day.inputs, {})
                    branch.mixed.observe(branch, day.spy, {s: day.tape[s][-1, 2] for s in branch.held})
            delta = branches["switch"].nav - branches["keep"].nav
            rows.append(
                {
                    "selection": selection,
                    "day": d.day,
                    "old": old,
                    "new": new,
                    "keep": previous.nav,
                    "switch": branches["switch"].nav,
                    "gap": delta,
                }
            )
        ref = metrics[(metrics.selection == selection) & (metrics.arm == "G")].iloc[0]
        np.testing.assert_allclose(book.nav, ref.continuous8, atol=1e-6, rtol=0)
        if count != ref.rotations:
            raise ValueError("Rotation control mismatch")
    pd.DataFrame(rows).to_csv(DOC / "rotation.csv", index=False)


def review():
    verify_reference()
    runs = collect("runs")
    equity = collect("equity")
    orders = collect("orders")
    tickets = pd.read_csv(DOC / "opportunities.csv")
    x = trades(orders)
    if len(runs) != 3600 or len(equity) != 198 * 24 or pd.read_csv(DOC / "crossings.csv").crossings.sum():
        raise ValueError("Check replay coverage or price discontinuity")
    omissions = pd.concat([pd.read_csv(OUT / f"{s}_omissions.csv") for s in LISTS], ignore_index=True)
    results, checks = [], {}
    for selection in LISTS:
        r = runs[runs.selection.eq(selection)]
        omitted = omissions[omissions.selection.eq(selection)]
        with patch.object(audit, "ARMS", ARMS):
            result, checks[selection] = audit.comparisons(r, omitted, "A")
        results.append(result.assign(selection=selection))
    keys = ["selection", "arm"]
    main = runs[runs.bp.eq(8) & runs.period.eq("continuous")].set_index(keys)
    metrics = x.groupby(keys).agg(
        actual=("entry", "size"),
        closed=("pnl", "count"),
        positive=("positive", "sum"),
        large=("large", "sum"),
        daily=("daily", "sum"),
        realized=("pnl", "sum"),
    )
    extra = ["buys", "fees", "rotations", "exposure", "full", "mean_positions", "max_positions"]
    result = pd.concat(results, ignore_index=True).set_index(keys).join(main[extra]).join(metrics).reset_index()
    if not result.actual.eq(result.buys).all():
        raise ValueError("Counts differ")
    for row in result.itertuples():
        if row.max_positions > settings(row.arm).positions:
            raise ValueError("Position limit")
    x = x.merge(
        tickets[tickets.bp.eq(8)][["selection", "symbol", "entry", "reason", "first_missed"]].rename(
            columns={"reason": "baseline_status"}
        ),
        on=["selection", "symbol", "entry"],
        how="left",
        validate="m:1",
    )
    if x.baseline_status.isna().any():
        raise ValueError("Unknown opportunity")
    for name, frame in (
        ("summary", result),
        ("accounts", runs),
        ("trades", x),
        ("equity", equity),
        ("orders", orders),
        ("omissions", omissions),
    ):
        frame.to_csv(DOC / (name + ".csv"), index=False)
    rotation_audit(result)
    chart(equity, result)
    archive = json.loads((source.DOC / "manifest.json").read_bytes())["sha256"]
    parents = [
        source.DOC / "accounts.csv",
        source.DOC / "equity.csv",
        source.DOC / "selections.csv",
        source.prior.RANKS,
        audit.engine.SIP,
        *(source.OUT / (s + ".parquet") for s in LISTS),
        *(source.OUT / name for name in source.prior.ARCHIVES),
    ]
    parents.extend(Path(f) for f in archive if f.endswith(".py"))
    if any(source.digest(f) != archive[f.as_posix()] for f in parents):
        raise ValueError("Changed inputs")
    files = [
        *parents,
        *Path("scripts/research").glob("us_e65_*.py"),
        Path("tests/test_us_e65_capacite.py"),
        Path("backtesting/winner_pilot_book.py"),
        Path("backtesting/winner_mixed.py"),
        DOC / "protocole.md",
        DOC / "e65.png",
        *DOC.glob("*.csv"),
    ]
    manifest = {
        "batch": source.prior.src.e49.BATCH,
        "checks": checks,
        "sha256": {f.as_posix(): source.digest(f) for f in files},
    }
    (DOC / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(result.loc[result.eligible, keys])


if __name__ == "__main__":
    review()
