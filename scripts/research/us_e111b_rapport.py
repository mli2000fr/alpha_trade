"""Audit cash, inventory, timing and matched trades, then build E111-B outputs."""

import hashlib
import json
import os
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.us_e111b_adaptatif import CACHE, CASES, DOC, MODES, sim, write

INIT = sim.CAPITAL
SOURCES = Path("scripts/research")
PAIRS = [("B1", "Top10"), ("B2", "Mix"), ("B3", "Top10"), ("B4", "B2"), ("B3", "Top10_75"), ("B4", "B2_75")]


def stats(nav):
    peak = nav.cummax().clip(lower=INIT)
    dd = nav / peak - 1
    end = nav.iloc[-1]
    annual = nav.groupby(nav.index.year).last()
    perf = annual / annual.shift().fillna(INIT) - 1
    days = (nav.index[-1] - nav.index[0]).days + 1
    return pd.DataFrame(
        {
            "final": end,
            "gain": end - INIT,
            "performance": end / INIT - 1,
            "annualise": (end / INIT) ** (365.2425 / days) - 1,
            "repli_max": dd.min(),
            "creux": dd.idxmin().dt.strftime("%Y-%m-%d"),
        }
    ).join(perf.T)


def audit(label):
    folder = CACHE / label
    nav = pd.read_csv(folder / "nav.csv", index_col="date", parse_dates=True)
    t = pd.read_parquet(folder / "trace.parquet")
    orders = pd.read_parquet(folder / "orders.parquet")
    assert set(orders["mode"]) == set(MODES)
    assert nav.index.is_unique and nav.index.is_monotonic_increasing
    assert nav.index[0] == pd.Timestamp(CASES[label][0]) and nav.index[-1] == pd.Timestamp("2026-12-30")
    assert orders.day.max() <= "2026-11-02" and orders[orders.reason == "OPEN"].day.max() <= "2026-10-19"
    assert nav.loc["2026-11-02":].diff().fillna(0).eq(0).all().all()
    assert t.positions.between(0, 5).all() and orders.qty.mod(1).eq(0).all()
    assert orders.loc[orders.reason == "OPEN", "weight"].le(0.200000001).all()
    orders["delta"] = orders.qty.where(orders.side != "sell", -orders.qty)
    lots = orders.groupby(["mode", "symbol"]).delta
    assert lots.cumsum().ge(0).all() and lots.sum().eq(0).all()
    fees = orders.price * orders.qty * CASES[label][1]
    orders["fee"] = fees
    orders["cash_flow"] = -orders.delta * orders.price - fees + orders.dividend.fillna(0)
    end = t.groupby("mode").last()
    cash = INIT + orders.groupby("mode").cash_flow.sum() - end.interest
    assert (cash - nav.iloc[-1][MODES]).abs().max() < 1e-5
    assert (orders.groupby("mode").fee.sum() - end.fees).abs().max() < 1e-5
    closed = orders.dropna(subset=["pnl"])
    assert closed.holding_days.between(0, 10).all()
    assert closed[closed.reason == "HORIZON_OPEN"].holding_days.eq(10).all()
    s = stats(nav[MODES])
    s["operations"] = closed.groupby("mode").size()
    s["gagnantes"] = closed.pnl.gt(0).groupby(closed["mode"]).mean()
    s["frais"] = end.fees
    s["exposition"] = t.groupby("mode").exposure.mean()
    s["au_16_octobre"] = nav.loc["2026-10-16"]
    s.index.name = "portefeuille"
    if label == "principal":
        write(nav[MODES].reset_index(), "courbes")
        write(orders.sort_values("day", kind="stable"), "ordres")
        write(stats(nav[["B1"] + [f"phase{i}" for i in range(1, 20)]]).rename_axis("phase").reset_index(), "grilles_B1")
        write(t, "comptes")
        effects(t, closed, s)
    return nav[MODES], s.sort_values("final", ascending=False)


