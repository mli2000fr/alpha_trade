"""E117. Historical comparisons using the frozen E116-C signal availability."""

import hashlib
import json
import os
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.us_e117_hasard import CONTROL, DOC, GROUPS, OUT, SRC, C, N, decisions, schedules, sim


def save(df, name):
    df.to_csv(DOC / f"{name}.csv", sep=";", decimal=",", index=False, float_format="%.8f", encoding="utf-8-sig")


def trades(orders, d):
    keys = ["mode", "entry", "symbol"]
    buys = orders.loc[orders.reason.eq("OPEN"), ["mode", "day", "symbol", "qty", "price"]].rename(
        columns={"day": "entry"}
    )
    closed = orders.loc[orders.pnl.notna(), [*keys, "day", "pnl"]]
    result = buys.merge(closed, on=keys, how="outer", validate="1:1")
    assert result[["qty", "price", "pnl"]].notna().all().all()
    result.entry = pd.to_datetime(result.entry)
    result = result.join(d[["date", "factor", "delta", "achats"]], on="entry", validate="m:1")
    assert result.factor.notna().all() and all(r.symbol in r.achats.split(",") for r in result.itertuples())
    result["groupe"] = np.select([result.delta.isna(), result.factor.eq(0.5)], ["absent", "reduit"], default="normal")
    result["montant"] = result.qty * result.price
    result["gain"] = result.pnl > 0
    return result.drop(columns="achats")


def attribution():
    d = decisions()
    t = pd.read_parquet(SRC / "ordres.parquet")
    data = trades(t[t["mode"].isin([C, CONTROL])], d)
    totals = pd.read_csv(SRC / "bilan.csv", index_col="portefeuille")
    pnl = data.groupby("mode").pnl.sum()
    np.testing.assert_allclose(pnl + sim.CAPITAL, totals.loc[pnl.index, "final"], rtol=0, atol=1e-6)
    save(data, "operations")
    cohorts = pd.concat([data.assign(annee=data.entry.dt.year), data.assign(annee="total")])
    result = cohorts.groupby(["annee", "groupe", "mode"]).agg(
        achats=("pnl", "size"), gagnants=("gain", "sum"), montant=("montant", "sum"), net=("pnl", "sum")
    )
    result["net_sur_montant"] = result.net / result.montant
    save(result.reset_index(), "signal")
    return result.loc["total"]


def tail(scores, observed):
    return (1 + np.count_nonzero(np.asarray(scores) >= observed)) / (len(scores) + 1)


def compare(metrics):
    actual = metrics.loc[C]
    rows = []
    for group in GROUPS:
        x = metrics[metrics.index.str.startswith(group + "_")]
        assert len(x) == N and x.final.nunique() > 1
        high = x.final.ge(actual.final)
        low = x.repli_max.ge(actual.repli_max)
        rows.append(
            {
                "groupe": group,
                "comptes": len(x),
                "p05": x.final.quantile(0.05),
                "mediane": x.final.median(),
                "p95": x.final.quantile(0.95),
                "au_moins_C": high.sum(),
                "queue": tail(x.final, actual.final),
                "repli_median": x.repli_max.median(),
                "repli_plus_favorable_ou_egal": low.sum(),
                "double": (high & low).sum(),
                "exposition_mediane": x.exposition.median(),
            }
        )
    return pd.DataFrame(rows)


def plot(metrics, sensitivity):
    os.environ.setdefault("MPLCONFIGDIR", str((sim.OUT / "mpl").resolve()))
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.ticker import FuncFormatter

    navy, gray, green, rust = "#17334c", "#43596d", "#007264", "#af461c"
    fig, (a, b) = plt.subplots(1, 2, figsize=(12, 5.25), gridspec_kw={"width_ratios": [1.45, 1]})
    fig.subplots_adjust(left=0.065, right=0.957, bottom=0.22, top=0.72, wspace=0.31)
    fig.text(
        0.028, 0.89, "E117   /   E116-C devance la médiane, mais dépend de 2025", color=navy, fontsize=18, weight="bold"
    )
    fig.text(
        0.028,
        0.815,
        "5 000 $ au départ    •    2021 à 2026    •    Frais inclus    •    186 journées à demi-budget",
        fontsize=11,
        color=gray,
    )
    group = metrics[metrics.index.str.startswith("mesurables_")].final
    a.set_title("Soldes des 999 comptes tirés au sort", loc="left", weight="bold", color=navy, fontsize=12, pad=13)
    counts, edges, bars = a.hist(
        group, bins=np.arange(8000, 16501, 250), color="#a4bdce", edgecolor="white", linewidth=1
    )
    a.set_ylim(0, counts.max() * 1.34)
    for x, label, col, align, offset in [
        (group.median(), "Médiane", navy, "right", -100),
        (metrics.loc[C, "final"], C, green, "left", 100),
    ]:
        a.axvline(x, color=col, lw=2, ymax=0.86)
        a.text(
            x + offset,
            counts.max() * 1.11,
            f"{label}\n{x:,.0f} $".replace(",", " "),
            ha=align,
            color=col,
            weight="bold",
            fontsize=10,
        )
    assert counts.sum() == len(group)
    a.set_xlabel("Solde final ($)", color=gray, labelpad=9)
    a.xaxis.set_major_formatter(FuncFormatter(lambda x, pos: f"{x:,.0f}".replace(",", " ")))
    b.set_title("Avance sur E74-B5 sans une année", loc="left", weight="bold", color=navy, fontsize=12, pad=13)
    b.axvline(0, color=gray, lw=1)
    for y, row in enumerate(sensitivity.itertuples()):
        x = row.ecart
        color = green if x > 0 else rust
        b.barh(y, x, height=0.54, color=color)
        b.text(
            x + (50 if x > 0 else -50),
            y,
            f"{x:+,.0f}".replace(",", " "),
            va="center",
            ha="left" if x > 0 else "right",
            weight="bold",
            color=color,
        )
    b.set_yticks(range(len(sensitivity)), [f"Sans {yr}" for yr in sensitivity.annee_omise])
    b.set_xlim(-620, 2440)
    b.set_xticks([])
    b.invert_yaxis()
    b.set_xlabel("Écart de solde recomposé ($)", color=gray, labelpad=12)
    for axis in (a, b):
        axis.spines[:].set_visible(False)
        axis.tick_params(length=0, pad=6, labelcolor=gray)
    fig.text(
        0.028,
        0.045,
        "À gauche, seuls les jours avec signal sont tirés au sort. À droite, on retire le rendement de l’année indiquée en gardant les autres.",
        fontsize=10,
        color=gray,
    )
    fig.savefig(DOC / "comparaison.png", dpi=135)
    plt.close(fig)


