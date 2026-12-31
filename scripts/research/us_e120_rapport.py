"""E120. Winner frequencies and uncertainty, keeping all purchases of the same session together."""

import hashlib
import json
import os
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.us_e119_rapport import blocks
from scripts.research.us_e120_gagnants import DOC, EXAMPLES, OUT, SOURCE, sim
from scripts.research.us_e120_signaux import FLAGS

LABELS = [
    "A   Force relative",
    "B   Prix et volumes",
    "C   Oracle et Per Symbol",
    "D1   Proche du sommet annuel",
    "D2   Sommet à 20 séances franchi",
]


def save(x, name):
    x.to_csv(DOC / f"{name}.csv", index=False, sep=";", decimal=",", float_format="%.10f", encoding="utf-8-sig")


def prepare(z):
    z = z.copy()
    assert z.rendement.notna().equals(z.net_plein.notna())
    assert z.loc[z.net_plein.notna(), "montant_plein"].gt(0).all()
    z["grand"] = z.rendement.ge(0.1).astype(float).where(z.rendement.notna())
    return z


def describe(frame):
    x = frame[frame.grand.notna()]
    return {
        "propositions": len(frame),
        "achats": len(x),
        "grands": int(x.grand.sum()),
        "taux": x.grand.mean(),
        "pertes": int(x.rendement.lt(0).sum()),
        "taux_pertes": x.rendement.lt(0).mean(),
        "rendement": x.rendement.mean(),
        "rendement_grands": x.loc[x.grand.eq(1), "rendement"].mean(),
        "rendement_autres": x.loc[x.grand.eq(0), "rendement"].mean(),
        "apport_par_proposition": frame.apport.mean(),
    }


def tables(z):
    details = []
    gaps = []
    for period, frame in [
        ("total", z),
        ("sans_trois", z[~z.entry.isin(EXAMPLES)]),
        *((str(y), g) for y, g in z.groupby("annee")),
        *((f"sans_{y}", z[z.annee != y]) for y in sorted(z.annee.unique())),
    ]:
        for flag in FLAGS:
            groups = {"oui": frame[flag].eq(1), "non": frame[flag].eq(0), "absent": frame[flag].isna()}
            values = {k: describe(frame[mask]) for k, mask in groups.items()}
            for group, row in values.items():
                details.append({"periode": period, "signal": flag, "groupe": group, **row})
            yes, no = values["oui"], values["non"]
            gaps.append(
                {
                    "periode": period,
                    "signal": flag,
                    "achats_oui": yes["achats"],
                    "grands_oui": yes["grands"],
                    "achats_non": no["achats"],
                    "grands_non": no["grands"],
                    "taux_oui": yes["taux"],
                    "taux_non": no["taux"],
                    "ecart": yes["taux"] - no["taux"],
                    "ecart_rendement": yes["rendement"] - no["rendement"],
                }
            )
    return pd.DataFrame(details), pd.DataFrame(gaps)


def intervals(z, cal):
    x = z[z.grand.notna()]
    loc = cal.get_indexer(x.date)
    assert (loc >= 0).all()
    weights = blocks(len(cal), seed=120)[:, loc].astype(float)
    rows = []
    for flag in FLAGS:
        rates = []
        for value in (1, 0):
            mask = x[flag].eq(value).to_numpy()
            n = weights @ mask
            rates.append(np.divide(weights @ (mask * x.grand.to_numpy()), n, out=np.full(len(n), np.nan), where=n > 0))
        gap = rates[0] - rates[1]
        low, high = np.nanquantile(gap, [0.025, 0.975])
        rows.append({"signal": flag, "bas": low, "haut": high, "tirages_valides": np.isfinite(gap).sum()})
    return pd.DataFrame(rows)


