"""Descriptive checks on E6 stability, E14 saved forecasts and the 2025 drawdown."""

import json
from pathlib import Path

import lightgbm as lgb
import matplotlib
import numpy as np
import pandas as pd

from scripts.research.us_e7_report import bootstrap
from scripts.research.us_e14_formes import DOC, KEY, MODELS, OUT, TARGETS, digest, seal
from scripts.research.us_e14_retour import DIR

matplotlib.use("Agg")
from matplotlib import pyplot as plt

REPORT = DOC / "diagnostic"


def verify():
    seal()
    for path, expected in json.loads((DOC / "manifest.json").read_bytes())["hashes"].items():
        if digest(Path(path)) != expected:
            raise ValueError(f"Different E14 output {path}")
    fits = pd.read_csv(DOC / "fits.csv", parse_dates=["known"])
    assert (fits.known.dt.year < fits.year).all()
    scores = pd.read_parquet(OUT / "scores.parquet")
    x = pd.read_parquet(OUT / "candidates.parquet")
    x = x[x.date.dt.year.ge(2022) & x.selected]
    assert x.set_index(KEY).index.equals(scores.set_index(KEY).index)
    for row in fits.itertuples():
        v = x[x.date.dt.year == row.year]
        s = scores[scores.date.dt.year == row.year]
        for target in TARGETS:
            m = lgb.Booster(model_file=str(OUT / f"{row.year}_{row.arm}_{target}.txt"))
            p = m.predict(v[MODELS[row.arm]].to_numpy(dtype=np.float32), num_threads=3)
            np.testing.assert_allclose(s[f"{row.arm}_{target}"], np.where(v.valid, p, np.nan), atol=1e-10)
        value = s[row.arm + "_net"]
        np.testing.assert_array_equal(
            s[row.arm], np.select([value <= row.q10, value <= row.q25], [0.5, 0.7], default=1.0)
        )


def iv_checks():
    iv = pd.read_csv(OUT / "return_e6.csv", index_col="date")
    grid = pd.read_csv(DIR[6] / "signals.csv").date
    diff = (iv.path - iv.day).reindex(grid)
    stats = diff.groupby(np.arange(len(grid)) % 10).agg(["count", "mean"])
    stats.to_csv(REPORT / "e6_offsets.csv", index_label="offset")
    checks = pd.concat([bootstrap(diff.to_frame("E6"), n) for n in (5, 10, 15, 20)])
    checks.to_csv(REPORT / "e6_blocks.csv", index=False)
    print(checks.to_string(index=False))
    raw = pd.read_parquet(DIR[5] / "candidates.parquet")
    rows = []
    for date, g in raw.groupby("date"):
        if str(date.date()) not in iv.index:
            continue

        def top(series, group=g):
            score = (-group.ret5).rank(pct=True) * 100 + (-series).rank(pct=True) * 100
            return (
                group.assign(score=score)
                .sort_values(["score", "symbol"], ascending=[False, True])
                .head(20)
                .set_index("symbol")
                .net10
            )

        a, b = top(g.iv_last), top(g.iv3)
        delta = b.sub(a, fill_value=0) / 20
        np.testing.assert_allclose(delta.sum(), diff.at[str(date.date())], atol=1e-12)
        rows.append(delta)
    c = pd.DataFrame(rows).fillna(0).sum(axis=0).sort_values(ascending=False) / len(rows)
    c.to_csv(REPORT / "e6_contributions.csv", header=["delta"], index_label="symbol")
    print("Largest contributions", c.head(5), "excluding largest", c.iloc[1:].sum())


def plot():
    b = pd.read_csv(OUT / "buys.csv", parse_dates=["date"])
    q = b[b.date.between("2025-01-01", "2025-06-30")].copy()
    by = q.groupby(q.date.dt.month).agg(
        estimated=("e14_net", "mean"),
        actual=("net", "mean"),
        n=("date", "size"),
        reduced=("e14", lambda v: (v < 1).sum()),
        valid=("net", "count"),
    )
    by.to_csv(REPORT / "semestre.csv", index_label="month")
    print(by)
    navy, teal, orange = "#163553", "#037668", "#bc491d"
    fig, ax = plt.subplots(figsize=(10.8, 4.8))
    fig.subplots_adjust(left=0.085, right=0.97, top=0.75, bottom=0.18)
    fig.text(0.085, 0.91, "Début 2025, E14 reste trop optimiste", fontsize=19, color=navy, weight="bold")
    fig.text(
        0.085,
        0.84,
        "Gain moyen par achat B29, regroupé par mois du signal   /   Stop de 5 % et horizon de dix séances",
        color=navy,
    )
    ax.axhline(0, color=navy, lw=1)
    for name, color, label, offset in [
        ("estimated", teal, "Prévision E14", -0.18),
        ("actual", orange, "Résultat observé", 0.18),
    ]:
        value = 100 * by[name]
        ax.bar(by.index + offset, value, color=color, width=0.34, label=label)
        for month, v in value.items():
            ax.text(
                month + offset,
                v + (0.24 if v >= 0 else -0.24),
                f"{v:+.1f} %".replace(".", ","),
                ha="center",
                va="bottom" if v >= 0 else "top",
                color=color,
                fontsize=9,
                weight="bold",
            )
    ax.set_xticks(by.index, ["Janvier", "Février", "Mars", "Avril", "Mai", "Juin"])
    ax.set_yticks([])
    ax.tick_params(length=0, pad=6, colors=navy)
    ax.spines[:].set_visible(False)
    ax.set_ylim(min(-5, 100 * by.actual.min() - 1.6), 100 * by.actual.max() + 1.6)
    ax.legend(loc="upper left", frameon=False, ncol=2)
    fig.text(
        0.085,
        0.042,
        "Frais de 0,08 % par côté. Chaque achat a le même poids. Les résultats incluent les sorties sur stop.",
        color=navy,
        fontsize=9,
    )
    fig.savefig(REPORT / "semestre.png", dpi=145)
    plt.close(fig)


if __name__ == "__main__":
    REPORT.mkdir(exist_ok=True)
    verify()
    iv_checks()
    plot()
