"""Audit the drawdown in the three best full-period books, with no new trades."""

import os

import pandas as pd

from scripts.research.us_virtual30_train import DOC, OUT

NAMES = ["E33", "E28-E26", "P2"]
PEAK = "2026-06-01"
LOW = "2026-10-20"
COLORS = ["#007466", "#D56208", "#384AB2", "#972271", "#6F7F90"]
INK = "#162F40"
MUTED = "#516A7B"


def pct(v):
    return f"{v:+.2%}".replace(".", ",").replace("%", " %").replace("-", "−")


def usd(v):
    return f"{v:,.0f}".replace(",", " ").replace("-", "−") + " $"


def draw(p):
    os.environ.setdefault("MPLCONFIGDIR", str((OUT / "mpl").resolve()))
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D

    chart = 100 * (p / p.iloc[0] - 1)
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.spines.left": False,
            "axes.spines.bottom": False,
            "text.color": INK,
            "font.size": 11,
        }
    )
    fig = plt.figure(figsize=(13.2, 7.7), dpi=132, facecolor="white")
    ax = fig.add_axes([0.066, 0.222, 0.907, 0.56])
    fig.text(
        0.028, 0.944, "PORTEFEUILLES VIRTUELS US      /      BACKTEST 2026", color=COLORS[0], fontsize=10, weight="bold"
    )
    fig.text(0.028, 0.881, "E74-B5 prend de l’avance au printemps 2026", fontsize=23, weight="bold")
    fig.text(
        0.028,
        0.833,
        "Performance cumulée depuis le 31 décembre 2025, frais déduits. Chaque courbe part de 0 %.",
        color=MUTED,
        fontsize=12,
    )
    ax.set_xlim(chart.index.min(), pd.Timestamp("2026-12-31"))
    ax.set_ylim(-11, 68)
    ax.set_axisbelow(True)
    ax.grid(axis="y", color="#E0E7EA", lw=0.8)
    ax.axhline(0, color="#879CAB", lw=1.1)
    ax.axvspan(pd.Timestamp("2026-11-02"), chart.index.max(), color="#EDF0F3", zorder=-2)
    for j in [4, 2, 1, 0, 3]:
        col = chart.columns[j]
        ax.plot(
            chart.index,
            chart[col],
            lw=2.6 if j == 3 else 1.8 if j < 3 else 1.5,
            color=COLORS[j],
            linestyle="-" if j < 4 else (0, (4, 3)),
            alpha=0.96,
        )
    for d, tag in [
        ("2026-03-20", "20 mars"),
        (PEAK, "1ᵉʳ juin"),
        ("2026-08-17", "17 août  ·  +59,05 %"),
        (LOW, "20 oct."),
    ]:
        day = pd.Timestamp(d)
        ax.axvline(day, color="#93A2AA", lw=0.9, ls=":", zorder=0)
        ax.text(day, 64.8, tag, ha="center", color=COLORS[3] if d == "2026-08-17" else INK, fontsize=10, weight="bold")
        for k, c in enumerate([*NAMES, "E74-B5"]):
            ax.scatter(day, chart.loc[d, c], color=COLORS[k], edgecolor="white", s=30, zorder=6)
    ax.text(pd.Timestamp("2026-12-01"), 51.3, "Comptes\nen espèces", ha="center", color=MUTED, fontsize=10)
    dates = pd.date_range("2026-01-01", periods=12, freq="MS")
    ax.set_xticks(
        dates + pd.Timedelta(days=14),
        ["janv.", "févr.", "mars", "avr.", "mai", "juin", "juil.", "août", "sept.", "oct.", "nov.", "déc."],
    )
    ticks = list(range(-10, 61, 10))
    ax.set_yticks(ticks, [str(k).replace("-", "−") + " %" for k in ticks])
    ax.tick_params(length=0, pad=8, colors=MUTED, labelsize=10)
    for i, (name, col) in enumerate(zip(chart, COLORS, strict=True)):
        start = [0.03, 0.205, 0.415, 0.578, 0.815][i]
        fig.add_artist(
            Line2D([start, start + 0.025], [0.118, 0.118], color=col, linewidth=3, linestyle="-" if i < 4 else "--")
        )
        fig.text(
            start + 0.033, 0.107, name + "   " + pct(chart[name].iloc[-1] / 100), fontsize=12, color=col, weight="bold"
        )
    fig.text(
        0.03,
        0.04,
        "Dernier signal le 16 octobre. Dernières sorties le 2 novembre. SPY est un repère de marché hors dividendes.",
        color=MUTED,
        fontsize=10,
    )
    fig.savefig(DOC / "courbes_2026.png")
    plt.close(fig)


