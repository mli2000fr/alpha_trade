"""E104. Compare common-period net accounts and audit prices after the reference exits."""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.ticker import FuncFormatter

from scripts.research.us_e104_replay import DOC, e, read


def followup(z):
    x = z[z.stopped & (z.arm == "A")].copy()
    for field in ("close5", "open11"):
        level = x[field]
        limited = level.isna() | ((field == "close5") & (x.holding_days >= 5))
        x["status_" + field] = np.select(
            [limited, level < x.sale, level > x.buy], ["unavailable", "lower", "recovered"], default="between"
        )
        x["gap_" + field] = ((level - x.sale) / x.buy).mask(limited)
    return x


def money(n):
    return f"{n:,.0f}".replace(",", " ") + " $"


def plot(daily, stops, path):
    ink, green, blue, grey, red = "#15314b", "#00776a", "#375ea1", "#536b80", "#b84035"
    times = daily.pivot(index="date", columns="arm", values="nav")
    times.index = pd.to_datetime(times.index)
    with plt.rc_context({"text.color": ink, "font.size": 11, "ytick.color": grey, "xtick.color": grey}):
        fig, (top, bottom) = plt.subplots(2, 1, figsize=(12, 7.3), gridspec_kw={"height_ratios": [2.4, 1]})
        fig.subplots_adjust(left=0.105, right=0.86, top=0.81, bottom=0.15, hspace=0.58)
        fig.text(0.046, 0.923, "E104    |    Sortir après cinq ou dix séances ?", weight="bold", size=20)
        fig.text(
            0.046,
            0.865,
            "E98-B   •   100 000 $ au départ   •   3 février au 16 octobre 2026   •   0,08 % de frais par côté   •   Même stop de 5 %",
            size=11.5,
        )
        for k, name, color in [("A", "10 séances", green), ("B", "5 séances", blue)]:
            top.plot(times.index, times[k], color=color, lw=2, label=name)
            last = times[k].iloc[-1]
            top.scatter(times.index[-1], last, s=27, color=color, clip_on=False)
            top.annotate(
                money(last),
                (times.index[-1], last),
                xytext=(10, 0),
                textcoords="offset points",
                va="center",
                color=color,
                weight="bold",
                fontsize=12,
            )
        top.set_xlim(times.index.min(), times.index.max())
        top.yaxis.set_major_formatter(FuncFormatter(lambda n, _: money(n)))
        top.xaxis.set_major_locator(mdates.MonthLocator())
        labels = ["janv.", "févr.", "mars", "avr.", "mai", "juin", "juil.", "août", "sept.", "oct.", "nov.", "déc."]
        top.xaxis.set_major_formatter(FuncFormatter(lambda n, _: labels[mdates.num2date(n).month - 1]))
        top.grid(axis="y", color="#dee5eb")
        top.set_axisbelow(True)
        top.spines[:].set_visible(False)
        top.tick_params(length=0, pad=6)
        top.legend(frameon=False, loc="upper left", ncol=2)
        bottom.axis("off")
        counts = stops.status_open11.value_counts()
        n = len(stops) - counts.get("unavailable", 0)
        bottom.set_xlim(0, n)
        bottom.set_ylim(-0.86, 0.68)
        bottom.text(
            0,
            0.62,
            f"Après une vente sur stop, où se situe le cours à l’échéance des dix séances ?   ({n} cas)",
            weight="bold",
            size=12,
        )
        start = 0
        for key, label, color in [
            ("lower", "Sous le prix de vente", red),
            ("between", "Entre vente et achat", grey),
            ("recovered", "Au-dessus du prix d’achat", green),
        ]:
            count = int(counts[key])
            bottom.barh(0, count, left=start, height=0.54, color=color)
            middle = start + count / 2
            bottom.text(middle, 0, str(count), ha="center", va="center", weight="bold", size=14, color="white")
            bottom.text(middle, -0.51, label, ha="center", va="center", size=10.4, color=color, weight="bold")
            start += count
        fig.text(
            0.046,
            0.065,
            "Cours observé à l’ouverture après dix séances complètes. Un stop trop proche de la fin de période est exclu de ce décompte.",
            size=10,
            color=grey,
        )
        fig.savefig(path, dpi=135)
        plt.close(fig)


def main():
    report = json.loads((DOC / "review.json").read_bytes())
    for name, value in report["sha256"].items():
        if e.digest(Path(name)) != value:
            raise ValueError(name)
    stops = followup(read("lots"))
    stops.to_csv(DOC / "after_stop.csv", index=False)
    plot(read("daily").query("offset==20 and bp==8"), stops.query("offset==20 and bp==8"), DOC / "e104.png")
    for path in [
        DOC / "review.json",
        DOC / "after_stop.csv",
        DOC / "e104.png",
        Path("scripts/research/us_e104_chart.py"),
        Path("tests/test_us_e104_stops.py"),
    ]:
        report["sha256"][path.as_posix()] = e.digest(path)
    (DOC / "manifest.json").write_text(json.dumps(report, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
