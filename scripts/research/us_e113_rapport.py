"""Audit E113 positions, explain matched trades, publish figures and daily series."""

import hashlib
import json
import os
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.us_e111b_rapport import stats
from scripts.research.us_e113_correlation import CACHE, DOC, ref, save, sim

INIT = sim.CAPITAL
SOURCES = Path("scripts/research")


def trades(closed, other):
    def series(name):
        return closed.loc[closed["mode"] == name].set_index(["entry", "symbol"], verify_integrity=True).pnl

    pair = pd.concat([series("E113").rename("E113"), series(other).rename("temoin")], axis=1).reset_index()
    pair["reference"] = other
    pair["ecart"] = pair.E113.fillna(0) - pair.temoin.fillna(0)
    pair["type"] = np.select(
        [pair.E113.isna(), pair.temoin.isna(), pair.temoin.gt(0)],
        ["absent E113", "propre E113", "gain commun du témoin"],
        "perte commune du témoin",
    )
    return pair


def details(t, closed, nav):
    rows = []
    dates = t[t["mode"] == "E113"].set_index("date").factor
    dates.index = dates.index.astype(str)
    for k in ("B29", "Comparable", "Fixe75"):
        p = trades(closed, k)
        p["facteur"] = p.entry.map(dates)
        assert p.facteur.notna().all()
        delta = t.groupby("mode").interest.last()
        assert abs(p.ecart.sum() - delta.E113 + delta[k] - (nav.E113.iloc[-1] - nav[k].iloc[-1])) < 1e-5
        rows.append(p)
    pairs = pd.concat(rows, ignore_index=True)
    save(pairs, "appariement")
    save(pairs.sort_values("temoin", ascending=False).groupby("reference").head(20), "grands_gagnants")
    save(
        pairs.groupby(["reference", "facteur", "type"])
        .agg(n=("symbol", "size"), ecart=("ecart", "sum"), temoin=("temoin", "sum"), E113=("E113", "sum"))
        .reset_index(),
        "attribution",
    )


