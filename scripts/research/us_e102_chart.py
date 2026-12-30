"""Show the five-session means and matched differences. Audit the small alert sample."""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from scripts.research.us_e102_review import DOC, KEY, daily, e, load_panel, read


def alerts():
    x = load_panel()
    rows = x[(x.completed <= 35) & x.widening & x["rank"].notna() & x.r5.notna()]
    same = rows[rows.state == "drop_same"]
    counts = same.groupby(KEY).agg(n=("offset", "size"), buys=("qty", "count"), ret=("r5", "first"))
    all_rows = rows.groupby(KEY).size()
    counts["other_paths"] = all_rows.reindex(counts.index) - counts.n
    links = read("pairs").query("horizon==5 and scope=='alert' and group=='drop_same' and ref=='new'")
    counts["matched_gap"] = links.groupby(KEY).gap.mean()
    ref = read("matched").query("horizon==5 and scope=='alert' and group=='drop_same' and ref=='new'")
    np.testing.assert_allclose(daily(links).mean(), ref["mean"].item())
    return counts.reset_index()


def number(x):
    return f"{x:+.2f}".replace(".", ",").replace("-", "−")


def plot(path):
    groups = ["steady", "drop", "drop_same", "drop_switch"]
    names = [
        "Une voix pendant 4 séances",
        "Plusieurs voix hier, une aujourd’hui",
        "    dont pilote déjà présent hier",
        "    dont pilote différent",
    ]
    ink, teal, blue, grey = "#142e48", "#00756c", "#325d9d", "#60748a"
    data = read("summary").query("scope=='rolling' and horizon==5").set_index("group")
    delta = read("matched").query("scope=='rolling' and horizon==5 and ref=='new'").set_index("group")
    with plt.rc_context({"text.color": ink, "font.size": 11, "ytick.color": ink, "xtick.color": grey}):
        fig, (ax, bx) = plt.subplots(1, 2, figsize=(13.5, 5.6), gridspec_kw={"width_ratios": [1, 1.35]})
        fig.subplots_adjust(left=0.29, right=0.95, top=0.69, bottom=0.245, wspace=0.27)
        fig.text(0.04, 0.90, "E102    |    Une seule proposition d’achat aujourd’hui", weight="bold", size=19)
        fig.text(
            0.04,
            0.815,
            "Variation brute sur cinq séances    •    139 départs glissants    •    Témoin 0 → 0 → 0 → 1  ("
            + f"{int(data.loc['new', 'n']):,}".replace(",", " ")
            + " cas)",
            size=12,
        )
        ax.set_title("Rendement moyen", color=ink, weight="bold", pad=16)
        bx.set_title("Écart au témoin à dates communes", color=ink, weight="bold", pad=16)
        ax.set_xlim(0, 4.4)
        bx.set_xlim(-5.65, 6.55)
        for a in [ax, bx]:
            a.spines[:].set_visible(False)
            a.set_ylim(4.5, -0.5)
            a.tick_params(length=0)
            a.set_yticks([])
        ax.set_xticks([])
        ax.set_yticks(range(5), ["Nouvelle proposition · témoin", *names])
        bx.set_xticks([-4, -2, 0, 2, 4], ["−4", "−2", "0", "+2", "+4"])
        bx.axvline(0, color=grey, linewidth=1)
        for i, k in enumerate(["new", *groups]):
            val = data.loc[k, "mean"] * 100
            color = [grey, blue, teal, teal, teal][i]
            ax.barh(i, val, height=0.48, color=color)
            ax.text(val + 0.09, i, number(val) + " %", weight="bold", va="center", color=color)
            if not i:
                bx.text(0, i, "  Référence", ha="left", va="center", color=grey)
                continue
            row = delta.loc[k]
            bx.plot([row.low * 100, row.high * 100], [i, i], color=color, lw=2.2)
            bx.scatter(row["mean"] * 100, i, s=62, color=color, zorder=3)
            bx.text(4.10, i, number(row["mean"] * 100) + " pt", va="center", color=color, weight="bold")
        fig.text(
            0.04,
            0.093,
            "Chaque point représente un écart moyen en points de pourcentage. Les traits indiquent les intervalles à 95 % par blocs de dix séances.",
            fontsize=10,
        )
        fig.text(
            0.04,
            0.042,
            "Les titres doivent être proposés le même jour sur le même départ. Les deux sous-groupes peuvent partager des dates et des titres.",
            fontsize=10,
        )
        fig.savefig(path, dpi=135)
        plt.close(fig)


def main():
    report = json.loads((DOC / "review.json").read_bytes())
    for name, value in report["sha256"].items():
        if e.digest(Path(name)) != value:
            raise ValueError(name)
    alerts().to_csv(DOC / "alerts.csv", index=False)
    plot(DOC / "e102.png")
    for path in [
        DOC / "review.json",
        DOC / "alerts.csv",
        DOC / "e102.png",
        Path("scripts/research/us_e102_chart.py"),
        Path("tests/test_us_e102_derniere_voix.py"),
    ]:
        report["sha256"][path.as_posix()] = e.digest(path)
    (DOC / "manifest.json").write_text(json.dumps(report, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