def omit(curves):
    end = curves.groupby(curves.index.year).last()
    ratios = end / end.shift().fillna(sim.CAPITAL)
    rows = []
    for year in end.index:
        reduced = sim.CAPITAL * ratios.drop(year).prod()
        row = {
            "annee_omise": year,
            "C": reduced[C],
            "B5": reduced[CONTROL],
            "ecart": reduced[C] - reduced[CONTROL],
            "neutralise": end.iloc[-1][f"neutralise_{year}"],
            "apport": end.iloc[-1][C] - end.iloc[-1][f"neutralise_{year}"],
        }
        for group in GROUPS:
            x = reduced[reduced.index.str.startswith(group + "_")]
            row["mediane_" + group] = x.median()
            row["queue_" + group] = tail(x, reduced[C])
        rows.append(row)
    return pd.DataFrame(rows)


def main():
    m = pd.read_csv(OUT / "bilan.csv", index_col="compte")
    v = pd.read_parquet(OUT / "courbes.parquet")
    masks = pd.read_parquet(OUT / "reductions.parquet")
    d = decisions()
    pd.testing.assert_frame_equal(masks, schedules(d))
    assert m.index.equals(v.columns) and m.index.equals(masks.columns)
    assert v.index.is_unique and v.index.is_monotonic_increasing and v.gt(0).all().all()
    assert v.loc["2026-11-02":].diff().fillna(0).eq(0).all().all()
    np.testing.assert_allclose(v.iloc[-1], m.final, rtol=0, atol=1e-7)
    np.testing.assert_allclose((v / v.cummax().clip(lower=sim.CAPITAL) - 1).min(), m.repli_max, rtol=0, atol=1e-9)
    old = pd.read_csv(SRC / "courbes.csv", index_col="date", parse_dates=True)
    pd.testing.assert_frame_equal(v[[CONTROL, C]], old[[CONTROL, C]], atol=1e-7, rtol=0)
    for year in v.index.year.unique():
        before = v.loc[v.index.year < year]
        np.testing.assert_allclose(before[C], before[f"neutralise_{year}"], rtol=0, atol=1e-7)
    save(m.reset_index(), "comptes")
    save(compare(m), "comparaison")
    sensitivity = omit(v)
    save(sensitivity, "stabilite")
    save(d.reset_index(), "decisions")
    quantiles = v.loc[:, v.columns.str.startswith("mesurables_")].quantile([0.05, 0.5, 0.95], axis=1).T
    quantiles.columns = ["p05", "mediane", "p95"]
    save(v[[CONTROL, C, "neutralise_2025"]].join(quantiles).reset_index(), "courbes")
    print(attribution())
    print(compare(m))
    plot(m, sensitivity)
    files = [
        *DOC.glob("*.csv"),
        DOC / "protocole.md",
        DOC / "comparaison.png",
        *Path("scripts/research").glob("us_e117*.py"),
        Path("tests/test_us_e117_hasard.py"),
        Path("backtesting/winner_pilot_book.py"),
        Path("scripts/research/us_virtual30_replay.py"),
        *[SRC / n for n in ("ordres.parquet", "decisions.parquet", "courbes.csv", "bilan.csv")],
        *[OUT / n for n in ("reductions.parquet", "courbes.parquet", "bilan.csv")],
    ]
    (DOC / "manifest.json").write_text(
        json.dumps({f.as_posix(): hashlib.sha256(f.read_bytes()).hexdigest() for f in files}, indent=2),
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
