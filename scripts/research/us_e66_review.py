"""Audit E66 pairs and report eligibility under the frozen protocol."""

import json
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from scripts.research import us_e66_allocation as sizing
from scripts.research.us_e66_allocation import ARMS, DOC, OUT, cap
from scripts.research.us_e66_history import E59, HIGH, LOW, old


def collect(name):
    x = pd.concat([pd.read_csv(OUT / f"{s}_{name}.csv") for s in cap.LISTS], ignore_index=True)
    x.to_csv(DOC / (name + ".csv"), index=False)
    return x


def audit(rows, prices, decisions, orders, group):
    keys = [group, "arm", "bp"]
    if prices.positions.max() > 5 or not (decisions.signal < decisions.entry).all():
        raise ValueError("Invalid positions or execution date")
    cols = ["signal", "entry", "symbol", "base", "oracle", "market", "reliability"]
    for _, frame in decisions.groupby(group):
        ref = frame[(frame.arm == "A") & (frame.bp == 8)][cols].reset_index(drop=True)
        for _, z in frame.groupby(["arm", "bp"]):
            pd.testing.assert_frame_equal(ref, z[cols].reset_index(drop=True), check_exact=True)
    np.testing.assert_allclose(decisions.base * decisions.multiplier * decisions.mixed, decisions.target)
    buys = orders[orders.reason == "OPEN"].copy()
    buys["entry"] = buys.day
    matched = buys.merge(decisions, on=[*keys, "entry", "symbol"], how="left", validate="1:1")
    if matched.target.isna().any():
        raise ValueError("Replacement trade")
    checked = rows.set_index(keys, verify_integrity=True).sort_index()
    for name, series in (
        ("buys", buys.groupby(keys).size()),
        ("end", prices.groupby(keys).nav.last()),
        ("proposed", decisions.groupby(keys).size()),
    ):
        pd.testing.assert_series_equal(checked[name], series, check_names=False, atol=1e-6, rtol=0)
    return matched


def compare(runs, history):
    rows = []
    for selection, x in runs.groupby("selection"):
        pairs = x[x.bp == 8].pivot(index=["period", "offset", "start", "last"], columns="arm", values=["dd", "end"])
        if pairs.isna().any().any() or len(pairs) != 147:
            raise ValueError("Unpaired launches")
        for arm in ARMS:
            counts = {}
            for name, periods, n in (
                ("starts", ["continuous", "offset"], 25),
                ("spring", ["winter_spring"], 75),
                ("summer", ["summer"], 45),
            ):
                part = pairs[pairs.index.get_level_values("period").isin(periods)]
                if len(part) != n:
                    raise ValueError("Unexpected window count")
                for metric in ("dd", "end"):
                    delta = part[metric][arm] - part[metric]["A"]
                    counts[name + "_" + metric] = int((delta > 1e-8).sum())
                    counts[name + "_" + metric + "_median"] = delta.median()
            for bp in (8, 18):
                principal = x[(x.bp == bp) & x.period.isin(["continuous", "fresh"])]
                frame = principal.set_index(["period", "arm"], verify_integrity=True)
                base = frame.loc["continuous"]
                r = base.loc[arm]
                fresh = frame.loc["fresh"].end
                winter = history[(history.period == "continuous") & (history.bp == bp)].set_index("arm").stress
                tests = {
                    "better_dd": r.dd > base.loc["A", "dd"],
                    "gain_kept": r.end - cap.TOTAL >= 0.75 * (base.loc["A", "end"] - cap.TOTAL),
                    "beats_B": r.end > base.loc["B", "end"],
                    "beats_constant": r.end > r.constant,
                    "better_fresh": fresh[arm] > fresh["A"],
                    "better_winter": winter[arm] > winter["A"],
                    "majority_dd": counts["starts_dd"] >= 13,
                    "majority_summer": counts["summer_end"] >= 23,
                }
                rows.append(
                    {
                        "selection": selection,
                        "arm": arm,
                        "bp": bp,
                        "end": r.end,
                        "dd": r.dd,
                        "constant": r.constant,
                        "fresh": fresh[arm],
                        "winter_B29": winter[arm],
                        **counts,
                        **tests,
                        "passed": arm not in "AB" and all(tests.values()),
                    }
                )
    result = pd.DataFrame(rows)
    result["eligible"] = result.groupby(["selection", "arm"]).passed.transform("all")
    return result