def chart(result):
    os.environ.setdefault("MPLCONFIGDIR", str((sim.OUT / "mpl").resolve()))
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.ticker import FuncFormatter

    navy, gray, green = "#162f47", "#485e73", "#007568"
    fig, (a, b) = plt.subplots(1, 2, figsize=(12, 5.4), gridspec_kw={"width_ratios": [1.25, 1]})
    fig.subplots_adjust(left=0.295, right=0.96, bottom=0.23, top=0.72, wspace=0.31)
    fig.text(
        0.028,
        0.89,
        "E120   /   Peut-on repérer les grands gagnants avant l’achat ?",
        color=navy,
        fontsize=18,
        weight="bold",
    )
    fig.text(
        0.028,
        0.8,
        "61 achats sur 472 rapportent au moins 10 % net à plein budget. Chaque signal est évalué séparément.",
        color=gray,
        fontsize=11,
    )
    b.axvline(0, color=gray, lw=1)
    for j, r in enumerate(result.itertuples()):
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
        b.plot([r.bas * 100, r.haut * 100], [j, j], lw=3, color="#88a4bb", solid_capstyle="round")
        b.scatter(r.ecart * 100, j, color=navy, s=55, zorder=3)
    a.set_yticks(
        range(5),
        [f"{label}  ({r.grands_oui}/{r.achats_oui})" for label, r in zip(LABELS, result.itertuples(), strict=True)],
    )
    b.set_yticks([])
    a.set_xlim(0, 21)
    a.set_xticks([])
    a.set_title("Part de grands gagnants", loc="left", weight="bold", color=navy, fontsize=12, pad=14)
    b.set_title("Écart en points de pourcentage", loc="left", weight="bold", color=navy, fontsize=12, pad=14)
    b.xaxis.set_major_formatter(FuncFormatter(lambda x, pos: f"{x:g}"))
    for axis in (a, b):
        axis.set_ylim(4.6, -0.6)
        axis.grid(axis="x", color="#dce4ec")
        axis.set_axisbelow(True)
        axis.tick_params(length=0, pad=7, labelcolor=gray)
        axis.spines[:].set_visible(False)
    fig.text(0.295, 0.15, "Avec signal", color=green, weight="bold")
    fig.text(0.426, 0.15, "Sans signal", color=gray, weight="bold")
    fig.text(
        0.03,
        0.055,
        "Entre parenthèses, grands gagnants / achats signalés. Les traits à droite indiquent les intervalles à 95 % estimés par blocs.",
        fontsize=10,
        color=gray,
    )
    fig.savefig(DOC / "comparaison.png", dpi=135)
    plt.close(fig)


def main():
    z = prepare(pd.read_parquet(OUT / "diagnostic.parquet"))
    cal = pd.read_parquet(sim.OUT / "close.parquet", columns=["SPY"]).loc["2021-01-04":"2026-10-16"].index
    assert (cal.get_indexer(z.date) >= 0).all() and (z.date < z.entry).all()
    details, gaps = tables(z)
    result = gaps[gaps.periode.eq("total")].merge(intervals(z, cal), on="signal", validate="1:1")
    save(z, "propositions")
    save(details, "groupes")
    save(gaps, "stabilite")
    save(result, "comparaison")
    save(pd.DataFrame([{"annee": y, **describe(f)} for y, f in [("total", z), *z.groupby("annee")]]), "annees")
    chart(result)
    print(result.round(5).to_string(index=False))
    files = [
        *DOC.glob("*.csv"),
        DOC / "protocole.md",
        DOC / "comparaison.png",
        *Path("scripts/research").glob("us_e120*.py"),
        Path("tests/test_us_e120_gagnants.py"),
        Path("scripts/research/us_e119_attribution.py"),
        Path("scripts/research/us_e119_rapport.py"),
        Path("scripts/research/us_e119_trajectoires.py"),
        Path("backtesting/winner_pilot_book.py"),
        SOURCE / "comptes.parquet",
        sim.b.SPLITS,
        *[sim.OUT / f"{s}.parquet" for s in ("open", "low", "close", "enhanced")],
        *OUT.glob("*.parquet"),
    ]
    (DOC / "manifest.json").write_text(
        json.dumps({f.as_posix(): hashlib.sha256(f.read_bytes()).hexdigest() for f in files}, indent=2),
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
