"""E122. Compare re-entries to other signals, including controls within the same close."""

import hashlib
import json
import os
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.us_e119_rapport import blocks
from scripts.research.us_e120_gagnants import EXAMPLES
from scripts.research.us_e122_retours import CAL_END, CAL_START, DOC, GROUPS, LAST, OUT, prior, sim

NAMES = ["A   Oracle", "B   LONG admissibles", "C   Top 20 LONG", "D   B29", "D   B5"]


def save(x, name):
    x.to_csv(DOC / f"{name}.csv", index=False, sep=";", decimal=",", float_format="%.10f", encoding="utf-8-sig")


def compare(x):
    out = {}
    for flag, label in [(1, "retour"), (0, "autres")]:
        g = x[x.retour.eq(flag)]
        out.update(
            {
                f"n_{label}": len(g),
                f"jours_{label}": g.date.nunique(),
                f"titres_{label}": g.symbol.nunique(),
                f"grands_{label}": int(g.grand.sum()),
                f"taux_{label}": g.grand.mean(),
                f"net_{label}": g.net.mean(),
                f"pertes_{label}": g.net.lt(0).mean(),
            }
        )
    for col in ("taux", "net", "pertes"):
        out["ecart_" + col] = out[col + "_retour"] - out[col + "_autres"]
    return out


def series(x, cal):
    daily = []
    for flag, label in [(1, "r"), (0, "a")]:
        g = x[x.retour.eq(flag)].groupby("date")
        daily.append(g.agg(n=("net", "size"), grand=("grand", "sum"), net=("net", "sum")).add_suffix("_" + label))
    daily = pd.concat(daily, axis=1).reindex(cal).fillna(0)
    # A session requires at least one other name. Each returning name has the same weight.
    daily["paires"] = daily.n_r.where(daily.n_a.gt(0), 0.0)
    for metric in ("grand", "net"):
        avg = daily[metric + "_a"] / daily.n_a.replace(0, np.nan)
        daily["diff_" + metric] = (daily[metric + "_r"] - daily.paires * avg).fillna(0.0)
    return daily


def estimates(totals):
    result = {}
    for key, label in [("grand", "taux"), ("net", "net")]:
        result[label] = totals[key + "_r"] / totals.n_r - totals[key + "_a"] / totals.n_a
        result[label + "_apparie"] = totals["diff_" + key] / totals.paires
    return result


def inference(daily, w):
    totals = daily.sum()
    result = {"paires": int(totals.paires)}
    samples = pd.DataFrame(w @ daily.to_numpy(), columns=daily.columns)
    assert samples[["n_r", "n_a", "paires"]].gt(0).all().all()
    dist = estimates(samples)
    for name, value in estimates(totals).items():
        result["ecart_" + name] = value
        result[name + "_bas"], result[name + "_haut"] = np.quantile(dist[name], [0.025, 0.975])
    return result


def tables(z, cal):
    weights = blocks(len(cal), seed=122).astype(float)
    rows, summary, counts, days = [], [], [], []
    for name in GROUPS:
        all_rows = z[z[name]]
        valid = all_rows[all_rows.retour.notna()]
        x = valid[valid.net.notna()]
        counts.append(
            {
                "groupe": name,
                "candidats": len(all_rows),
                "historique_incomplet": len(all_rows) - len(valid),
                "retours_avant_resultat": int(valid.retour.sum()),
                "sans_resultat": len(valid) - len(x),
                "observations": len(x),
                "signaux_extension": x.date.gt(LAST).sum(),
                "jours": x.date.nunique(),
            }
        )
        daily = series(x, cal)
        days.append(daily.reset_index().assign(groupe=name))
        primary = compare(x)
        ci = inference(daily, weights)
        np.testing.assert_allclose(
            [ci["ecart_taux"], ci["ecart_net"]], [primary["ecart_taux"], primary["ecart_net"]], atol=1e-12
        )
        summary.append({"groupe": name, **primary, **ci})
        years = x.date.dt.year
        for period, g in [
            ("total", x),
            ("sans_extension", x[x.date.le(LAST)]),
            ("sans_trois", x[~x.entry.isin(EXAMPLES)]),
            ("hors_E121", x[~x.deja]),
            ("couvert_E112", x[x.couvert_E112]),
            *((str(y), g) for y, g in x.groupby(years)),
            *((f"sans_{y}", x[years != y]) for y in sorted(years.unique())),
        ]:
            rows.append({"groupe": name, "periode": period, **compare(g)})
    return pd.DataFrame(summary), pd.DataFrame(rows), pd.DataFrame(counts), pd.concat(days, ignore_index=True)


