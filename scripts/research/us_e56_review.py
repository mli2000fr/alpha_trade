"""Descriptive E56 checks, account curves and sensitivity to pilot start dates."""

import json
from hashlib import sha256
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

DOC = Path("doc/backtesting/us_e56_collectif_20261227")
PREV = DOC.parent / "us_e55_force_consensus_20261227"


def review_days():
    signals = pd.read_csv(DOC / "signals.csv")
    probes = pd.read_csv(PREV / "probes.csv")
    days = probes[probes.votes.eq(4)].groupby(["arm", "date"]).net.agg(["size", "mean"]).reset_index()
    full = signals[signals.period.eq("continuous")]
    merged = days.merge(full[["arm", "date", "names", "strict", "unanimous"]], on=["arm", "date"], validate="1:1")
    if len(days) != len(merged) or not merged["size"].eq(merged.unanimous).all():
        raise ValueError("Unmatched probe dates")
    merged["block"] = merged.date.ge("2026-06-18").map({True: "late", False: "early"})
    return merged


def starts():
    frame = pd.read_csv(DOC / "runs.csv")
    cold = frame[frame.period.isin(["summer", "winter_spring"])].copy()
    cold["guides"] = "new"
    warm = pd.read_csv(DOC / "warm.csv")
    warm = warm[warm.period.eq("summer")].copy()
    warm["guides"] = "january"
    result = []
    for key, group in pd.concat([cold, warm]).groupby(["period", "arm", "guides"]):
        ends = group.pivot(index="start", columns="mode", values="end")
        if ends.isna().any().any():
            raise ValueError("Not paired")
        for mode, values in ends.items():
            same = group[group["mode"] == mode]
            result.append(
                {
                    "period": key[0],
                    "arm": key[1],
                    "guides": key[2],
                    "mode": mode,
                    "n": len(values),
                    "positive": (values > 100000).sum(),
                    "idle": same.buys.eq(0).sum(),
                    "median": values.median(),
                    "p10": values.quantile(0.1),
                    "exposure": same.exposure.median(),
                    "wins_e55": (values > ends.split).sum(),
                    "delta_e55": (values - ends.split).median(),
                }
            )
    return pd.DataFrame(result)


def graphic():
    styles = {
        "split": ("E55 · Deux tailles", "#566780"),
        "strict": ("E56 · Unanimité de la liste", "#007762"),
        "broad": ("E56 · Seuil de 75 %", "#bc641c"),
    }
    nav = pd.read_csv(DOC / "equity.csv", parse_dates=["date"])
    nav = nav.query("period=='continuous' and arm=='E49'").pivot(index="date", columns="mode", values="nav") / 1000
    pilots = pd.read_csv(DOC / "pilot_starts.csv", parse_dates=["pilot_start"])
    pilots = pilots.query("arm=='E49'").pivot(index="pilot_start", columns="mode", values="end") / 1000
    fig, (a, b) = plt.subplots(1, 2, figsize=(12, 5.25), gridspec_kw={"width_ratios": [1.25, 1]})
    fig.subplots_adjust(left=0.07, right=0.98, bottom=0.2, top=0.74, wspace=0.16)
    fig.suptitle(
        "E56   |   L’accord des quatre pilotes dépend de leur histoire", fontsize=17, y=0.96, fontweight="bold"
    )
    for mode, (label, color) in styles.items():
        a.plot(nav.index, nav[mode], label=label, color=color, lw=2.3 if mode == "strict" else 1.4)
        b.plot(pilots.index, pilots[mode], color=color, lw=1, marker="o", ms=4)
    for ax in (a, b):
        ax.grid(axis="y", alpha=0.22)
        ax.axhline(100, lw=1, ls="--", color="#789")
        ax.spines[["top", "right", "left"]].set_visible(False)
        ax.xaxis.set_major_formatter(matplotlib.dates.DateFormatter("%d/%m"))
    a.xaxis.set_major_locator(matplotlib.dates.MonthLocator(interval=2))
    b.xaxis.set_major_locator(matplotlib.dates.WeekdayLocator(byweekday=matplotlib.dates.MO))
    a.set_title("Capital du 5 janvier au 16 octobre", loc="left", fontsize=11, fontweight="bold")
    b.set_title("Capital final selon le départ des pilotes¹", loc="left", fontsize=11, fontweight="bold")
    a.set_ylabel("Milliers de dollars")
    fig.legend(*a.get_legend_handles_labels(), loc="upper center", bbox_to_anchor=(0.5, 0.9), frameon=False, ncol=3)
    fig.text(
        0.5, 0.086, "E49   •   2026   •   100 000 $ au départ   •   Frais de 0,08 % par achat et par vente", ha="center"
    )
    fig.text(
        0.5,
        0.032,
        "¹ Chaque point à droite représente un compte neuf du 18 juin au 16 octobre. Seule la date de départ des pilotes change.",
        ha="center",
        fontsize=9,
    )
    fig.savefig(DOC / "e56.png", dpi=135)
    plt.close(fig)


def main():
    review_days().to_csv(DOC / "probe_days.csv", index=False)
    starts().to_csv(DOC / "starts.csv", index=False)
    graphic()
    files = [
        *DOC.glob("*.csv"),
        DOC / "protocole.md",
        DOC / "complement.md",
        DOC / "e56.png",
        PREV / "manifest.json",
        *Path("scripts/research").glob("us_e56_*.py"),
    ]
    hashes = {p.as_posix(): sha256(p.read_bytes()).hexdigest() for p in sorted(files)}
    (DOC / "manifest.json").write_text(json.dumps({"sha256": hashes}, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
