"""E123. Examine calibration separately from profitability and ranking."""

import hashlib
import json
import os
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score

from scripts.research.us_e119_rapport import blocks
from scripts.research.us_e123_probabilites import CACHE, DOC, END, OUT, SCORES, SOURCE, VINTAGES, sim

BINS = [0, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.75, 0.85, 1.01]
NAMES = ["0-20", "20-30", "30-40", "40-50", "50-60", "60-70", "70-75", "75-85", "85-100"]


def save(x, name):
    x.to_csv(DOC / f"{name}.csv", index=False, sep=";", decimal=",", float_format="%.10f", encoding="utf-8-sig")


def prepare(x):
    x = x.copy()
    x["gain"] = x.net.gt(0).astype(float).where(x.net.notna())
    x["grand"] = x.net.ge(0.10).astype(float).where(x.net.notna())
    x["classe"] = pd.cut(x.p, BINS, right=False, labels=NAMES)
    x["annee"] = x.date.dt.year
    return x


def auc(x, c):
    return roc_auc_score(x.gain, x[c]) if x.gain.nunique() == 2 else np.nan


def describe(x):
    return {
        "n": len(x),
        "titres": x.symbol.nunique(),
        "jours": x.date.nunique(),
        "score": x.p.mean(),
        "gain": x.gain.mean(),
        "surestimation": (x.p - x.gain).mean(),
        "net": x.net.mean(),
        "grand": x.grand.mean(),
        "brier": ((x.p - x.gain) ** 2).mean(),
    }


def calendar_stats(x):
    stats = []
    for period, f in [("total", x), *((str(y), g) for y, g in x.groupby("annee"))]:
        stats.append({"periode": period, "classe": "total", **describe(f), "auc": auc(f, "p")})
        for label, g in f.groupby("classe", observed=True):
            stats.append({"periode": period, "classe": label, **describe(g)})
        for tag, group in [(">=80", f[f.p.ge(0.80)]), (">50", f[f.p.gt(0.5)])]:
            stats.append({"periode": period, "classe": tag, **describe(group)})
    return pd.DataFrame(stats)


def trend(x):
    x = x[x.delta.notna() & x.p.gt(0.5)].copy()
    x["direction"] = np.select([x.delta.gt(0), x.delta.lt(0)], ["hausse", "baisse"], default="stable")
    rows = []
    for period, f in [("total", x), *((str(y), g) for y, g in x.groupby("annee"))]:
        for tag, mask in [(">50", f.p.gt(0.5)), ("50-60", f.classe.eq("50-60")), ("75-85", f.classe.eq("75-85"))]:
            for label, g in f[mask].groupby("direction"):
                rows.append({"periode": period, "classe": tag, "direction": label, **describe(g)})
    # Each same-day, same 5-point score bin contributes one paired difference.
    x["tranche"] = np.floor(x.p * 20).astype(int)
    by = x.groupby(["date", "tranche", "direction"])[["net", "gain", "grand", "p"]].mean().unstack()
    diff = by.xs("hausse", axis=1, level=1) - by.xs("baisse", axis=1, level=1)
    return pd.DataFrame(rows), diff.dropna().reset_index()


def rank_summary(x):
    same = x[x.pct.notna()]
    return pd.DataFrame(
        [
            {"periode": period, "n": len(f), "auc_brut": auc(f, "p"), "auc_relatif": auc(f, "pct")}
            for period, f in [("total", same), *((str(y), g) for y, g in same.groupby("annee"))]
        ]
    )


def baskets(x, k=10):
    eligible = x[x.pct.notna()].copy()
    selections = {}
    daily = []
    for method, key in [("brut", "p"), ("relatif", "pct")]:
        order = eligible.sort_values(["date", key, "oracle_rank", "symbol"], ascending=[True, False, True, True])
        chosen = order.groupby("date").head(k)
        selections[method] = chosen.groupby("date").symbol.agg(frozenset)
        daily.append(
            chosen.groupby("date")
            .agg(
                n=("symbol", "size"),
                known=("net", "count"),
                net=("net", "mean"),
                gain=("gain", "mean"),
                grand=("grand", "mean"),
            )
            .add_suffix("_" + method)
        )
    t = pd.concat(daily, axis=1)
    assert t.n_brut.eq(t.n_relatif).all()
    t["change"] = selections["brut"] != selections["relatif"]
    t["complet"] = t.n_brut.eq(t.known_brut) & t.n_relatif.eq(t.known_relatif)
    for col in ("net", "gain", "grand"):
        t[col] = t[col + "_relatif"] - t[col + "_brut"]
    t.loc[~t.complet, [c for c in t if c.startswith(("net", "gain", "grand"))]] = np.nan
    return t.reset_index()