def blocks(nav):
    # Descriptive paired circular block bootstrap of daily log changes. Same paths, no retraining.
    logs = np.log(nav / nav.shift().fillna(INIT))
    n = len(logs)
    starts = np.random.default_rng(113).integers(n, size=(5000, (n + 59) // 60))
    idx = ((starts[:, :, None] + np.arange(60)) % n).reshape(len(starts), -1)[:, :n]
    rows = []
    for k in ("B29", "Comparable", "Fixe75"):
        excess = logs.E113 - logs[k]
        lo, hi = np.quantile(excess.to_numpy()[idx].mean(axis=1) * 252, [0.025, 0.975])
        rows.append({"temoin": k, "ecart_log_annualise": excess.mean() * 252, "bas95": lo, "haut95": hi})
    save(pd.DataFrame(rows), "incertitude")


def audit(label):
    folder = CACHE / label
    t = pd.read_parquet(folder / "trace.parquet")
    orders = pd.read_parquet(folder / "orders.parquet")
    nav = t.pivot(index="date", columns="mode", values="nav")
    nav.index = pd.to_datetime(nav.index)
    assert nav.index.is_unique and nav.index.is_monotonic_increasing and np.isfinite(nav).all().all()
    assert nav.index[0] == pd.Timestamp(ref.CASES[label][0]) and nav.index[-1] == pd.Timestamp("2026-12-30")
    assert orders.day.max() <= "2026-11-02" and orders[orders.reason == "OPEN"].day.max() <= "2026-10-19"
    assert nav.loc["2026-11-02":].diff().fillna(0).eq(0).all().all()
    assert t.positions.between(0, 5).all() and orders.qty.mod(1).eq(0).all() and orders.qty.gt(0).all()
    assert orders.loc[orders.reason == "OPEN", "weight"].le(0.200000001).all()
    orders["delta"] = orders.qty.where(orders.side != "sell", -orders.qty)
    lots = orders.groupby(["mode", "symbol"]).delta
    assert lots.cumsum().ge(0).all() and lots.sum().eq(0).all()
    orders["fee"] = orders.price * orders.qty * ref.CASES[label][1]
    orders["cash_flow"] = -orders.delta * orders.price - orders.fee + orders.dividend.fillna(0)
    end = t.groupby("mode").last()
    cash = INIT + orders.groupby("mode").cash_flow.sum() - end.interest
    assert (cash - nav.iloc[-1]).abs().max() < 1e-5
    assert (orders.groupby("mode").fee.sum() - end.fees).abs().max() < 1e-5
    closed = orders.dropna(subset=["pnl"])
    assert closed.holding_days.between(0, 10).all()
    assert closed[closed.reason == "HORIZON_OPEN"].holding_days.eq(10).all()
    assert orders[orders.reason == "OPEN"].groupby("mode").size().equals(closed.groupby("mode").size())
    s = stats(nav)
    s["operations"] = closed.groupby("mode").size()
    s["gagnantes"] = closed.pnl.gt(0).groupby(closed["mode"]).mean()
    s["frais"] = end.fees
    s["exposition"] = t.groupby("mode").exposure.mean()
    s["facteur_fixe"] = t.groupby("mode").factor.first().where(s.index != "E113")
    s.index.name = "portefeuille"
    if label == "principal":
        save(nav.reset_index(), "courbes")
        save(orders.sort_values("day", kind="stable"), "ordres")
        save(t, "comptes")
        details(t, closed, nav)
        blocks(nav)
    return nav, s.sort_values("final", ascending=False)


def dashboard(results):
    payload = {}
    for name, (n, t) in results.items():
        factor = int(round(100 * t.loc["Comparable", "facteur_fixe"]))
        new = {"Comparable": f"Étalon {factor} %"}
        payload[name] = {
            "days": n.index.strftime("%Y-%m-%d").tolist(),
            "nav": {new.get(s, s): n[s].round(2).tolist() for s in n},
            "rows": json.loads(t.rename(index=new).reset_index().to_json(orient="records", double_precision=8)),
        }
    template = (SOURCES / "us_virtual30_template.html").read_text(encoding="utf-8")
    template = template.replace("30 portefeuilles US", "E113").replace(
        "30 portefeuilles virtuels", "E113 · Corrélation des candidats LONG"
    )
    template = template.replace('value="daily"', 'value="journalier"').replace('value="stress"', 'value="frais18"')
    template = template.replace(
        '<option value="recent">Nouveau départ en 2023</option>',
        '<option value="depart2024">Départ en 2024</option><option value="depart2026">Départ en 2026</option>',
    )
    template = template.replace(
        "selection=run.rows.slice(0,3).map(r=>r.portefeuille)",
        "selection=['E113','B29',Object.keys(run.nav).find(k=>k.startsWith('Étalon'))]",
    )
    template = template.replace("Afficher les trois premiers", "Rétablir la sélection").replace(
        "jusqu’à cinq", "jusqu’à quatre"
    )
    template = template.replace(
        "E26 devient disponible en janvier 2022 et E42/E43 en avril 2022. Les données manquantes ne provoquent aucune réduction de taille.",
        "E113 divise le budget des nouveaux achats par deux quand la corrélation ne progresse pas. Fixe75 applique toujours 75 % du budget. L’étalon fixe est choisi après simulation pour sa proximité d’exposition avec E113.",
    )
    template = template.replace("['frais','Frais']", "['exposition','Exposition'],['frais','Frais']")
    assert "2023</option>" not in template and "slice(0,3)" not in template
    (DOC / "comparaison.html").write_text(
        template.replace("__PAYLOAD__", json.dumps(payload, separators=(",", ":"), allow_nan=False)), encoding="utf-8"
    )


def graph(nav, s):
    os.environ.setdefault("MPLCONFIGDIR", str((sim.OUT / "mpl").resolve()))
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.dates as md
    import matplotlib.pyplot as plt
    import matplotlib.ticker as mt

    navy = "#182e47"
    muted = "#47617a"
    fig, (a, b) = plt.subplots(2, 1, figsize=(12, 7.3), sharex=True, gridspec_kw={"height_ratios": [2.3, 1]})
    fig.subplots_adjust(left=0.09, right=0.865, top=0.81, bottom=0.15, hspace=0.22)
    fig.text(
        0.025, 0.924, "E113   /   Évolution de 5 000 $ investis en janvier 2021", color=navy, fontsize=19, weight="bold"
    )
    colors = {"E113": "#017664", "B29": "#b3461b", "Comparable": "#5262a0"}
    for i, (name, color) in enumerate(colors.items()):
        n = nav[name]
        title = {
            "E113": "E113 · Budget variable",
            "B29": "B29 · Budget intégral",
            "Comparable": f"Étalon · Budget fixe à {s.loc['Comparable', 'facteur_fixe']:.0%}",
        }[name]
        fig.text(0.09 + i * 0.294, 0.86, title, color=color, fontsize=12, weight="bold")
        a.plot(n, color=color, lw=2 if not i else 1.35, zorder=4 - i)
        a.annotate(
            f"{n.iloc[-1]:,.0f} $".replace(",", " "),
            (n.index[-1], n.iloc[-1]),
            xytext=(8, 0),
            textcoords="offset points",
            va="center",
            color=color,
            fontsize=11,
            weight="bold",
        )
        b.plot(100 * (n / n.cummax().clip(lower=INIT) - 1), color=color, lw=1.5 if not i else 1.05, zorder=4 - i)
    a.yaxis.set_major_formatter(mt.FuncFormatter(lambda x, pos: f"{x:,.0f}".replace(",", " ")))
    b.yaxis.set_major_formatter(mt.FuncFormatter(lambda x, pos: f"{x:.0f} %"))
    b.xaxis.set_major_locator(md.YearLocator())
    b.xaxis.set_major_formatter(md.DateFormatter("%Y"))
    for axis in (a, b):
        axis.set_xlim(pd.Timestamp("2021-01-01"), nav.index[-1])
        axis.grid(True, color="#dae3e9", alpha=0.72)
        axis.set_axisbelow(True)
        axis.tick_params(length=0, pad=7, labelcolor=muted)
        axis.spines[:].set_visible(False)
        axis.axvspan(ref.LAST, nav.index[-1], color="#fff0d4")
    b.set_title("Baisse depuis le dernier sommet", loc="left", color=navy, fontsize=11, weight="bold")
    fig.text(
        0.09,
        0.044,
        "Frais inclus  •  Dernière sélection le 16 octobre 2026  •  Toutes les positions sont soldées au plus tard le 2 novembre.",
        color=muted,
        fontsize=10,
    )
    fig.savefig(DOC / "comparaison.png", dpi=145)
    plt.close(fig)


def main():
    results = {name: audit(name) for name in ref.CASES}
    table = pd.concat([s.reset_index().assign(scenario=k) for k, (_, s) in results.items()], ignore_index=True)
    save(table, "bilan")
    save(pd.concat([pd.read_csv(CACHE / k / "grid.csv").assign(scenario=k) for k in results]), "expositions")
    graph(*results["principal"])
    dashboard(results)
    files = [
        *DOC.glob("*.csv"),
        DOC / "protocole.md",
        DOC / "comparaison.png",
        DOC / "comparaison.html",
        *SOURCES.glob("us_e113*.py"),
        Path("tests/test_us_e113_correlation.py"),
        *[SOURCES / f"us_{x}.py" for x in ("e111b_adaptatif", "e111b_rapport", "e112_signaux", "virtual30_replay")],
        *[sim.OUT / f"{n}.parquet" for n in ("open", "close", "low", "enhanced", "slates")],
    ]
    (DOC / "manifest.json").write_text(
        json.dumps({f.as_posix(): hashlib.sha256(f.read_bytes()).hexdigest() for f in files}, indent=2),
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