def effects(trace, closed, summary):
    rows = []
    dates = trace.loc[(trace["mode"] == "Top10") & trace.alert, "date"].astype(str)
    for k, ref in PAIRS:

        def returns(name):
            return closed[closed["mode"] == name].set_index(["entry", "symbol"]).pnl

        a, b = returns(k), returns(ref)
        f = pd.concat([a.rename("variante"), b.rename("temoin")], axis=1).reset_index()
        f["alerte"] = f.entry.isin(dates)
        both = f.variante.notna() & f.temoin.notna()
        f["type"] = np.select(
            [~both & f.variante.notna(), ~both & f.temoin.notna(), both & f.temoin.gt(0)],
            ["variante seule", "témoin seul", "gains communs du témoin"],
            "pertes communes du témoin",
        )
        f["effet"] = f.variante.fillna(0) - f.temoin.fillna(0)
        assert abs(f.effet.sum() - (summary.loc[k, "final"] - summary.loc[ref, "final"])) < 0.01
        for (alert, kind), g in f.groupby(["alerte", "type"]):
            rows.append(
                {
                    "variante": k,
                    "temoin": ref,
                    "alerte": alert,
                    "type": kind,
                    "positions": len(g),
                    "effet": g.effet.sum(),
                }
            )
    write(pd.DataFrame(rows), "attribution")


def dashboard(results):
    payload = {}
    for name, (n, t) in results.items():
        payload[name] = {
            "days": n.index.strftime("%Y-%m-%d").tolist(),
            "nav": {s: n[s].round(2).tolist() for s in n},
            "rows": json.loads(t.reset_index().to_json(orient="records", double_precision=8)),
        }
    template = (SOURCES / "us_virtual30_template.html").read_text(encoding="utf-8")
    template = template.replace("30 portefeuilles US", "E111-B").replace(
        "30 portefeuilles virtuels", "E111-B · Classement adaptatif"
    )
    template = template.replace('value="daily"', 'value="journalier"').replace('value="stress"', 'value="frais18"')
    template = template.replace(
        '<option value="recent">Nouveau départ en 2023</option>',
        '<option value="depart2024">Départ en 2024</option><option value="depart2026">Départ en 2026</option>',
    )
    template = template.replace(
        "selection=run.rows.slice(0,3).map(r=>r.portefeuille)", "selection=['Top10','B1','B2','B3','B4']"
    )
    template = template.replace("Afficher les trois premiers", "Rétablir la sélection")
    template = template.replace(
        "E26 devient disponible en janvier 2022 et E42/E43 en avril 2022. Les données manquantes ne provoquent aucune réduction de taille.",
        "B1 suit le meilleur classement tous les 20 jours. B2 mélange Top 10 et B5. B3 et B4 réduisent les achats sur alerte. Mix conserve des poids égaux. Le suffixe _75 indique une réduction permanente à 75 %.",
    )
    template = template.replace("['frais','Frais']", "['exposition','Exposition'],['frais','Frais']")
    assert "2023</option>" not in template
    (DOC / "comparaison.html").write_text(
        template.replace("__PAYLOAD__", json.dumps(payload, separators=(",", ":"), allow_nan=False)), encoding="utf-8"
    )