def paired_ci(daily, cal, w):
    fields = ["net", "gain", "grand"]
    data = daily.groupby("date")[fields].sum().reindex(cal, fill_value=0.0)
    n = daily.groupby("date").size().reindex(cal, fill_value=0)
    assert n.sum() == len(daily)
    sample = w @ np.column_stack([n, data])
    valid = sample[:, 0] > 0
    out = {"n": len(daily), "jours": daily.date.nunique(), "tirages": valid.sum()}
    for j, key in enumerate(fields):
        out["ecart_" + key] = daily[key].mean()
        if valid.any():
            out[key + "_bas"], out[key + "_haut"] = np.quantile(sample[valid, j + 1] / sample[valid, 0], [0.025, 0.975])
    return out


def levels(x, cal, w):
    arr = []
    for tag in ("75-85", "50-60"):
        z = x[x.classe.eq(tag)]
        daily = z.groupby("date").agg(
            n=("p", "size"), net=("net", "sum"), gain=("gain", "sum"), grand=("grand", "sum"), p=("p", "sum")
        )
        arr.append(daily.reindex(cal, fill_value=0.0).to_numpy())
    high, low = arr
    a, b = w @ high, w @ low
    valid = (a[:, 0] > 0) & (b[:, 0] > 0)
    result = {"tirages": int(valid.sum())}
    for j, key in enumerate(["net", "gain", "grand", "p"], 1):
        gap = a[valid, j] / a[valid, 0] - b[valid, j] / b[valid, 0]
        if len(gap):
            result["ecart_" + key] = high[:, j].sum() / high[:, 0].sum() - low[:, j].sum() / low[:, 0].sum()
            result[key + "_bas"], result[key + "_haut"] = np.quantile(gap, [0.025, 0.975])
    return result


def compare_baskets(frame, name, cal, w):
    daily = baskets(frame)
    ok = daily[daily.complet]
    rows = []
    for period, g in [
        ("total", ok),
        ("modifie", ok[ok.change]),
        *((str(y), s) for y, s in ok.groupby(ok.date.dt.year)),
    ]:
        r = {"population": name, "periode": period, "jours": len(g), "modifies": g.change.sum()}
        for key in ["net", "gain", "grand"]:
            r.update({key + "_" + k: g[key + "_" + k].mean() for k in ["brut", "relatif"]})
            r["ecart_" + key] = g[key].mean()
        if period in ("total", "modifie"):
            r.update(paired_ci(g, cal, w))
        rows.append(r)
    return pd.DataFrame(rows), daily.assign(population=name)


