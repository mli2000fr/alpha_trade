"""Audit E116 coverage, performance, and the 24 historical out-of-slate purchases."""

import hashlib
import json
import os
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.us_e116_b5 import CACHE, CONTROL, DOC, MODES, OLD, ref, sim

PRIOR = DOC.parent / "us_e115_stabilite_20261231/perimetre.csv"


def save(df, name):
    df.to_csv(DOC / f"{name}.csv", index=False, sep=";", decimal=",", float_format="%.8f", encoding="utf-8-sig")


def outside(closed, trace):
    frozen = pd.read_csv(PRIOR, sep=";", decimal=",", parse_dates=["entry"])
    target = frozen[
        (frozen.base == CONTROL) & (~frozen.top_b29) & (frozen.etat == "demi") & (frozen.entry.dt.year == 2026)
    ]
    assert len(target) == 24
    pnl = closed.pivot(index=["entry", "symbol"], columns="mode", values="pnl")
    out = target[["entry", "symbol", "pnl"]].join(pnl[[CONTROL, OLD, *MODES]], on=["entry", "symbol"])
    np.testing.assert_allclose(out.pnl, out[CONTROL], atol=1e-7, rtol=0)
    factors = trace.pivot(index="entry", columns="mode", values="factor").add_suffix("_facteur")
    out = out.join(factors, on="entry")
    out = out.join(trace.pivot(index="entry", columns="mode", values="delta").add_suffix("_delta"), on="entry")
    assert out.filter(like="_facteur").notna().all().all()
    save(out.drop(columns="pnl"), "achats_hors_top10")


def audit(case):
    folder = CACHE / case
    nav = pd.read_csv(folder / "courbes.csv", index_col="date", parse_dates=True)
    s = pd.read_csv(folder / "bilan.csv").set_index("portefeuille")
    orders = pd.read_parquet(folder / "ordres.parquet")
    trace = pd.read_parquet(folder / "decisions.parquet")
    trace["entry"] = pd.to_datetime(trace.entry)
    assert set(s.index) == set(nav) == set(orders["mode"])
    assert nav.index.is_unique and nav.index.is_monotonic_increasing and nav.gt(0).all().all()
    assert orders.day.max() <= "2026-11-02" and orders[orders.reason == "OPEN"].day.max() <= "2026-10-19"
    assert nav.loc["2026-11-02":].diff().fillna(0).eq(0).all().all()
    orders["delta"] = orders.qty.where(orders.side != "sell", -orders.qty)
    lots = orders.groupby(["mode", "symbol"]).delta
    assert lots.cumsum().ge(0).all() and lots.sum().eq(0).all()
    orders["fee"] = orders.price * orders.qty * ref.CASES[case][1]
    flows = -orders.delta * orders.price - orders.fee + orders.dividend.fillna(0)
    assert (sim.CAPITAL + flows.groupby(orders["mode"]).sum() - s.final).abs().max() < 1e-5
    closed = orders.dropna(subset=["pnl"]).copy()
    closed.entry = pd.to_datetime(closed.entry)
    assert closed.holding_days.between(0, 10).all()
    assert closed[closed.reason == "HORIZON_OPEN"].holding_days.eq(10).all()
    matrix = closed.pivot(index=["entry", "symbol"], columns="mode", values="pnl")
    best = matrix.nlargest(20, CONTROL)[[CONTROL, OLD, *MODES]]
    if case == "principal":
        outside(closed, trace)
        save(nav.reset_index(), "courbes")
        save(orders, "ordres")
        save(trace, "decisions")
    coverage = []
    for mode, t in trace.groupby("mode"):
        assert not t.date.duplicated().any()
        assert (t.factor == np.where(t.delta.le(0), 0.5, 1.0)).all()
        assert (nav.index.get_indexer(pd.to_datetime(t.entry)) == nav.index.get_indexer(t.date) + 1).all()
        base = s.loc[mode]
        fixed = s.loc[mode + " fixe"]
        cuts = t.loc[t.factor.eq(0.5), "propositions"].sum()
        if not cuts:
            np.testing.assert_allclose(nav[mode], nav[CONTROL], atol=1e-7, rtol=0)
        coverage.append(
            {
                "scenario": case,
                "variante": mode,
                "dates": len(t),
                "mesures": t.rho.count(),
                "trajectoires": t.delta.count(),
                "propositions": t.propositions.sum(),
                "propositions_evaluables": t.loc[t.delta.notna(), "propositions"].sum(),
                "reductions": cuts,
                "top20_conserves": best[mode].count(),
                "ecart_origine": base.final - s.loc[CONTROL, "final"],
                "ecart_E114_C": base.final - s.loc[OLD, "final"],
                "ecart_fixe": base.final - fixed.final,
                "avantage_repli": base.repli_max - fixed.repli_max,
                "double_critere": bool(cuts and base.final > fixed.final and base.repli_max >= fixed.repli_max),
            }
        )
    return nav, s, pd.DataFrame(coverage), best.reset_index().assign(scenario=case)


