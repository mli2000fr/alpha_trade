"""E119. Market trajectories at the decision close and paired portfolio outcomes."""

import hashlib
import json
import os
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.us_e118_protection import OUT as PRIOR
from scripts.research.us_e119_trajectoires import DIRECTIONS, DOC, OUT, SRC, A, decisions, paired, sim, trajectories

METRICS = ("effet", "protection")
GROUPS = ("reduit", "normal", "absent")
LABELS = [
    "Tendance du SPY en baisse",
    "Moins de titres en hausse",
    "Volatilité du SPY en hausse",
    "Dispersion en hausse",
]


def save(x, name):
    x.to_csv(DOC / f"{name}.csv", index=False, sep=";", decimal=",", float_format="%.10f", encoding="utf-8-sig")


def audit():
    nav = pd.read_parquet(OUT / "comptes.parquet")
    ref = pd.read_csv(SRC / "courbes.csv", index_col="date", parse_dates=True)
    pd.testing.assert_series_equal(nav[A], ref[A], rtol=0, atol=1e-7)
    d = decisions()
    t = trajectories().loc[nav.index[0] : d.date.max()]
    assert t.index.equals(nav.index[: len(t)]) and t.notna().all().all() and t.titres.gt(0).all()
    assert nav.shape[1] == len(d) + 1
    x = d.join(paired(nav, d)).join(t, on="date", validate="1:1").reset_index()
    x["annee"] = x.entry.dt.year
    x["groupe"] = np.select([x.factor.eq(0.5), x.delta.isna()], ["reduit", "absent"], default="normal")
    assert x.groupe.value_counts().to_dict() == {"reduit": 406, "normal": 392, "absent": 58}
    assert x.fin.le(pd.Timestamp("2026-11-02")).all()
    save(t.reset_index(), "marche")
    save(x, "decisions")
    return x, t.index


def summarize(x):
    return {
        "n": len(x),
        "identiques": x.identique.sum(),
        "positifs": x.effet.gt(1e-10).sum(),
        "negatifs": x.effet.lt(-1e-10).sum(),
        "effet": x.effet.mean(),
        "mediane": x.effet.median(),
        "aide_moyenne": x.effet[x.effet > 1e-10].mean(),
        "cout_moyen": x.effet[x.effet < -1e-10].mean(),
        "protection": x.protection.mean(),
        "demi": x.demi.mean(),
        "plein": x.plein.mean(),
    }


def groups(x):
    for group in GROUPS:
        frame = x[x.groupe == group]
        for year, g in [("total", frame), *frame.groupby("annee")]:
            yield {"groupe": group, "annee": year, **summarize(g)}


