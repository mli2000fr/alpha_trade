"""Pair E57 outcomes on identical dates and measure overlap in the pilots' actual proposals."""

import json
from hashlib import sha256
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from scripts.research.us_e57_inputs import DOC, OUT, e56
from scripts.research.us_e57_pilots import check, schedules


def summary(runs):
    rows = []
    for (arm, period), group in runs[runs.period.isin(["winter_spring", "summer", "warm"])].groupby(["arm", "period"]):
        day = "pilot_start" if period == "warm" else "start"
        matrix = group.pivot(index=day, columns=["schedule", "mode"], values="end")
        if matrix.isna().any().any():
            raise ValueError("Unpaired portfolios")
        for (schedule, mode), g in group.groupby(["schedule", "mode"]):
            x = matrix[schedule, mode]
            delta = x - matrix["original4", "split"]
            reference = x - matrix["original4", mode]
            rows.append(
                {
                    "arm": arm,
                    "period": period,
                    "mode": mode,
                    "schedule": schedule,
                    "n": len(g),
                    "median": x.median(),
                    "min": x.min(),
                    "max": x.max(),
                    "sd": x.std(ddof=0),
                    "positive": (x > 100000).sum(),
                    "idle": g.buys.eq(0).sum(),
                    "median_buys": g.buys.median(),
                    "exposure": g.exposure.median(),
                    "median_dd": g.dd.median(),
                    "wins_e55": (delta > 0).sum(),
                    "median_delta_e55": delta.median(),
                    "wins_original_same_rule": (reference > 0).sum(),
                    "median_delta_same_rule": reference.median(),
                }
            )
    return pd.DataFrame(rows)


def overlap(signals):
    rows = []
    for (arm, name), data in signals.groupby(["arm", "schedule"]):
        active = data[data.active > 0]
        rows.append(
            {
                "arm": arm,
                "schedule": name,
                "pilots": data.pilots.iloc[0],
                "observed": len(data),
                "days_proposing": len(active),
                "mean_distinct": active.distinct.mean(),
                "mean_voting": active.active.mean(),
                "fraction_pairs_identical": data.matching.sum() / data.pairs.sum(),
                "unanimous": active.agreement.eq(1).sum(),
                "broad": active.agreement.ge(0.75).sum(),
                "starts": " ".join(map(str, schedules()[name])),
            }
        )
    return pd.DataFrame(rows)


def graphic(runs):
    frame = runs.query("arm=='E49' and bp==8 and period=='continuous'")
    fig, (a, b) = plt.subplots(1, 2, figsize=(12, 5.5))
    fig.subplots_adjust(left=0.085, right=0.97, bottom=0.2, top=0.74, wspace=0.27)
    fig.suptitle("E57   |   Nombre de pilotes et dates de lancement", fontsize=18, fontweight="bold", y=0.96)
    styles = [
        ("Départs consécutifs", ["daily4", "daily8", "daily12", "span20"], "#007966", "o"),
        ("Répartis sur 20 séances", ["span4", "span8", "span12", "span20"], "#5852a6", "s"),
        ("Dates d’origine conservées", ["original4", "nested8", "nested12", "span20"], "#c05f23", "^"),
    ]
    for ax, mode, title, field in [
        (a, "split", "E55 · Capital final en milliers de dollars", "end"),
        (b, "strict", "E56 strict · Séances avec achat", "entry_days"),
    ]:
        y = frame[frame["mode"] == mode].set_index("schedule")[field]
        if field == "end":
            y = y / 1000
            ax.axhline(100, ls="--", lw=1, color="#789")
        else:
            ax.set_ylim(bottom=0, top=28)
        for label, names, color, marker in styles:
            ax.plot([4, 8, 12, 20], y.loc[names], color=color, lw=2, marker=marker, label=label, ms=6)
        ax.set_xticks([4, 8, 12, 20])
        ax.set_title(title, loc="left", fontsize=11, fontweight="bold")
        ax.set_xlabel("Nombre de pilotes")
        ax.grid(axis="y", alpha=0.22)
        ax.spines[["top", "right", "left"]].set_visible(False)
    fig.legend(*a.get_legend_handles_labels(), loc="upper center", bbox_to_anchor=(0.5, 0.9), frameon=False, ncol=3)
    fig.text(
        0.5,
        0.044,
        "E49 du 5 janvier au 16 octobre 2026   •   100 000 $ au départ   •   À 20 pilotes, les trois calendriers sont identiques.",
        ha="center",
        fontsize=9.5,
    )
    fig.savefig(DOC / "e57.png", dpi=140)
    plt.close(fig)


def main():
    exports = {}
    for name in ("runs", "equity", "diversity", "omissions"):
        frames = []
        for arm in ("E49", "hybrid"):
            df = pd.read_csv(OUT / f"{arm}_{name}.csv", float_precision="round_trip")
            if name == "runs":
                check(df, arm)
            frames.append(df)
        exports[name] = pd.concat(frames, ignore_index=True)
    exports["comparisons"] = summary(exports["runs"])
    exports["overlap"] = overlap(exports["diversity"])
    for name, data in exports.items():
        data.to_csv(DOC / f"{name}.csv", index=False)
    graphic(exports["runs"])
    files = [
        *DOC.glob("*.csv"),
        DOC / "protocole.md",
        DOC / "complement.md",
        DOC / "e57.png",
        e56.DOC / "manifest.json",
        *Path("scripts/research").glob("us_e57_*.py"),
        *OUT.glob("*.json.gz"),
    ]
    hashes = {p.as_posix(): sha256(p.read_bytes()).hexdigest() for p in sorted(files)}
    (DOC / "manifest.json").write_text(json.dumps({"sha256": hashes}, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
