"""Audit past-only selection memory, summarize secondary alert behavior and draw E59."""

import json
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter

from scripts.research import us_e59_confiance as e


def audit_memory():
    cols = ["date", "identity", "version", "selected", "net", "available", "prior", "long_probability"]
    for n in (20, 60):
        cols.extend(f"{k}_{measure}{n}" for k in ("ticker", "version") for measure in ("n", "brier_diff"))
    data = pd.read_parquet(e.CANDIDATES, columns=cols).sort_values("date").reset_index(drop=True)
    dates = pd.DatetimeIndex(data.date.unique())
    t = dates.get_indexer(data.date)
    y = data.net.gt(0).to_numpy(float)
    cost = (data.long_probability.to_numpy() - y) ** 2 - (data.prior.to_numpy() - y) ** 2
    valid = data.net.notna().to_numpy()
    test = (data.selected & data.date.dt.year.ge(2022)).to_numpy()
    for name in ("ticker", "version"):
        keys = ["identity"] if name == "ticker" else ["identity", "version"]
        ids = data.groupby(keys, sort=False).indices
        for n in (20, 60):
            count = np.zeros(len(data))
            diff = np.zeros(len(data))
            for ix in ids.values():
                current = ix[test[ix]]
                if not len(current):
                    continue
                prev = ix[valid[ix]]
                inside = (t[prev] <= t[current, None] - 11) & (t[prev] > t[current, None] - 11 - n)
                count[current] = inside.sum(axis=1)
                diff[current] = (inside * cost[prev]).sum(axis=1) / (count[current] + 20)
            np.testing.assert_array_equal(count[test], data.loc[test, f"{name}_n{n}"])
            np.testing.assert_allclose(diff[test], data.loc[test, f"{name}_brier_diff{n}"], rtol=0, atol=1e-12)


def secondary(d):
    # Exploratory only. Outcomes include the signal date and the next nine cohorts.
    rows = []
    for metric in ("spread", "edge", "skill"):
        future = d[metric].rolling(10).mean().shift(-9)
        for label, flag in (("all", d.alert), ("first", d.alert & ~d.alert.shift(1, fill_value=False))):
            for year in [None, *d.index.year.unique()]:
                eligible = future.notna()
                if label == "first":
                    eligible &= flag | ~d.alert
                if year:
                    eligible &= d.index.year == year
                for alert in (True, False):
                    x = future.loc[eligible & flag.eq(alert)]
                    rows.append(
                        {
                            "metric": metric,
                            "group": label,
                            "year": year or "all",
                            "alert": alert,
                            "n": len(x),
                            "negative": x.lt(0).sum(),
                            "mean": x.mean(),
                        }
                    )
    pd.DataFrame(rows).to_csv(e.DOC / "exploratory.csv", index=False)


def chart(d):
    nav = pd.read_csv(e.DOC / "equity.csv", index_col="date", parse_dates=True)
    w = d.loc["2024-11":"2025-04"]
    fig, (a, b) = plt.subplots(2, 1, figsize=(10.5, 7.2), layout="constrained")
    fig.suptitle("E59    /    La confiance dans le classement LONG", weight="bold", fontsize=17, color="#132c43")
    for ax in (a, b):
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0, pad=6, colors="#425469")
        ax.grid(axis="y", color="#e2e8ee", lw=0.8)
        ax.axvspan(pd.Timestamp("2025-01-01"), pd.Timestamp("2025-03-01"), color="#f5e6da", alpha=0.7)
        ax.set_xticks(
            w.groupby(w.index.to_period("M")).head(1).index,
            ["Nov. 2024", "Déc.", "Janv. 2025", "Févr.", "Mars", "Avr."],
        )
        ax.set_xlim(w.index[0], w.index[-1])
    a.set_title(
        "Indice moyen sur 100   ·   En orange, les deux mois où le classement s’est inversé", loc="left", pad=12
    )
    a.plot(w.index, w.confidence, lw=2, color="#0f6594", label="Confiance E59")
    a.axhline(40, ls="--", color="#83474a", lw=1, label="Seuil de 40")
    a.scatter(
        w.index[w.alert],
        w.confidence[w.alert],
        s=42,
        zorder=4,
        color="#b03137",
        label="Alerte après trois jours sous 40",
    )
    a.set_ylim(15, 85)
    a.set_yticks([20, 40, 60, 80])
    a.annotate(
        "11 décembre",
        xy=(pd.Timestamp("2024-12-11"), 38),
        xytext=(pd.Timestamp("2024-11-14"), 20),
        color="#96292e",
        arrowprops={"arrowstyle": "->", "color": "#96292e"},
    )
    b.set_title("Variation du compte depuis le 27 novembre 2024   ·   Frais de 0,08 % par côté", loc="left", pad=12)
    for k, color, title in [
        ("B29", "#596b80", "B29"),
        ("half", "#da8218", "Taille fixe 50 %"),
        ("E59", "#0f6594", "E59"),
    ]:
        x = nav.loc["2024-11":"2025-04", k + "_8"]
        b.plot(x.index, x / x["2024-11-27"] - 1, lw=2, label=title, color=color)
    b.yaxis.set_major_formatter(PercentFormatter(1, decimals=0))
    for ax in (a, b):
        ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.1), ncol=3, frameon=False)
    fig.savefig(e.DOC / "e59.png", dpi=128)
    plt.close(fig)


def main():
    e.verify()
    audit_memory()
    d = pd.read_csv(e.DOC / "daily.csv", index_col="date", parse_dates=True)
    secondary(d)
    chart(d)
    a = pd.read_csv(e.DOC / "accounts.csv").set_index(["arm", "bp"])
    r = pd.read_csv(e.DOC / "diagnostic.csv").iloc[0]
    checks = {"competence": bool(r.low_days >= 30 and r.high_days >= 30 and r.lo > 0), "memory_reproduced": True}
    for bp in (8, 18):
        x = a.loc[("E59", bp), :]
        checks[f"capital_{bp}"] = bool(x.end > max(a.loc[("B29", bp), "end"], a.loc[("half", bp), "end"]))
        checks[f"risk_{bp}"] = bool(x.intraday_dd >= a.loc[("B29", bp), "intraday_dd"])
    controls = a.loc[a.index.get_level_values("arm").str.startswith("random"), "end"]
    assert len(controls) == 40
    checks["permutations"] = bool(controls.lt(a.loc[("E59", 8), "end"]).sum() >= 38)
    files = [
        *Path("scripts/research").glob("us_e59_*.py"),
        Path("tests/test_us_e59_confiance.py"),
        e.CANDIDATES,
        e.COHORTS,
        e.DAILY,
        e.PROPOSALS,
        e.TRAJECTORY,
        *e.OUT.glob("*.csv"),
        *e.DOC.glob("*.csv"),
        e.DOC / "protocole.md",
        e.DOC / "e59.png",
    ]
    result = {"eligible": all(checks.values()), "checks": checks, "sha256": {p.as_posix(): e.digest(p) for p in files}}
    (e.DOC / "manifest.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(checks)


if __name__ == "__main__":
    main()