def analysis():
    x = prepare(pd.read_parquet(OUT / "oracle.parquet"))
    universe = prepare(
        pd.concat([pd.read_parquet(OUT / f"univers_{year}.parquet") for year in VINTAGES], ignore_index=True)
    )
    grid = pd.read_parquet(sim.OUT / "close.parquet", columns=["SPY"]).index
    cal = grid[(grid >= x.date.min()) & (grid <= x.date.max())]
    w = blocks(len(cal), seed=123).astype(float)
    frames = {"Oracle": x, "LONG": x[x.B], "B29": x[x.B29], "B5": x[x.B5], "Univers": universe}
    stat, slopes, ranks, tests, coverage = [], [], [], [], []
    for name, frame in frames.items():
        valid = frame[frame.net.notna()]
        coverage.append(
            {
                "population": name,
                "scores": len(frame),
                "resultats": len(valid),
                "delta": valid.delta.count(),
                "rang": valid.pct.count(),
            }
        )
        stat.append(calendar_stats(valid).assign(population=name))
        ranks.append(rank_summary(valid).assign(population=name))
        tests.append({"population": name, "test": "A", **levels(valid, cal, w)})
        high = valid[valid.p.ge(0.8)]
        biased = high.assign(gain=high.p - high.gain, net=high.net, grand=high.grand)
        uncertainty = paired_ci(biased, cal, w)
        tests.append(
            {
                "population": name,
                "test": "B",
                "n": len(high),
                "jours": high.date.nunique(),
                "biais": uncertainty["ecart_gain"],
                "biais_bas": uncertainty["gain_bas"],
                "biais_haut": uncertainty["gain_haut"],
                "tirages": uncertainty["tirages"],
            }
        )
        trend_data, matched = trend(valid)
        slopes.append(trend_data.assign(population=name))
        tests.append({"population": name, "test": "D", "ecart_score": matched.p.mean(), **paired_ci(matched, cal, w)})
    for tag in ("archive", "recalcul"):
        sample = x[x.net.notna()].copy()
        sample["delta"] = sample["delta_" + tag]
        trend_data, matched = trend(sample)
        slopes.append(trend_data.assign(population="Oracle_" + tag))
        tests.append(
            {"population": "Oracle_" + tag, "test": "D", "ecart_score": matched.p.mean(), **paired_ci(matched, cal, w)}
        )
    save(pd.DataFrame(coverage), "couverture")
    save(pd.concat(slopes), "trajectoire")
    save(pd.concat(ranks), "classement")
    save(pd.DataFrame(tests), "intervalles")
    stats = pd.concat(stat)
    save(stats, "calibration")
    quarters = []
    v = x[x.net.notna()]
    for period, g in v.groupby(v.date.dt.to_period("Q")):
        for label, sub in [("total", g), (">50", g[g.p.gt(0.50)]), ("LONG", g[g.B])]:
            quarters.append({"trimestre": str(period), "classe": label, **describe(sub), "auc": auc(sub, "p")})
    save(pd.DataFrame(quarters), "trimestres")
    save(
        pd.DataFrame(
            [
                {"mois": str(period), **describe(g), "auc": auc(g, "p")}
                for period, g in v[v.B].groupby(v.loc[v.B, "date"].dt.to_period("M"))
            ]
        ),
        "mensuel_long",
    )
    save(
        x[x.ecart.notna()]
        .groupby("annee")
        .ecart.agg(n="count", moyenne="mean", maximum="max", different=lambda v: v.gt(1e-5).sum())
        .reset_index(),
        "concordance",
    )
    pairs, trace = [], []
    for name in ("Oracle", "LONG"):
        original = frames[name]
        for tag in ("", "_archive", "_recalcul"):
            sub = original.copy()
            if tag:
                sub["pct"] = sub["pct" + tag]
                if tag == "_recalcul":
                    # Original membership and raw ranking stay fixed. Only the relative history changes.
                    sub.loc[sub.date.gt(END), "pct"] = np.nan
            summary, daily = compare_baskets(sub, name + tag, cal, w)
            pairs.append(summary)
            trace.append(daily)
    panels = pd.concat(pairs)
    save(panels, "paniers")
    save(pd.concat(trace), "quotidien")
    print(pd.DataFrame(coverage).to_string(index=False))
    print(
        panels[panels.periode.eq("total")][
            ["population", "jours", "modifies", "net_brut", "net_relatif", "net_bas", "net_haut"]
        ]
        .round(5)
        .to_string(index=False)
    )
    return stats, panels