def graph(n, s):
    os.environ.setdefault("MPLCONFIGDIR", str((sim.OUT / "mpl").resolve()))
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    ink = "#173247"
    muted = "#526A79"
    colors = {"Top10": "#173247", "B1": "#3966C1", "B2": "#B85417", "B3": "#00816B", "B4": "#933A87"}
    plt.rcParams.update(
        {
            "text.color": ink,
            "font.family": "DejaVu Sans",
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.spines.left": False,
            "axes.spines.bottom": False,
            "font.size": 10,
        }
    )
    fig = plt.figure(figsize=(13, 7.6), dpi=125, facecolor="white")
    fig.text(0.035, 0.945, "E111-B    /    MARCHÉ US    •    SIMULATION À 5 000 $", color=colors["B3"], weight="bold")
    fig.text(0.035, 0.88, "Le Top 10 finit devant les quatre variantes adaptatives", weight="bold", size=20)
    fig.text(
        0.035,
        0.833,
        "Capital net en dollars, frais de 0,08 % par côté. Chaque portefeuille conserve ses positions au changement de classement.",
        color=muted,
    )
    ax = fig.add_axes([0.08, 0.40, 0.73, 0.365])
    ax.set_xlim(n.index[0], n.index[-1])
    ax.set_ylim(2900, 18100)
    ticks = list(range(4000, 18001, 2000))
    ax.set_yticks(ticks, [f"{v:,}".replace(",", " ") for v in ticks])
    ax.set_xticks(pd.to_datetime([f"{y}-07-01" for y in range(2021, 2027)]), [str(y) for y in range(2021, 2027)])
    ax.axhline(5000, ls="--", color="#a0a9b5", lw=1)
    ax.set_axisbelow(True)
    ax.grid(axis="y", color="#dfe6ea")
    ax.tick_params(length=0, pad=7, colors=muted)
    for k, c in reversed(list(colors.items())):
        ax.plot(n.index, n[k], lw=1.6, color=c)
    for k, h in zip(colors, [15600, 13600, 9300, 11400, 7300], strict=True):
        ax.annotate(
            "",
            xy=(1.03, h),
            xycoords=("axes fraction", "data"),
            xytext=(1, n[k].iloc[-1]),
            textcoords=("axes fraction", "data"),
            arrowprops={"arrowstyle": "-", "color": colors[k], "lw": 1.2},
        )
        ax.text(
            1.035,
            h,
            f"{k}   {n[k].iloc[-1]:,.0f} $".replace(",", " "),
            transform=ax.get_yaxis_transform(),
            color=colors[k],
            weight="bold",
            va="center",
        )
    fig.text(0.035, 0.30, "Plus forte baisse entre un sommet et une clôture ultérieure", weight="bold", size=13)
    for i, (k, c) in enumerate(colors.items()):
        x = 0.037 + i * 0.191
        fig.text(x, 0.235, k, color=c, weight="bold", size=11)
        fig.text(
            x,
            0.172,
            f"{s.loc[k, 'repli_max']:.2%}".replace(".", ",").replace("-", "−").replace("%", " %"),
            color=c,
            size=18,
            weight="bold",
        )
        fig.text(x, 0.127, f"Exposition moyenne {s.loc[k, 'exposition']:.0%}".replace("%", " %"), color=muted, size=9)
    fig.text(
        0.035,
        0.05,
        "Les signaux s’arrêtent le 16 octobre 2026. Toutes les positions sont soldées au plus tard le 2 novembre.",
        color=muted,
    )
    fig.savefig(DOC / "e111b.png")
    plt.close(fig)


def run():
    results = {name: audit(name) for name in CASES}
    full = pd.concat([s for n, s in results.values()], keys=CASES, names=["scenario", "portefeuille"])
    write(full.reset_index(), "resultats")
    main, s = results["principal"]
    dashboard(results)
    graph(main, s)
    files = [
        *DOC.glob("*.csv"),
        DOC / "protocole.md",
        DOC / "e111b.png",
        DOC / "comparaison.html",
        SOURCES / "us_e111b_adaptatif.py",
        SOURCES / "us_e111b_rapport.py",
        SOURCES / "us_e111_fiabilite.py",
        SOURCES / "us_virtual30_replay.py",
        SOURCES / "us_virtual30_b5.py",
        sim.OUT / "enhanced.parquet",
        sim.OUT / "slates.parquet",
        sim.OUT / "controle_b5.csv",
        sim.OUT / "controle_b5_2026.csv",
        Path("backtesting/winner_pilot_book.py"),
    ]
    sums = {}
    for f in files:
        with f.open("rb") as stream:
            sums[f.as_posix()] = hashlib.file_digest(stream, "sha256").hexdigest()
    (DOC / "manifest.json").write_text(json.dumps(sums, indent=2), encoding="utf-8")
    print(s[["final", "performance", "repli_max", "exposition", 2026]].round(4).to_string())
    print(full.final.unstack(0).round(1).to_string())


if __name__ == "__main__":
    run()