def chart(result):
    os.environ.setdefault("MPLCONFIGDIR", str((sim.OUT / "mpl").resolve()))
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    navy, gray, green = "#162f47", "#485e73", "#007568"
    fig, (a, b) = plt.subplots(1, 2, figsize=(12, 5.4), gridspec_kw={"width_ratios": [1.25, 1]})
    fig.subplots_adjust(left=0.245, right=0.965, bottom=0.235, top=0.72, wspace=0.27)
    fig.text(
        0.028,
        0.89,
        "E122   /   Après vingt séances d’absence, les grands gains sont plus rares",
        color=navy,
        fontsize=16,
        weight="bold",
    )
    fig.text(
        0.028,
        0.805,
        "Un grand gagnant rapporte au moins 10 % net en dix séances. Chaque ligne compare les titres du même groupe.",
        color=gray,
        fontsize=10.5,
    )
    b.axvline(0, color=gray, lw=1)
    for j, r in enumerate(result.itertuples()):
        for offset, rate, color in [(-0.16, r.taux_retour, green), (0.16, r.taux_autres, "#93aabd")]:
            a.barh(j + offset, 100 * rate, height=0.27, color=color)
            a.text(
                100 * rate + 0.26,
                j + offset,
                f"{100 * rate:.2f} %".replace(".", ","),
                va="center",
                fontsize=9.5,
                color=navy,
            )
        b.plot([r.taux_bas * 100, r.taux_haut * 100], [j, j], lw=3, color="#88a4bb", solid_capstyle="round")
        b.scatter(r.ecart_taux * 100, j, color=navy, s=55, zorder=3)
    a.set_yticks(
        range(5),
        [f"{label}  ({r.n_retour:,})".replace(",", " ") for label, r in zip(NAMES, result.itertuples(), strict=True)],
    )
    b.set_yticks([])
    a.set_xlim(0, 19)
    a.set_xticks([])
    a.set_title("Part de grands gagnants", loc="left", weight="bold", color=navy, fontsize=12, pad=14)
    b.set_title("Écart en points de pourcentage", loc="left", weight="bold", color=navy, fontsize=12, pad=14)
    for axis in (a, b):
        axis.set_ylim(4.6, -0.6)
        axis.grid(axis="x", color="#dce4ec")
        axis.set_axisbelow(True)
        axis.tick_params(length=0, pad=7, labelcolor=gray)
        axis.spines[:].set_visible(False)
    fig.text(0.245, 0.15, "Retours", color=green, weight="bold")
    fig.text(0.38, 0.15, "Autres titres", color=gray, weight="bold")
    fig.text(
        0.03,
        0.055,
        "Entre parenthèses, nombre de retours. Les traits à droite indiquent les intervalles à 95 % estimés par blocs de vingt séances.",
        fontsize=10,
        color=gray,
    )
    fig.savefig(DOC / "comparaison.png", dpi=135)
    plt.close(fig)


def main():
    z = pd.read_parquet(OUT / "observations.parquet")
    cal = pd.read_parquet(sim.OUT / "close.parquet", columns=["SPY"]).loc[CAL_START:CAL_END].index
    assert z.date.isin(cal).all() and not z.duplicated(["date", "symbol"]).any()
    assert z.grand.notna().equals(z.net.notna()) and z.entry.gt(z.date).all() and z.fin.gt(z.entry).all()
    result, detail, coverage, daily = tables(z, cal)
    save(result, "comparaison")
    save(detail, "stabilite")
    save(coverage, "couverture")
    save(daily, "quotidien")
    fields = [
        "date",
        "entry",
        "fin",
        "symbol",
        "oracle_rank",
        "long_probability",
        "long_rank",
        "net",
        "grand",
        "deja",
        *GROUPS,
    ]
    save(z[z.retour.eq(1)][fields], "retours")
    check = pd.read_parquet(OUT / "controle.parquet")
    audit = check.groupby("date").agg(archives=("net", "count"), recalcules=("recalcule", "count"))
    audit["retenus"] = z.groupby("date").net.count()
    save(audit.reset_index(), "verification")
    old = pd.read_csv(prior.DOC / "observations.csv", sep=";", decimal=",", parse_dates=["date"])
    matched = old.loc[old.A.eq(1) & old.grand.notna(), ["date", "symbol", "groupe", "grand", "rendement"]].merge(
        z[["date", "symbol", "retour", "net", "grand"]],
        on=["date", "symbol"],
        how="left",
        validate="1:1",
        suffixes=("_121", "_122"),
    )
    assert matched.retour.eq(1).all()
    save(matched, "rapprochement")
    amounts = []
    for k in GROUPS:
        for flag, frame in z[z[k] & z.net.notna()].groupby("retour"):
            amounts.append(
                {
                    "groupe": k,
                    "retour": flag,
                    "gain_moyen": frame.net[frame.net.gt(0)].mean(),
                    "perte_moyenne": frame.net[frame.net.lt(0)].mean(),
                    "mediane": frame.net.median(),
                }
            )
    save(pd.DataFrame(amounts), "montants")
    chart(result)
    files = [
        *DOC.glob("*.csv"),
        DOC / "protocole.md",
        DOC / "comparaison.png",
        *Path("scripts/research").glob("us_e122*.py"),
        Path("tests/test_us_e122_retours.py"),
        Path("scripts/research/us_e119_rapport.py"),
        Path("scripts/research/us_e121_presence.py"),
        Path("modelFactory/oracle_path/directional.py"),
        prior.SCORES,
        prior.CONTROL,
        prior.RANKS,
        prior.DOC / "observations.csv",
        sim.OUT / "close.parquet",
        sim.OUT / "slates.parquet",
        *[prior.CACHE / f"{y}.parquet" for y in prior.VINTAGES],
        *OUT.glob("*.parquet"),
    ]
    (DOC / "manifest.json").write_text(
        json.dumps({f.as_posix(): hashlib.sha256(f.read_bytes()).hexdigest() for f in files}, indent=2),
        encoding="utf-8",
    )
    print(
        result[
            [
                "groupe",
                "n_retour",
                "taux_retour",
                "taux_autres",
                "ecart_taux",
                "taux_bas",
                "taux_haut",
                "ecart_taux_apparie",
            ]
        ]
        .round(5)
        .to_string(index=False)
    )


if __name__ == "__main__":
    main()