def dashboard(data):
    payload = {}
    for case, (nav, s, _, _) in data.items():
        names = {k: k + f" {v:.0f} %" for k, v in s.budget.items() if k.endswith(" fixe")}
        payload[case] = {
            "days": nav.index.strftime("%Y-%m-%d").tolist(),
            "nav": {names.get(k, k): nav[k].round(2).tolist() for k in nav},
            "rows": json.loads(s.rename(index=names).reset_index().to_json(orient="records")),
        }
    template = Path("scripts/research/us_virtual30_template.html").read_text(encoding="utf-8")
    template = template.replace("30 portefeuilles US", "E116").replace(
        "30 portefeuilles virtuels", "E116 · Corrélation propre à E74-B5"
    )
    template = template.replace('value="daily"', 'value="journalier"').replace('value="stress"', 'value="frais18"')
    template = template.replace(
        '<option value="recent">Nouveau départ en 2023</option>',
        '<option value="depart2024">Départ en 2024</option><option value="depart2026">Départ en 2026</option>',
    )
    template = template.replace(
        "selection=run.rows.slice(0,3).map(r=>r.portefeuille)", "selection=['E116-C','E74-B5','E116-A','E114-C']"
    )
    template = template.replace("Afficher les trois premiers", "Rétablir la sélection")
    template = template.replace(
        "E26 devient disponible en janvier 2022 et E42/E43 en avril 2022. Les données manquantes ne provoquent aucune réduction de taille.",
        "A mesure la liste B5, B les propositions d’achat et C les propositions face aux positions détenues. E114-C mesure le Top 10 B29. Les témoins fixes visent une exposition moyenne comparable.",
    )
    template = template.replace("['frais','Frais']", "['exposition','Exposition'],['frais','Frais']")
    assert "2023</option>" not in template and "slice(0,3)" not in template
    (DOC / "comparaison.html").write_text(
        template.replace("__PAYLOAD__", json.dumps(payload, separators=(",", ":"), allow_nan=False)), encoding="utf-8"
    )


def chart(nav):
    os.environ.setdefault("MPLCONFIGDIR", str((sim.OUT / "mpl").resolve()))
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.dates as md
    import matplotlib.pyplot as plt
    import matplotlib.ticker as mt

    navy = "#172f47"
    muted = "#47617a"
    fig, (a, b) = plt.subplots(2, 1, figsize=(12, 7.3), sharex=True, gridspec_kw={"height_ratios": [2.3, 1]})
    fig.subplots_adjust(left=0.09, right=0.85, top=0.81, bottom=0.15, hspace=0.22)
    fig.text(
        0.025, 0.924, "E116   /   Quelle corrélation utiliser pour E74-B5 ?", color=navy, fontsize=19, weight="bold"
    )
    colors = {"E116-C": "#007565", "E116-A": "#5262a0", OLD: "#9c5396", CONTROL: "#b3461b"}
    y = 20000
    for i, (name, color) in enumerate(colors.items()):
        n = nav[name]
        title = ["C · Achats et positions", "A · Liste B5", "E114-C · Liste B29", "E74-B5 et B"][i]
        fig.text([0.09, 0.36, 0.53, 0.76][i], 0.86, title, color=color, fontsize=11.5, weight="bold")
        a.plot(n, color=color, lw=2 if not i else 1.25, zorder=5 - i)
        y = min(n.iloc[-1], y - 940)
        a.annotate(
            f"{n.iloc[-1]:,.0f} $".replace(",", " "),
            (n.index[-1], n.iloc[-1]),
            xytext=(nav.index[-1] + pd.Timedelta(days=68), y),
            arrowprops={"arrowstyle": "-", "color": color, "relpos": (0, 0.5)},
            va="center",
            color=color,
            fontsize=11,
            weight="bold",
        )
        b.plot(100 * (n / n.cummax().clip(lower=5000) - 1), color=color, lw=1.5 if not i else 1.0, zorder=5 - i)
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
        "5 000 $ par compte  •  Frais inclus  •  Dernière sélection le 16 octobre 2026  •  Comptes soldés au plus tard le 2 novembre.",
        color=muted,
        fontsize=10,
    )
    fig.savefig(DOC / "comparaison.png", dpi=125)
    plt.close(fig)


def main():
    data = {name: audit(name) for name in ref.CASES}
    save(pd.concat([v[1].reset_index().assign(scenario=k) for k, v in data.items()]), "bilan")
    save(pd.concat([v[2] for v in data.values()]), "controles")
    save(pd.concat([v[3] for v in data.values()]), "grands_gagnants")
    save(pd.concat([pd.read_csv(CACHE / k / "expositions.csv").assign(scenario=k) for k in data]), "expositions")
    chart(data["principal"][0])
    dashboard(data)
    files = [
        *DOC.glob("*.csv"),
        DOC / "protocole.md",
        DOC / "comparaison.png",
        DOC / "comparaison.html",
        *Path("scripts/research").glob("us_e116*.py"),
        PRIOR,
        Path("scripts/research/us_virtual30_replay.py"),
        Path("scripts/research/us_e113_correlation.py"),
        Path("tests/test_us_e116_b5.py"),
    ]
    (DOC / "manifest.json").write_text(
        json.dumps({f.as_posix(): hashlib.sha256(f.read_bytes()).hexdigest() for f in files}, indent=2),
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
