"""E114 figures and paired audits on the same calendar as the original accounts."""

import hashlib
import json
import os
from pathlib import Path

import pandas as pd

from scripts.research.us_e114_correlation import ARMS, CACHE, DOC, prior, save, sim


def summarize(case):
    folder = CACHE / case
    nav = pd.read_csv(folder / "courbes.csv", index_col="date", parse_dates=True)
    s = pd.read_csv(folder / "bilan.csv").set_index("portefeuille")
    orders = pd.read_parquet(folder / "ordres.parquet")
    assert set(s.index) == set(nav) == set(orders["mode"])
    assert nav.index.is_unique and nav.index.is_monotonic_increasing and nav.gt(0).all().all()
    assert orders.day.max() <= "2026-11-02" and orders[orders.reason == "OPEN"].day.max() <= "2026-10-19"
    assert nav.loc["2026-11-02":].diff().fillna(0).eq(0).all().all()
    orders["delta"] = orders.qty.where(orders.side != "sell", -orders.qty)
    lots = orders.groupby(["mode", "symbol"]).delta
    assert lots.cumsum().ge(0).all() and lots.sum().eq(0).all()
    orders["fee"] = orders.price * orders.qty * prior.ref.CASES[case][1]
    flows = -orders.delta * orders.price - orders.fee + orders.dividend.fillna(0)
    assert (sim.CAPITAL + flows.groupby(orders["mode"]).sum() - s.final).abs().max() < 1e-5
    closed = orders.dropna(subset=["pnl"])
    assert closed.holding_days.between(0, 10).all()
    assert closed[closed.reason == "HORIZON_OPEN"].holding_days.eq(10).all()
    if case == "principal":
        save(nav.reset_index(), "courbes")
        save(orders, "ordres")
    comparisons = []
    trades = []
    for base, m in ARMS.items():
        fixed = m + " fixe"
        extra = s.loc[m, "final"] - s.loc[base, "final"]
        matched = s.loc[m, "final"] - s.loc[fixed, "final"]
        risk = s.loc[m, "repli_max"] - s.loc[fixed, "repli_max"]
        tradeset = closed[closed["mode"].isin([base, m])].pivot(index=["entry", "symbol"], columns="mode", values="pnl")
        best = tradeset.nlargest(20, base).rename(columns={base: "temoin", m: "variante"})
        trades.append(best.reset_index().assign(scenario=case, base=base))
        comparisons.append(
            {
                "scenario": case,
                "base": base,
                "variante": m,
                "gain_sur_base": extra,
                "gain_sur_fixe": matched,
                "avantage_repli_sur_fixe": risk,
                "double_critere": matched > 0 and risk >= 0,
                "gagnants_conserves": best.variante.count(),
                "gains_top20_base": best.temoin.sum(),
                "gains_top20_variante": best.variante.sum(),
            }
        )
    return nav, s, pd.DataFrame(comparisons), pd.concat(trades)


def dashboard(data):
    payload = {}
    for case, (nav, s, _, _) in data.items():
        names = {k: k + f" {v} %" for k, v in s.budget.items() if k.endswith(" fixe")}
        payload[case] = {
            "days": nav.index.strftime("%Y-%m-%d").tolist(),
            "nav": {names.get(k, k): nav[k].round(2).tolist() for k in nav},
            "rows": json.loads(s.rename(index=names).reset_index().to_json(orient="records")),
        }
    template = Path("scripts/research/us_virtual30_template.html").read_text(encoding="utf-8")
    template = template.replace("30 portefeuilles US", "E114").replace(
        "30 portefeuilles virtuels", "E114 · Quatre variantes de corrélation"
    )
    template = template.replace('value="daily"', 'value="journalier"').replace('value="stress"', 'value="frais18"')
    template = template.replace(
        '<option value="recent">Nouveau départ en 2023</option>',
        '<option value="depart2024">Départ en 2024</option><option value="depart2026">Départ en 2026</option>',
    )
    template = template.replace(
        "selection=run.rows.slice(0,3).map(r=>r.portefeuille)",
        "selection=['E114-A','E33',Object.keys(run.nav).find(k=>k.startsWith('E114-A fixe'))]",
    )
    template = template.replace("Afficher les trois premiers", "Rétablir E114-A")
    template = template.replace(
        "E26 devient disponible en janvier 2022 et E42/E43 en avril 2022. Les données manquantes ne provoquent aucune réduction de taille.",
        "A reprend E33, B reprend E37, C reprend E74-B5 et D reprend E105-B. Chaque témoin fixe est choisi uniquement selon la proximité de son exposition moyenne avec la variante.",
    )
    template = template.replace("['frais','Frais']", "['exposition','Exposition'],['frais','Frais']")
    assert "2023</option>" not in template and "slice(0,3)" not in template
    (DOC / "comparaison.html").write_text(
        template.replace("__PAYLOAD__", json.dumps(payload, separators=(",", ":"), allow_nan=False)), encoding="utf-8"
    )


