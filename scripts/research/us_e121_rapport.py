"""E121. Compare observed Oracle histories and report the small subsamples explicitly."""

import hashlib
import json
import os
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.us_e119_rapport import blocks
from scripts.research.us_e120_gagnants import EXAMPLES
from scripts.research.us_e120_rapport import describe
from scripts.research.us_e121_presence import (
    CACHE,
    CONTROL,
    DOC,
    FLAGS,
    PRIOR,
    RANKS,
    SCORES,
    SRC,
    VINTAGES,
    build,
    sim,
)

WINDOW = {"A": 21, "B": 21, "C": 5, "D": 25, "E": 6, "retour": 6}
LABELS = [
    "A   Absence ≥ 20 séances",
    "B   Absence de 5 à 19 séances",
    "C   Présence continue sur 5 séances",
    "D   Présence en progression",
    "E   Retour et Top 10 LONG",
]


def save(x, name):
    x.to_csv(DOC / f"{name}.csv", index=False, sep=";", decimal=",", float_format="%.10f", encoding="utf-8-sig")


def compare(frame):
    rows = []
    for group, z in frame.groupby("groupe"):
        periods = [
            ("total", z),
            ("sans_trois", z[~z.entry.isin(EXAMPLES)]),
            *((str(y), g) for y, g in z.groupby("annee")),
            *((f"sans_{y}", z[z.annee != y]) for y in sorted(z.annee.unique())),
        ]
        for flag, width in WINDOW.items():
            for period, f in [*periods, ("controle_E112", z[z[f"controle{width}"]])]:
                for label, mask in [("oui", f[flag].eq(1)), ("non", f[flag].eq(0)), ("indetermine", f[flag].isna())]:
                    g = f[mask]
                    rows.append(
                        {
                            "groupe": group,
                            "periode": period,
                            "signal": flag,
                            "condition": label,
                            **describe(g),
                            "jours_achats": g.loc[g.grand.notna(), "date"].nunique(),
                        }
                    )
    return pd.DataFrame(rows)


def gaps(details):
    keys = ["groupe", "periode", "signal"]
    t = details.set_index([*keys, "condition"])
    df = t.xs("oui", level="condition").add_suffix("_oui").join(t.xs("non", level="condition").add_suffix("_non"))
    for name in ("taux", "rendement", "apport_par_proposition"):
        df["ecart_" + name] = df[name + "_oui"] - df[name + "_non"]
    return df.reset_index()


def intervals(frame, cal):
    x = frame[frame.grand.notna()]
    loc = cal.get_indexer(x.date)
    assert (loc >= 0).all()
    weights = blocks(len(cal), seed=121)[:, loc].astype(float)
    rows = []
    for flag in WINDOW:
        rates = []
        for value in (1, 0):
            mask = x[flag].eq(value).to_numpy()
            n = weights @ mask
            rates.append(np.divide(weights @ (mask * x.grand.to_numpy()), n, out=np.full(len(n), np.nan), where=n > 0))
        gap = rates[0] - rates[1]
        low, high = np.nanquantile(gap, [0.025, 0.975])
        rows.append({"signal": flag, "bas": low, "haut": high, "tirages_valides": np.isfinite(gap).sum()})
    return pd.DataFrame(rows)


