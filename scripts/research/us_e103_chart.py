"""E103. Reconcile E102's five-session moves with stops and the actual holding period."""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from scripts.research.us_e103_replay import DAY, DOC, SOURCE, e, read


def attribution(panel):
    keys = DAY + ["symbol"]
    ref = panel[panel.arm == "A"][keys + ["qty", "amount", "pnl"]]
    result = panel[panel.arm != "A"].merge(ref, on=keys, suffixes=("", "_ref"), validate="many_to_one")
    result["extra_shares"] = result.qty.fillna(0) - result.qty_ref.fillna(0)
    result["extra_pnl"] = result.pnl - result.pnl_ref
    trials = read("omit_alert")
    result = trials.merge(result, on=keys + ["arm"], how="left", validate="many_to_one")
    if result.pilot.isna().any() or (result.completed >= result.sessions).any():
        raise ValueError("Missing signal attribution")
    result["residual"] = result.effect - result.extra_pnl
    return result


def compare(panel, reference):
    eligible = panel[(panel.arm == "A") & (panel.bp == 8) & (panel.completed <= 35) & panel.qty.notna()].copy()
    eligible["net"] = eligible.pnl / eligible.amount
    cols = ["entry", "symbol"]
    grouped = eligible.groupby(cols, as_index=False).agg(
        fills=("qty", "size"), net=("net", "mean"), last=("exit", "first"), reason=("reason", "first")
    )
    result = reference[reference.buys > 0].merge(grouped, on=cols, how="outer", validate="one_to_one")
    if (
        not result.buys.eq(result.fills).all()
        or result.net.isna().any()
        or not eligible.groupby(cols).exit.nunique().eq(1).all()
    ):
        raise ValueError("E102 overlap mismatch")
    return result.sort_values("entry").reset_index(drop=True)


def signed(v):
    return f"{v:+.2f} %".replace(".", ",").replace("-", "−")


def plot(data, path):
    ink, green, blue, red = "#18334B", "#007369", "#3065A4", "#BA493D"
    with plt.rc_context({"text.color": ink, "font.size": 11}):
        fig, ax = plt.subplots(figsize=(11.8, 5.65))
        fig.subplots_adjust(left=0.208, right=0.96, top=0.72, bottom=0.18)
        fig.text(
            0.04, 0.90, "E103    |    Cinq hausses à cinq séances, quatre ventes sur stop", size=17.5, weight="bold"
        )
        fig.text(
            0.04,
            0.822,
            "Achats du témoin E98-B sous alerte    •    Dernier pilote déjà présent la veille    •    Frais de 0,08 % par côté",
            size=11.5,
        )
        ax.set_xlim(-9.3, 14.2)
        ax.set_ylim(len(data) - 0.45, -0.55)
        ax.axvline(0, color="#A9B6C5", lw=1)
        ax.axis("off")
        for i, row in enumerate(data.itertuples()):
            ax.text(-9.8, i - 0.10, row.symbol, ha="right", weight="bold", size=12)
            ax.text(-9.8, i + 0.24, pd.Timestamp(row.entry).strftime("%d/%m/%Y"), ha="right", color="#526980", size=10)
            for y, v, color in [
                (i - 0.16, row.ret * 100, blue),
                (i + 0.16, row.net * 100, green if row.net > 0 else red),
            ]:
                ax.barh(y, v, height=0.255, color=color)
                ax.text(
                    v + (0.20 if v >= 0 else -0.20),
                    y,
                    signed(v),
                    ha="left" if v >= 0 else "right",
                    va="center",
                    color=color,
                    weight="bold",
                    size=10.5,
                )
        fig.text(0.04, 0.101, "■  Variation brute du cours à 5 séances", color=blue, weight="bold", size=10.5)
        fig.text(0.405, 0.101, "■  Gain net à la vente", color=green, weight="bold", size=10.5)
        fig.text(0.65, 0.101, "■  Perte nette à la vente", color=red, weight="bold", size=10.5)
        fig.text(
            0.04,
            0.042,
            "Chaque date et titre compte une fois. Le rendement net suit la durée de détention simulée, qui peut dépasser cinq séances.",
            size=10,
        )
        fig.savefig(path, dpi=135)
        plt.close(fig)


def main():
    report = json.loads((DOC / "review.json").read_bytes())
    for name, value in report["sha256"].items():
        if e.digest(Path(name)) != value:
            raise ValueError(name)
    panel = read("alert_orders")
    data = compare(panel, read("alerts", SOURCE))
    data.to_csv(DOC / "signal_vs_trade.csv", index=False)
    attribution(panel).to_csv(DOC / "attribution.csv", index=False)
    plot(data, DOC / "e103.png")
    files = [
        DOC / "review.json",
        DOC / "signal_vs_trade.csv",
        DOC / "attribution.csv",
        DOC / "e103.png",
        SOURCE / "alerts.csv",
        Path("scripts/research/us_e103_chart.py"),
        Path("tests/test_us_e103_renforcement.py"),
    ]
    for path in files:
        report["sha256"][path.as_posix()] = e.digest(path)
    (DOC / "manifest.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(data.to_string(index=False))


if __name__ == "__main__":
    main()