def chart(stats, panels):
    os.environ.setdefault("MPLCONFIGDIR", str((sim.OUT / "mpl").resolve()))
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.ticker import FuncFormatter

    navy, gray, green, rust = "#162f47", "#485e73", "#007568", "#b04921"
    fig, (a, b) = plt.subplots(1, 2, figsize=(12, 5.75), gridspec_kw={"width_ratios": [1.25, 1]})
    fig.subplots_adjust(left=0.075, right=0.965, bottom=0.228, top=0.705, wspace=0.27)
    fig.text(
        0.028,
        0.90,
        "E123   /   Les scores LONG élevés surestiment la fréquence des gains",
        color=navy,
        fontsize=17,
        weight="bold",
    )
    fig.text(
        0.028,
        0.815,
        "Liste Oracle   •   181 827 signaux évalués   •   Achat à l’ouverture suivante   •   Stop de 5 %   •   Frais inclus",
        color=gray,
        fontsize=11,
    )
    a.plot([0, 95], [0, 95], ls="--", color="#8d9fab", lw=1.5)
    a.text(37, 71, "Calibration parfaite", rotation=27, fontsize=9.5, color=gray)
    for name, color in [("Oracle", green), ("Univers", "#5864a0")]:
        s = stats[(stats.population == name) & (stats.periode == "total") & stats.classe.isin(NAMES)]
        a.plot(100 * s.score, 100 * s.gain, color=color, lw=2, marker="o", ms=5)
    a.set_xlim(0, 95)
    a.set_ylim(0, 95)
    a.set_xlabel("Probabilité LONG moyenne de la tranche", labelpad=9, color=gray)
    a.set_title("Fréquence de gain observée", loc="left", weight="bold", color=navy, fontsize=12, pad=12)
    pct = FuncFormatter(lambda x, pos: f"{x:g} %")
    a.xaxis.set_major_formatter(pct)
    a.yaxis.set_major_formatter(pct)
    a.text(27, 9, "Oracle", color=green, weight="bold")
    a.text(53, 9, "Univers élargi", color="#5864a0", weight="bold")
    b.set_title("Top 10 après le filtre LONG", loc="left", weight="bold", color=navy, fontsize=12, pad=12)
    b.axvline(0, color=gray, lw=1)
    sub = panels[panels.population.eq("LONG") & panels.periode.ne("modifie")]
    for j, r in enumerate(sub.itertuples()):
        value = r.ecart_net * 100
        color = green if value >= 0 else rust
        b.barh(j, value, color=color, height=0.55)
        inside = value < -0.3
        anchor = -0.02 if inside else value + (0.013 if value >= 0 else -0.013)
        b.text(
            anchor,
            j,
            f"{value:+.3f}".replace(".", ","),
            ha="right" if value < 0 else "left",
            va="center",
            color="white" if inside else color,
            weight="bold",
            fontsize=10,
        )
    b.set_yticks(range(len(sub)), ["Ensemble", *map(str, range(2021, 2027))])
    b.set_ylim(len(sub) - 0.5, -0.5)
    b.set_xlim(-0.445, 0.17)
    b.set_xlabel("Écart de rendement en points", labelpad=9, color=gray)
    b.xaxis.set_major_formatter(FuncFormatter(lambda x, pos: f"{x:.1f}".replace(".", ",")))
    for axis in (a, b):
        axis.grid(axis="both" if axis == a else "x", color="#dce4ec")
        axis.set_axisbelow(True)
        axis.tick_params(length=0, pad=7, labelcolor=gray)
        axis.spines[:].set_visible(False)
    fig.text(
        0.03,
        0.049,
        "À droite, rendement moyen du classement relatif au titre moins celui du score brut, sur les mêmes dates et à nombre de titres égal.",
        fontsize=10,
        color=gray,
    )
    fig.savefig(DOC / "comparaison.png", dpi=135)
    plt.close(fig)
    month = pd.read_csv(DOC / "mensuel_long.csv", sep=";", decimal=",")
    month = month.loc[month.mois.between("2024-09", "2025-05")]
    fig, ax = plt.subplots(figsize=(10.5, 4.7))
    fig.subplots_adjust(left=0.085, right=0.96, bottom=0.22, top=0.75)
    fig.text(
        0.035,
        0.877,
        "Candidats LONG   /   Le décrochage de fin 2024 à début 2025",
        color=navy,
        fontsize=17,
        weight="bold",
    )
    fig.text(0.09, 0.79, "Probabilité moyenne annoncée", color=gray, weight="bold")
    fig.text(0.48, 0.79, "Part des signaux gagnants", color=green, weight="bold")
    ax.set_ylim(0, 70)
    ax.set_xlim(-0.3, 8.35)
    dates = np.arange(len(month))
    ax.plot(dates, month.score * 100, color=gray, lw=2, ls="--", marker="o")
    ax.plot(dates, month.gain * 100, color=green, lw=2.5, marker="o")
    for j, value in enumerate(month.gain * 100):
        ax.text(j, value - 6, f"{value:.1f} %".replace(".", ","), ha="center", color=green, weight="bold", fontsize=10)
    ax.set_xticks(dates, ["Sept. 24", "Oct.", "Nov.", "Déc.", "Janv. 25", "Févr.", "Mars", "Avril", "Mai"])
    ax.yaxis.set_major_formatter(pct)
    ax.grid(axis="y", color="#dce4ec")
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0, pad=7, labelcolor=gray)
    fig.text(
        0.035,
        0.055,
        "Mois du signal   •   Score supérieur à 50 % et AUC au moins égale à 0,50   •   Résultat connu au plus tard onze séances après le signal",
        color=gray,
        fontsize=9,
    )
    fig.savefig(DOC / "mensuel.png", dpi=135)
    plt.close(fig)


def main():
    stats, panels = analysis()
    chart(stats, panels)
    files = [
        *DOC.glob("*.csv"),
        DOC / "protocole.md",
        DOC / "comparaison.png",
        DOC / "mensuel.png",
        *Path("scripts/research").glob("us_e123*.py"),
        Path("tests/test_us_e123_probabilites.py"),
        Path("scripts/research/us_e119_rapport.py"),
        Path("modelFactory/oracle_path/directional.py"),
        SCORES,
        SOURCE / "observations.parquet",
        sim.OUT / "close.parquet",
        *[CACHE / f"{y}.parquet" for y in VINTAGES],
        *OUT.glob("*.parquet"),
    ]
    (DOC / "manifest.json").write_text(
        json.dumps({f.as_posix(): hashlib.sha256(f.read_bytes()).hexdigest() for f in files}, indent=2),
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