def graph(nav):
    os.environ.setdefault("MPLCONFIGDIR", str((sim.OUT / "mpl").resolve()))
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.dates as md
    import matplotlib.pyplot as plt
    import matplotlib.ticker as mt

    navy = "#172f47"
    muted = "#47617a"
    colors = ["#007569", "#b74b20", "#6175a0"]
    fig, axes = plt.subplots(2, 2, figsize=(13, 8))
    fig.subplots_adjust(left=0.075, right=0.91, top=0.81, bottom=0.115, wspace=0.36, hspace=0.41)
    fig.text(
        0.028, 0.924, "E114   /   Même règle de corrélation, quatre stratégies", fontsize=20, color=navy, weight="bold"
    )
    for j, title in enumerate(["Budget variable", "Stratégie d’origine", "Budget fixe à exposition comparable"]):
        fig.text(0.075 + 0.26 * j, 0.86, title, color=colors[j], weight="bold", fontsize=12)
    for ax, (base, m) in zip(axes.flat, ARMS.items(), strict=True):
        ax.set_title(f"{m}   ·   {base}", loc="left", weight="bold", color=navy, pad=8, fontsize=12)
        ax.set_xlim(pd.Timestamp("2021-01-01"), nav.index[-1])
        ax.set_ylim(2900, 21000)
        prev = 22000
        for j, k in enumerate([m, base, m + " fixe"]):
            s = nav[k]
            ax.plot(s, color=colors[j], lw=1.55 if j == 0 else 1.1, zorder=4 - j)
            y = min(prev - 1750, s.iloc[-1])
            ax.annotate(
                f"{s.iloc[-1]:,.0f} $".replace(",", " "),
                (nav.index[-1], y),
                xytext=(5, 0),
                textcoords="offset points",
                va="center",
                color=colors[j],
                fontsize=10,
                weight="bold",
            )
            prev = y
        ax.set_yticks([5000, 10000, 15000, 20000])
        ax.yaxis.set_major_formatter(mt.FuncFormatter(lambda x, pos: f"{x:,.0f}".replace(",", " ")))
        ax.xaxis.set_major_locator(md.YearLocator())
        ax.xaxis.set_major_formatter(md.DateFormatter("%Y"))
        ax.grid(True, color="#dae3e9", alpha=0.7)
        ax.set_axisbelow(True)
        ax.tick_params(length=0, pad=6, labelcolor=muted)
        ax.spines[:].set_visible(False)
        ax.axvspan(prior.ref.LAST, nav.index[-1], color="#fff0d4")
    fig.text(
        0.075,
        0.035,
        "5 000 $ par compte  •  Frais inclus  •  Dernière sélection le 16 octobre 2026, puis liquidation au plus tard le 2 novembre.",
        color=muted,
        fontsize=11,
    )
    fig.savefig(DOC / "comparaison.png", dpi=130)
    plt.close(fig)


def main():
    data = {name: summarize(name) for name in prior.ref.CASES}
    save(pd.concat([v[1].reset_index() for v in data.values()]), "bilan")
    save(pd.concat([v[2] for v in data.values()]), "ecarts")
    save(pd.concat([v[3] for v in data.values()]), "grands_gagnants")
    save(pd.concat([pd.read_csv(CACHE / k / "grid.csv") for k in data]), "expositions")
    graph(data["principal"][0])
    dashboard(data)
    files = [
        *DOC.glob("*.csv"),
        DOC / "protocole.md",
        DOC / "comparaison.png",
        DOC / "comparaison.html",
        *Path("scripts/research").glob("us_e114*.py"),
        prior.DOC / "decisions.csv",
        Path("scripts/research/us_virtual30_replay.py"),
        Path("scripts/research/us_e113_correlation.py"),
    ]
    (DOC / "manifest.json").write_text(
        json.dumps({f.as_posix(): hashlib.sha256(f.read_bytes()).hexdigest() for f in files}, indent=2),
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
