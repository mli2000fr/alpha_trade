"""E105. Compare net portfolios and show sensitivity to selected decisions."""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.ticker import FuncFormatter

from scripts.research.us_e105_replay import DOC, e, read


def money(n):
    return f"{n:,.0f}".replace(",", " ") + " $"


def plot(daily, sensitivity, path):
    ink, green, blue, grey, red = "#15314b", "#00776a", "#375ea1", "#536b80", "#b84035"
    times = daily.pivot(index="date", columns="arm", values="nav")
    times.index = pd.to_datetime(times.index)
    with plt.rc_context({"text.color": ink, "font.size": 11, "ytick.color": grey, "xtick.color": grey}):
        fig, (top, bottom) = plt.subplots(2, 1, figsize=(12, 8.1), gridspec_kw={"height_ratios": [2.2, 1]})
        fig.subplots_adjust(left=0.105, right=0.86, top=0.81, bottom=0.15, hspace=0.64)
        fig.text(0.046, 0.923, "E105    |    Remonter le stop après la cinquième clôture ?", weight="bold", size=20)
        fig.text(
            0.046,
            0.865,
            "E98-B   •   100 000 $ au départ   •   3 février au 16 octobre 2026   •   0,08 % de frais par côté   •   178 séances",
            size=11.5,
        )
        for k, name, color in [
            ("A", "E98-B   •   Stop initial", blue),
            ("B", "E105-B   •   Stop relevé à −2,5 % si le titre est en gain", green),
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
        top.legend(frameon=False, loc="upper left", ncol=2)
        bottom.axis("off")
        bottom.set_xlim(-9000, 17700)
        bottom.set_ylim(-0.55, 2.7)
        bottom.text(
            -9000,
            3.05,
            "Avance finale d’E105-B sur E98-B une fois les achats suivants recalculés",
            weight="bold",
            size=13,
        )
        bottom.axvline(0, color=grey, lw=0.7)
        for y, title, mask in [
            (2, "Simulation complète", sensitivity.trial.eq("control")),
            (1, "Sans trois achats gagnants¹", sensitivity.trial.eq("skip_three")),
            (
                0,
                "Sans relever le stop de GWRE²",
                sensitivity.trial.eq("skip_stop") & sensitivity.omitted.eq("2026-02-04/GWRE"),
            ),
        ]:
            delta = sensitivity.loc[mask, "vs_A"].item()
            color = green if delta > 0 else red
            bottom.text(-9000, y, title, va="center")
            bottom.barh(y, delta, height=0.5, color=color)
            bottom.text(
                max(0, delta) + 350,
                y,
                ("+" if delta > 0 else "") + money(delta),
                color=color,
                weight="bold",
                va="center",
            )
        fig.text(
            0.046,
            0.054,
            "¹ SHAK le 23 juillet, ATRO le 4 août et TSEM le 10 mars.     ² Achat du 4 février.     Tests de sensibilité choisis après simulation.",
            color=grey,
            size=10,
        )
        fig.savefig(path, dpi=125)
        plt.close(fig)


def fixed_summary(fixed):
    z = fixed[fixed.pnl_A.notna()].copy()
    z["improved"] = z.price_gain.gt(0)
    z["worse"] = z.price_gain.lt(0)
    z["winner_cut"] = z.worse & z.pnl_A.gt(0)
    return (
        z.groupby(["offset", "bp", "arm"])
        .agg(
            closed=("entry", "size"),
            changed=("changed", "sum"),
            improved=("improved", "sum"),
            worse=("worse", "sum"),
            winner_cut=("winner_cut", "sum"),
            mean_price_gain=("price_gain", "mean"),
        )
        .reset_index()
    )


def main():
    report = json.loads((DOC / "sensitivity.json").read_bytes())
    for name, value in report["sha256"].items():
        if e.digest(Path(name)) != value:
            raise ValueError(name)
    fixed_summary(read("fixed_entries")).to_csv(DOC / "fixed_summary.csv", index=False)
    plot(read("daily").query("offset==20 and bp==8"), read("sensitivity").query("bp==8"), DOC / "e105.png")
    for path in [
        DOC / "sensitivity.json",
        DOC / "fixed_summary.csv",
        DOC / "e105.png",
        Path("scripts/research/us_e105_chart.py"),
        Path("tests/test_us_e105_protection.py"),
    ]:
        report["sha256"][path.as_posix()] = e.digest(path)
    (DOC / "manifest.json").write_text(json.dumps(report, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