def run():
    nav = pd.read_csv(OUT / "principal/nav.csv", parse_dates=["date"], index_col="date")
    p = nav.loc["2025-12-31":, [*NAMES, "E74-B5"]].copy()
    p["SPY"] = pd.read_parquet(OUT / "close.parquet", columns=["SPY"]).SPY
    assert not p.isna().any().any() and p[NAMES].idxmax().eq(pd.Timestamp(PEAK)).all()
    assert p.loc[PEAK:, NAMES].idxmin().eq(pd.Timestamp(LOW)).all()
    draw(p)
    r = p / p.iloc[0] - 1
    r.to_csv(DOC / "courbes_2026.csv", sep=";", decimal=",", float_format="%.8f", encoding="utf-8-sig")
    o = pd.read_parquet(OUT / "principal/orders.parquet")
    fees = (o.qty * o.price * 0.0008).where(o.day.str.startswith("2026-"), 0).groupby(o["mode"]).sum()
    o = o[o["mode"].isin(NAMES)].copy()
    o["day"] = pd.to_datetime(o.day)
    o["entry"] = pd.to_datetime(o.entry)
    o = o[o.day.dt.year == 2026]
    o["fees"] = o.qty * o.price * 0.0008
    buys = o[o.reason.eq("OPEN")]
    assert buys.groupby(["day", "symbol"])["mode"].nunique().eq(3).all()
    trades = o.dropna(subset="pnl").sort_values("entry").copy()
    assert trades.groupby(["entry", "symbol", "day", "reason"])["mode"].nunique().eq(3).all()
    trades["gap"] = (
        nav.index.get_indexer(trades.entry)
        - pd.Series(nav.index.get_indexer(trades.day), index=trades.index)
        .groupby([trades["mode"], trades.symbol])
        .shift()
    )
    opened = trades[trades.entry.dt.year.eq(2026)]
    late = opened[opened.entry > PEAK]
    assert len(opened) == len(buys) and len(late) == 3 * 87
    f = late[late["mode"] == "E33"]
    losses = f.groupby("symbol").pnl.sum().nsmallest(5)
    assert f[f.symbol.isin(losses.index)].pnl.lt(0).all()
    a = pd.read_parquet(OUT / "enhanced.parquet")
    a = (
        a[a.date.between("2026-01-01", "2026-09-30") & a.long_probability.notna() & a.long_auc.ge(0.5)]
        .dropna(subset=["net"])
        .copy()
    )
    a["selected"] = a.long_rank.le(10) & a.long_probability.gt(0.5)
    a["win"] = a.net.gt(0)
    lines = [
        "# Pourquoi les trois premiers ont reculé en 2026",
        "",
        "![Performance cumulée des quatre portefeuilles et du SPY](courbes_2026.png)",
        "",
        "[Pourquoi E74-B5 finit devant en 2026 et quelles conséquences pour E111](analyse_e74_b5.md)",
        "",
        "E33, E28-E26 et P2 ont ouvert les mêmes 172 positions en 2026, aux mêmes dates. Elles ont aussi soldé les quatre positions héritées de 2025. Les dates et les motifs de sortie coïncident pour les 176 positions. Les montants investis diffèrent. E74-B5 a ouvert 158 positions, dont 43 communes avec E33 le même jour.",
        "",
        "## Évolution du capital",
        "",
        "Les rendements sont calculés depuis la clôture du 31 décembre 2025. SPY sert de repère de marché hors dividendes. Les portefeuilles ont conservé le capital accumulé depuis 2021.",
        "",
        "| Date | E33 | E28-E26 | P2 | E74-B5 | SPY |",
        "|:--|--:|--:|--:|--:|--:|",
    ]
    for d in [
        "2026-01-22",
        "2026-03-20",
        PEAK,
        "2026-06-30",
        "2026-07-31",
        "2026-08-17",
        "2026-08-31",
        "2026-09-30",
        "2026-10-16",
        LOW,
        "2026-11-02",
        "2026-12-30",
    ]:
        lines.append("| " + pd.Timestamp(d).strftime("%d/%m") + " | " + " | ".join(pct(v) for v in r.loc[d]) + " |")
    lines += [
        "",
        "| Compte | Fin 2025 | 1er juin | 20 octobre | Repli du 1er juin au 20 octobre | Fin 2026 | Frais en 2026 |",
        "|:--|--:|--:|--:|--:|--:|--:|",
    ]
    for name in [*NAMES, "E74-B5"]:
        s = p[name]
        lines.append(
            f"| {name} | {usd(s.iloc[0])} | {usd(s.loc[PEAK])} | {usd(s.loc[LOW])} | {pct(s.loc[LOW] / s.loc[PEAK] - 1)} | {usd(s.iloc[-1])} | {usd(fees[name])} |"
        )
    lines += [
        "",
        "Pour P2, le repli de janvier à mars a même été plus prononcé que celui de juin à octobre. Le 16 octobre, la dernière sélection exploitable précède la baisse de couverture Oracle sous 93 %. Dès le 2 novembre, les trois comptes ne détiennent plus aucune action. Une fin de graphique horizontale indique donc une absence de positions. La simulation ne permet pas de savoir ce qui se serait passé avec des sélections complètes en novembre et décembre.",
        "",
        "## Résultat net des positions selon la date d’achat",
        "",
        "Chaque position est suivie jusqu’à sa vente, même si elle franchit le 1er juin. Les gains sont donc différents des variations de capital entre deux clôtures, qui intègrent les positions encore ouvertes. Les montants sont nets de frais.",
        "",
        "| Achats | Positions par compte | Gagnantes E33 | Stops E33 | E33 | E28-E26 | P2 |",
        "|:--|--:|--:|--:|--:|--:|--:|",
    ]
    for label, subset in [("Du 1er janvier au 1er juin", opened[opened.entry <= PEAK]), ("Après le 1er juin", late)]:
        u = subset[subset["mode"] == "E33"]
        lines.append(
            f"| {label} | {len(u)} | {u.pnl.gt(0).sum()} | {u.reason.str.startswith('STOP').sum()} | "
            + " | ".join(usd(subset[subset["mode"] == k].pnl.sum()) for k in NAMES)
            + " |"
        )
    lines += [
        "",
        "Pour E33, les 58 stops après le sommet ont coûté 7 563 $ au total, dont cinq sorties sur saut de cours. Les 29 ventes à l’échéance ont rapporté 4 796 $ nets au total. Sur les 87 achats, 25 ont gagné de l’argent. Les 62 autres ont perdu de l’argent.",
        "",
        "### Titres qui ont le plus pesé sur E33 après le 1er juin",
        "",
        "| Titre | Achats | Gains nets |",
        "|:--|--:|--:|",
    ]
    for symbol, v in losses.items():
        lines.append(f"| {symbol} | {sum(f.symbol == symbol)} | {usd(v)} |")
    lines += [
        "",
        f"Ces cinq titres, identifiés après coup, cumulent {usd(losses.sum())} sur 15 achats tous perdants. Les retirer rétroactivement surestimerait la performance. Sur tous les titres, les 48 rachats dans les 20 séances suivant une sortie totalisent {usd(f[f.gap <= 20].pnl.sum())}. Les 39 autres achats totalisent {usd(f[f.gap > 20].pnl.sum())}. Les rachats ne suffisent donc pas à expliquer la baisse.",
        "",
        "## Le score LONG a-t-il averti de la dégradation ?",
        "",
        "Pour contrôler la sélection avant la gestion de portefeuille, chaque signal des trois premiers trimestres est évalué séparément. Chaque titre et chaque date comptent une fois. Le modèle donne un score de probabilité de gain. On le compare aux gains réellement observés dans la simulation journalière avec stop de 5 %, échéance de dix séances et frais de 0,08 % à chaque opération. Les autres candidats ont un score LONG disponible et satisfont le même seuil de qualité historique de 0,5 dans les 179 premiers rangs Oracle. Les signaux se chevauchent et ne sont pas indépendants. Les étiquettes d’octobre sont incomplètes.",
        "",
        "| Trimestre | Signaux retenus | Score moyen | Part gagnante | Rendement moyen par signal | Autres candidats |",
        "|:--|--:|--:|--:|--:|--:|",
    ]
    for q, g in a.groupby(a.date.dt.quarter):
        h = g[g.selected]
        lines.append(
            f"| T{q} | {len(h)} | {pct(h.long_probability.mean())[1:]} | {pct(h.win.mean())[1:]} | {pct(h.net.mean())} | {pct(g[~g.selected].net.mean())} |"
        )
    lines += [
        "",
        "Au troisième trimestre, la plupart des candidats sont en difficulté et le classement LONG ne protège pas de la baisse. Le score moyen reste élevé malgré le recul du taux de réussite. Ces observations motivent un contrôle de la calibration du modèle, sans démontrer une inversion permanente. La date du sommet a été repérée après coup et ne constitue pas un signal de vente utilisable à l’avance.",
        "",
        "[Courbes quotidiennes en fractions](courbes_2026.csv) · [Ordres complets](ordres.csv) · [Méthode et limites](README.md)",
    ]
    (DOC / "diagnostic_2026.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    run()