def chart(modern, hist):
    fig, axes = plt.subplots(1, 2, figsize=(12, 5.1), dpi=140)
    fig.subplots_adjust(left=0.063, right=0.976, bottom=0.18, top=0.72, wspace=0.18)
    fig.text(
        0.035,
        0.91,
        "E66    |    Réduire les achats après une baisse du compte",
        size=17,
        weight="bold",
        color="#162e48",
    )
    fig.text(
        0.035,
        0.845,
        "Trois règles sur sept   •   Base 100 au début de chaque période   •   Frais de 0,08 % à l’achat et à la vente",
        color="#41576a",
        size=11,
    )
    for i, (ax, x, title, start, ticks, labels) in enumerate(
        [
            (
                axes[0],
                modern,
                "E49 · sélection B5 en 2026",
                "2026-01-02",
                ["2026-01-02", "2026-04-01", "2026-07-01", "2026-10-16"],
                ["2 janv.", "1 avr.", "1 juil.", "16 oct."],
            ),
            (
                axes[1],
                hist,
                "B29 · baisse de 2024 à 2025",
                HIGH,
                [HIGH, "2025-01-02", "2025-02-28", LOW],
                ["27 nov.", "2 janv.", "28 févr.", "8 avr."],
            ),
        ]
    ):
        ax.set_title(title, loc="left", size=12, weight="bold", pad=10, color="#162e48")
        ax.axhline(100, ls="--", lw=1, c="#8a9fad")
        for arm, name, color in (
            ("A", "A   Montant habituel", "#203f65"),
            ("B", "B   75 % en permanence", "#b4580a"),
            ("E", "E   Baisse du compte sur 10 séances", "#00867c"),
        ):
            s = x[(x.bp == 8) & (x.arm == arm)].set_index("date").nav
            if i == 0:
                s = pd.concat([pd.Series([cap.TOTAL], index=[start]), s])
            else:
                s = s.loc[HIGH:LOW]
            ax.plot(pd.to_datetime(s.index), s / s.iloc[0] * 100, lw=1.8, color=color, label=name)
        ax.set_xticks(pd.to_datetime(ticks), labels)
        ax.spines[:].set_visible(False)
        ax.grid(axis="y", color="#dce5eb", lw=0.7)
        ax.tick_params(length=0, pad=6, colors="#42576b")
        ax.margins(x=0.01)
    fig.legend(
        *axes[0].get_legend_handles_labels(), loc="lower center", ncol=3, frameon=False, bbox_to_anchor=(0.5, 0.008)
    )
    fig.savefig(DOC / "e66.png")
    plt.close(fig)


def main():
    runs, prices, decisions, orders = map(collect, ["accounts", "equity", "decisions", "orders"])
    history, hist, plans, events = [
        pd.read_csv(DOC / (name + ".csv"))
        for name in ("historical", "historical_equity", "historical_decisions", "historical_orders")
    ]
    main = runs[runs.period == "continuous"]
    actual = audit(main, prices, decisions, orders, "selection")
    actual.to_csv(DOC / "buys.csv", index=False)
    audit(history, hist, plans, events, "period")
    result = compare(runs, history)
    result.to_csv(DOC / "summary.csv", index=False)
    hist = hist[hist.period == "continuous"]
    annual = hist.pivot(index="date", columns=["arm", "bp"], values="nav")
    annual = annual.groupby(annual.index.str[:4]).last()
    (annual / annual.shift(fill_value=cap.TOTAL) - 1).T.to_csv(DOC / "years.csv")
    chart(prices[prices.selection == "B5"], hist)
    parent = json.loads((cap.DOC / "manifest.json").read_bytes())["sha256"]
    upstream = [Path(f) for f in parent if f.endswith(".py")] + [
        cap.DOC / "accounts.csv",
        cap.DOC / "equity.csv",
        cap.source.prior.RANKS,
        cap.source.DOC / "selections.csv",
        cap.engine.SIP,
        *(cap.source.OUT / (s + ".parquet") for s in cap.LISTS),
        *(cap.source.OUT / name for name in cap.source.prior.ARCHIVES),
    ]
    sizing.verified(cap.DOC, upstream)
    files = [
        *upstream,
        sizing.REGIMES,
        E59 / "equity.csv",
        E59 / "proposals.csv",
        old.DOC / "daily.csv",
        old.PANEL,
        *(d / "manifest.json" for d in (cap.DOC, sizing.E61, old.DOC, E59)),
        *Path("scripts/research").glob("us_e66_*.py"),
        Path("tests/test_us_e66_allocation.py"),
        *DOC.glob("*.md"),
        DOC / "e66.png",
        *DOC.glob("*.csv"),
    ]
    manifest = {
        "batch": cap.source.prior.src.e49.BATCH,
        "checks": {
            "modern_runs": len(runs),
            "modern_baselines": len(runs[runs.arm.isin(["A", "B"])]),
            "historical_runs": len(history),
            "historical_reference_curves": 4,
            "eligible_B5": result.loc[result.eligible & (result.selection == "B5"), "arm"].unique().tolist(),
        },
        "sha256": {f.as_posix(): cap.source.digest(f) for f in files},
    }
    (DOC / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(manifest["checks"])


if __name__ == "__main__":
    main()