def blocks(length, n=5000, width=20, seed=119):
    # Circular moving blocks on the complete session calendar, including days without orders.
    rng = np.random.default_rng(seed)
    starts = rng.integers(length, size=(n, (length + width - 1) // width))
    weights = np.empty((n, length), dtype=np.int16)
    for i, row in enumerate(starts):
        idx = (row[:, None] + np.arange(width)).ravel()[:length] % length
        weights[i] = np.bincount(idx, minlength=length)
    return weights


def intervals(x, calendar):
    loc = calendar.get_indexer(x.date)
    assert (loc >= 0).all() and x.date.is_unique
    w = blocks(len(calendar))[:, loc].astype(float)
    cols = []
    names = []
    for group in GROUPS[:2]:
        for name in DIRECTIONS:
            for adverse in (True, False):
                mask = (x.groupe.eq(group) & x[name].gt(0).eq(adverse)).to_numpy()
                cols.extend([mask, mask * x.effet.to_numpy(), mask * x.protection.to_numpy()])
                names.append((group, name, adverse))
    sums = w @ np.column_stack(cols)
    samples = {}
    for i, key in enumerate(names):
        den = sums[:, 3 * i]
        assert (den > 0).all()
        samples[key] = sums[:, 3 * i + 1 : 3 * i + 3] / den[:, None]
    rows = []
    for name in DIRECTIONS:
        diffs = {g: samples[g, name, True] - samples[g, name, False] for g in GROUPS[:2]}
        diffs["interaction"] = diffs["reduit"] - diffs["normal"]
        for group, values in diffs.items():
            row = {"serie": name, "groupe": group}
            for j, metric in enumerate(METRICS):
                row[metric + "_bas"], row[metric + "_haut"] = np.quantile(values[:, j], [0.025, 0.975])
            rows.append(row)
    return pd.DataFrame(rows)


def chart(years, est):
    os.environ.setdefault("MPLCONFIGDIR", str((sim.OUT / "mpl").resolve()))
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.ticker import FuncFormatter

    navy, gray, green, rust = "#162f47", "#485e73", "#007568", "#b04921"
    fig, (a, b) = plt.subplots(1, 2, figsize=(12, 5.6), gridspec_kw={"width_ratios": [1, 1.15]})
    fig.subplots_adjust(left=0.074, right=0.97, bottom=0.228, top=0.72, wspace=0.75)
    fig.text(
        0.028,
        0.89,
        "E119   /   Quand le demi-budget aide-t-il le portefeuille ?",
        color=navy,
        fontsize=18,
        weight="bold",
    )
    fig.text(
        0.028,
        0.805,
        "406 décisions de réduction   •   Effet sur le rendement du compte à 11 séances   •   En points de pourcentage",
        color=gray,
        fontsize=11,
    )
    a.axhline(0, color=gray, lw=1)
    for r in years.itertuples():
        val = r.effet * 100
        color = green if val >= 0 else rust
        a.bar(r.annee, val, color=color, width=0.68)
        a.text(
            r.annee,
            val + (0.01 if val >= 0 else -0.01),
            f"{val:+.3f}".replace(".", ","),
            ha="center",
            va="bottom" if val >= 0 else "top",
            color=color,
            fontsize=10,
            weight="bold",
        )
    a.set_ylim(-0.19, 0.102)
    a.set_xticks(years.annee)
    a.yaxis.set_major_formatter(FuncFormatter(lambda x, pos: f"{x:.2f}".replace(".", ",")))
    a.set_title("Effet moyen par année", loc="left", weight="bold", color=navy, fontsize=12, pad=14)
    b.axvline(0, color=gray, lw=1)
    df = est[est.groupe.eq("reduit")].set_index("serie").loc[list(DIRECTIONS)]
    for j, r in enumerate(df.itertuples()):
        b.plot([r.effet_bas * 100, r.effet_haut * 100], [j, j], lw=3, color="#88a4bb", solid_capstyle="round")
        b.scatter(r.effet * 100, j, color=navy, s=55, zorder=3)
    b.set_yticks(range(4), LABELS)
    b.set_ylim(3.6, -0.6)
    b.set_xlim(-0.21, 0.21)
    b.set_xticks([-0.2, -0.1, 0, 0.1, 0.2])
    b.xaxis.set_major_formatter(FuncFormatter(lambda x, pos: f"{x:.1f}".replace(".", ",")))
    b.set_title("Écart d’effet avec les autres jours", loc="left", weight="bold", color=navy, fontsize=12, pad=14)
    for axis, grid in ((a, "y"), (b, "x")):
        axis.grid(axis=grid, color="#dce4ec")
        axis.set_axisbelow(True)
        axis.tick_params(length=0, pad=7, labelcolor=gray)
        axis.spines[:].set_visible(False)
    fig.text(
        0.05,
        0.091,
        "À gauche, une valeur positive favorise le demi-budget. À droite, les traits indiquent les intervalles à 95 % estimés par blocs.",
        fontsize=10,
        color=gray,
    )
    fig.text(
        0.05,
        0.044,
        "Tous ces intervalles passent par zéro. Aucun indicateur ne distingue clairement les jours où réduire davantage aide.",
        fontsize=10,
        color=navy,
    )
    fig.savefig(DOC / "comparaison.png", dpi=135)
    plt.close(fig)


def contrasts(x):
    rows = []
    for name in DIRECTIONS:
        for period, frame in [
            ("total", x),
            *((str(y), g) for y, g in x.groupby("annee")),
            *((f"sans_{y}", x[x.annee != y]) for y in sorted(x.annee.unique())),
        ]:
            effects = {}
            for group in GROUPS[:2]:
                data = frame[frame.groupe.eq(group)]
                flag = data[name].gt(0)
                bad, other = summarize(data[flag]), summarize(data[~flag])
                effects[group] = {m: bad[m] - other[m] for m in METRICS}
                rows.append(
                    {
                        "serie": name,
                        "periode": period,
                        "groupe": group,
                        **{"defavorable_" + k: v for k, v in bad.items()},
                        **{"autre_" + k: v for k, v in other.items()},
                        **effects[group],
                    }
                )
            rows.append(
                {
                    "serie": name,
                    "periode": period,
                    "groupe": "interaction",
                    **{m: effects["reduit"][m] - effects["normal"][m] for m in METRICS},
                }
            )
    return pd.DataFrame(rows)


def annual(x):
    metrics = pd.read_csv(PRIOR / "bilan.csv", index_col="compte")
    rows = []
    for year, g in x[x.groupe.eq("reduit")].groupby("annee"):
        muted = metrics.loc[f"neutralise_{year}"]
        original = metrics.loc[A]
        rows.append(
            {
                "annee": year,
                **summarize(g),
                **{k: g[k].gt(0).mean() for k in DIRECTIONS},
                "solde_sans_reductions": muted.final,
                "apport_final": original.final - muted.final,
                "apport_annuel": original[str(year)] - muted[str(year)],
            }
        )
    return pd.DataFrame(rows)


def main():
    x, cal = audit()
    years = annual(x)
    stats = pd.DataFrame(groups(x))
    contrasts_all = contrasts(x)
    estimates = contrasts_all.loc[contrasts_all.periode.eq("total")].merge(
        intervals(x, cal), on=["serie", "groupe"], validate="1:1"
    )
    assert len(estimates) == 12
    save(stats, "groupes")
    save(years, "annees")
    save(contrasts_all, "stabilite")
    save(estimates, "comparaison")
    chart(years, estimates)
    files = [
        *DOC.glob("*.csv"),
        DOC / "protocole.md",
        DOC / "comparaison.png",
        *Path("scripts/research").glob("us_e119*.py"),
        Path("tests/test_us_e119_trajectoires.py"),
        Path("backtesting/winner_pilot_book.py"),
        Path("scripts/research/us_virtual30_replay.py"),
        Path("scripts/research/us_e117_hasard.py"),
        Path("scripts/research/us_e118_protection.py"),
        SRC / "decisions.parquet",
        SRC / "courbes.csv",
        PRIOR / "bilan.csv",
        OUT / "comptes.parquet",
        sim.b.SPLITS,
        *[sim.OUT / f"{s}.parquet" for s in ("open", "low", "close")],
    ]
    (DOC / "manifest.json").write_text(
        json.dumps({f.as_posix(): hashlib.sha256(f.read_bytes()).hexdigest() for f in files}, indent=2),
        encoding="utf-8",
    )
    print(stats.loc[stats.annee.eq("total")].to_string(index=False))


if __name__ == "__main__":
    main()
