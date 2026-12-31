"""E107. Plot portfolio paths and realized replacement profits."""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.ticker import FuncFormatter

from scripts.research.us_e107_replay import DOC, e, history, read


def money(n):
    return f"{n:,.0f}".replace(",", " ") + " $"


def plot(daily, pairs, path):
    ink, green, blue, grey, red = "#15314b", "#00776a", "#375ea1", "#536b80", "#b84035"
    times = daily.pivot(index="date", columns="arm", values="nav")
    times.index = pd.to_datetime(times.index)
    with plt.rc_context({"text.color": ink, "font.size": 11, "ytick.color": grey, "xtick.color": grey}):
        fig, (top, bottom) = plt.subplots(2, 1, figsize=(12, 8.6), gridspec_kw={"height_ratios": [1.65, 1]})
        fig.subplots_adjust(left=0.105, right=0.86, top=0.81, bottom=0.13, hspace=0.56)
        fig.text(
            0.046,
            0.923,
            "E107    |    Faut-il exiger davantage de voix pour remplacer un titre ?",
            weight="bold",
            size=18,
        )
        fig.text(
            0.046,
            0.865,
            "100 000 $ au départ   •   3 février au 16 octobre 2026   •   0,08 % de frais par côté   •   178 séances",
            size=11.5,
        )
        for k, name, color in [
            ("B", "B et C · 3 ou 4 voix minimum", red),
            ("D", "D · Accord en hausse", blue),
            ("A", "A · E105-B", green),
        ]:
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
        top.legend(frameon=False, loc="upper left", ncol=3, fontsize=10)
        trades = pairs.sort_values("pnl", ascending=False, ignore_index=True)
        bottom.set_title("Gains et pertes des 14 remplacements d’E105-B", loc="left", weight="bold", size=13, pad=14)
        bottom.axhline(0, color=grey, lw=0.8)
        bottom.set_axisbelow(True)
        bottom.set_ylim(-1800, 6000)
        bottom.set_yticks([0, 2000, 4000])
        bottom.yaxis.set_major_formatter(FuncFormatter(lambda n, _: money(n)))
        bottom.grid(axis="y", color="#dee5eb")
        bottom.bar(trades.index, trades.pnl, color=[green if x > 0 else red for x in trades.pnl])
        bottom.set_xticks(trades.index, trades.symbol, size=9.4)
        bottom.spines[:].set_visible(False)
        bottom.tick_params(length=0, pad=5)
        for t in trades.iloc[:2].itertuples():
            bottom.text(t.Index, t.pnl + 230, money(t.pnl), weight="bold", size=9.3, color=green, ha="center")
        bottom.text(5, 4620, "INTU et TSEM rapportent 9 310 $ à eux deux.", weight="bold", size=11)
        bottom.text(5, 3400, "Les douze autres achats perdent 179 $ au total.", size=10.4, color=grey)
        fig.text(
            0.046,
            0.044,
            "Les trois variantes filtrent uniquement les places libérées en avance. B et C ont les mêmes opérations sur ce parcours.",
            color=grey,
            size=10.3,
        )
        fig.savefig(path, dpi=125)
        plt.close(fig)


def main():
    report = json.loads((DOC / "sensitivity.json").read_bytes())
    for name, value in report["sha256"].items():
        if e.digest(Path(name)) != value:
            raise ValueError(name)
    pairs = read("replacements").query("offset==20 and bp==8 and arm=='A' and filled")
    series = read("daily").query("offset==20 and bp==8").pivot(index="date", columns="arm", values="nav")
    if not series.B.equals(series.C):
        raise ValueError("Different paths for B and C")
    plot(read("daily").query("offset==20 and bp==8"), pairs, DOC / "e107.png")
    # Exploratory coverage only. Shortlists played no part in the purchase decisions.
    counts = [f"p{i}" for i in range(9, -1, -1)]
    keys = ["offset", "bp", "signal", "date", "symbol"]
    frozen = read("requests", history.DOC).rename(columns={"entry": "date"})
    context = pairs.merge(frozen[keys + counts], on=keys, how="left", validate="one_to_one")
    if context.p0.isna().any() or (context.p0 < context.votes).any():
        raise ValueError("Missing pilot shortlists")
    context.to_csv(DOC / "shortlists.csv", index=False)
    for path in (
        DOC / "sensitivity.json",
        DOC / "e107.png",
        DOC / "shortlists.csv",
        Path("scripts/research/us_e107_chart.py"),
        Path("tests/test_us_e107_remplacement.py"),
    ):
        report["sha256"][path.as_posix()] = e.digest(path)
    (DOC / "manifest.json").write_text(json.dumps(report, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
