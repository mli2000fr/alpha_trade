"""E106. Plot portfolio paths and paired comparisons."""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.ticker import FuncFormatter

from scripts.research.us_e106_replay import DOC, e, read


def money(n):
    return f"{n:,.0f}".replace(",", " ") + " $"


def plot(daily, pairs, path):
    ink, green, blue, grey, red = "#15314b", "#00776a", "#375ea1", "#536b80", "#b84035"
    times = daily.pivot(index="date", columns="arm", values="nav")
    times.index = pd.to_datetime(times.index)
    with plt.rc_context({"text.color": ink, "font.size": 11, "ytick.color": grey, "xtick.color": grey}):
        fig, (top, bottom) = plt.subplots(2, 1, figsize=(12, 8.1), gridspec_kw={"height_ratios": [2.2, 1]})
        fig.subplots_adjust(left=0.105, right=0.86, top=0.81, bottom=0.15, hspace=0.64)
        fig.text(0.046, 0.923, "E106    |    Quand réinvestir après une vente anticipée ?", weight="bold", size=20)
        fig.text(
            0.046,
            0.865,
            "E98-B   •   100 000 $ au départ   •   3 février au 16 octobre 2026   •   0,08 % de frais par côté   •   178 séances",
            size=11.5,
        )
        for k, name, color in [
            ("C", "E106-C · Attente", red),
            ("A", "E98-B · Témoin", blue),
            ("B", "E105-B · Réinvestissement", green),
        ]:
            top.plot(times.index, times[k], color=color, lw=2, label=name)
            last = times[k].iloc[-1]
            top.scatter(times.index[-1], last, s=27, color=color, clip_on=False)
            top.annotate(
                money(last),
                (times.index[-1], last),
                xytext=(10, {"A": 5, "B": 0, "C": -5}[k]),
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
        top.legend(frameon=False, loc="upper left", ncol=3, fontsize=10)
        bottom.axis("off")
        bottom.set_xlim(0, 139)
        bottom.set_ylim(-0.9, 1.08)
        bottom.text(0, 1.08, "Sur 139 départs de 40 séances, quel compte termine devant ?", weight="bold", size=13)
        x = 0
        for count, label, color in [
            (pairs.wins, "Réinvestissement", green),
            (pairs.ties, "Égalité", grey),
            (pairs.losses, "Attente", red),
        ]:
            bottom.barh(0.24, count, left=x, color=color, height=0.71)
            bottom.text(
                x + count / 2, 0.24, str(count), color="white", weight="bold", ha="center", va="center", size=15
            )
            bottom.text(x + count / 2, -0.44, label, ha="center", color=color, weight="bold")
            x += count
        fig.text(
            0.046,
            0.065,
            "Les fenêtres se chevauchent. L’écart médian est nul. Le réinvestissement gagne sur les quatre fenêtres sans chevauchement.",
            size=10.4,
            color=grey,
        )
        fig.savefig(path, dpi=125)
        plt.close(fig)


def main():
    report = json.loads((DOC / "review.json").read_bytes())
    for name, value in report["sha256"].items():
        if e.digest(Path(name)) != value:
            raise ValueError(name)
    pairs = read("paired").query("sessions==40 and bp==8 and arm=='B' and ref=='C'").iloc[0]
    plot(read("daily").query("offset==20 and bp==8"), pairs, DOC / "e106.png")
    for path in (
        DOC / "review.json",
        DOC / "e106.png",
        Path("scripts/research/us_e106_chart.py"),
        Path("tests/test_us_e106_reinvestissement.py"),
    ):
        report["sha256"][path.as_posix()] = e.digest(path)
    (DOC / "manifest.json").write_text(json.dumps(report, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