def chart(result, z):
    os.environ.setdefault("MPLCONFIGDIR", str((sim.OUT / "mpl").resolve()))
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    navy, gray, green = "#162f47", "#485e73", "#007568"
    fig, (a, b) = plt.subplots(1, 2, figsize=(12, 5.6), gridspec_kw={"width_ratios": [1.25, 1]})
    fig.subplots_adjust(left=0.265, right=0.97, bottom=0.22, top=0.75, wspace=0.31)
    fig.text(
        0.028,
        0.90,
        "E121   /   Les retours dans la liste Oracle annoncent-ils de grands gains ?",
        color=navy,
        fontsize=16,
        weight="bold",
    )
    fig.text(
        0.028,
        0.83,
        "Achats à plein budget simulés sur les jours de réduction d’E116-A   •   Un grand gagnant rapporte au moins 10 % net.",
        color=gray,
        fontsize=10.5,
    )
    df = result.set_index("signal").loc[FLAGS]
    for j, r in enumerate(df.itertuples()):
        for offset, rate, color in [(-0.16, r.taux_oui, green), (0.16, r.taux_non, "#93aabd")]:
            a.barh(j + offset, 100 * rate, height=0.27, color=color)
            a.text(
                100 * rate + 0.3,
                j + offset,
                f"{100 * rate:.1f} %".replace(".", ","),
                va="center",
                fontsize=9.5,
                color=navy,
            )
    a.set_yticks(range(5), LABELS)
    a.set_xlim(0, 25)
    a.set_xticks([])
    a.set_ylim(4.6, -0.6)
    a.set_title("Part de grands gagnants", loc="left", weight="bold", color=navy, fontsize=11, pad=14)
    b.set_title("A   /   Seulement 20 achats en six ans", loc="left", weight="bold", color=navy, fontsize=11, pad=14)
    b.set_ylim(0, 13)
    b.set_yticks([])
    by = z[z.A.eq(1)].groupby("annee").grand.agg(["size", "sum"]).reindex(sorted(z.annee.unique()), fill_value=0)
    for yr, r in by.iterrows():
        b.bar(yr, r["size"], color="#cfdee8", width=0.64)
        b.bar(yr, r["sum"], color=green, width=0.64)
        label = f"{int(r['sum'])}/{int(r['size'])}" if r["size"] else "—"
        b.text(yr, r["size"] + 0.4, label, ha="center", color=navy, weight="bold", fontsize=10)
    b.set_xticks(by.index)
    for axis in (a, b):
        axis.set_axisbelow(True)
        axis.tick_params(length=0, pad=7, labelcolor=gray)
        axis.spines[:].set_visible(False)
    fig.text(0.265, 0.135, "Avec signal", color=green, weight="bold")
    fig.text(0.396, 0.135, "Sans signal", color=gray, weight="bold")
    fig.text(0.681, 0.135, "Grands gagnants / achats signalés", color=gray, fontsize=10)
    fig.text(
        0.03,
        0.046,
        "Les fenêtres incomplètes ou traversant un changement de modèle sont exclues de chaque comparaison.",
        fontsize=10,
        color=gray,
    )
    fig.savefig(DOC / "comparaison.png", dpi=135)
    plt.close(fig)


def main():
    z, cal = build()
    d = compare(z)
    g = gaps(d)
    f = z[z.groupe.eq("reduit")]
    x = f[f.grand.notna()]
    result = g[g.periode.eq("total") & g.groupe.eq("reduit")].merge(intervals(x, cal), on="signal", validate="1:1")
    rows = [{"filtre": "origine", "categorie": key, **describe(y)} for key, y in x.groupby("raison")]
    for top, y in x[x.retour.eq(1)].groupby(x.long_rank.le(10)):
        rows.append({"filtre": "retour", "categorie": "top10" if top else "11_20", **describe(y)})
    save(z, "observations")
    save(pd.DataFrame(rows), "origine")
    save(result, "comparaison")
    save(d, "groupes")
    save(g, "stabilite")
    chart(result, x)
    files = [
        *DOC.glob("*.csv"),
        DOC / "protocole.md",
        DOC / "comparaison.png",
        *Path("scripts/research").glob("us_e121*.py"),
        Path("tests/test_us_e121_presence.py"),
        Path("scripts/research/us_e119_rapport.py"),
        Path("scripts/research/us_e120_rapport.py"),
        Path("scripts/research/us_e120_signaux.py"),
        SCORES,
        CONTROL,
        RANKS,
        PRIOR / "diagnostic.parquet",
        sim.OUT / "close.parquet",
        SRC / "decisions.parquet",
        SRC / "ordres.parquet",
        *[CACHE / f"{y}.parquet" for y in VINTAGES],
    ]
    (DOC / "manifest.json").write_text(
        json.dumps({f.as_posix(): hashlib.sha256(f.read_bytes()).hexdigest() for f in files}, indent=2),
        encoding="utf-8",
    )
    print(
        result[
            [
                "signal",
                "achats_oui",
                "grands_oui",
                "taux_oui",
                "taux_non",
                "ecart_taux",
                "bas",
                "haut",
                "tirages_valides",
            ]
        ]
        .round(5)
        .to_string(index=False)
    )


if __name__ == "__main__":
    main()
