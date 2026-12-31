"""E124. Walk-forward monitoring and pooled calibration of eligible LONG signals."""

import hashlib
import json
import os
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression

from scripts.research.us_e119_rapport import blocks
from scripts.research.us_e123_probabilites import DOC as PREV
from scripts.research.us_e123_probabilites import END, OUT, sim

DOC = Path("doc/backtesting/us_e124_recalibrage_20261231")
SOURCE = OUT / "oracle.parquet"
GRID = sim.OUT / "close.parquet"
METHODS = ["p", "cumul", "long126", "court20", "calibre", "traj", "recalcul"]
RANKS = ["p", "calibre", "traj"]
LAG = 11
WINDOW = 126


def update_alert(state, recent, prior, n_recent, n_prior):
    if n_recent < 30 or n_prior < 70:
        return state
    gap = prior - recent
    return bool(gap > 0.05 + 1e-12 if state else gap >= 0.10 - 1e-12)


def replay(x, cal):
    """Use session offsets, never the number of dates with signals."""
    assert cal.is_unique and cal.is_monotonic_increasing
    assert not x.duplicated(["date", "symbol"]).any() and x.date.isin(cal).all()
    x = x.sort_values(["date", "symbol"]).reset_index(drop=True)
    loc = cal.get_indexer(x.date)
    bounds = np.searchsorted(loc, np.arange(len(cal) + 1))
    y = np.where(x.net.notna(), x.net.gt(0).astype(float), np.nan)
    features = np.column_stack([x.p - 0.5, x.delta.fillna(0), x.delta_recalcul.fillna(0)]) / 0.10
    scores = np.full((len(x), 3), np.nan)
    days = []
    state = None
    for j in range(WINDOW + LAG - 1, len(cal)):
        stop = j - LAG + 1
        left, mid, right = bounds[[stop - WINDOW, stop - 20, stop]]
        train = np.arange(left, right)
        train = train[np.isfinite(y[train])]
        if len(train) < 100 or np.unique(y[train]).size < 2:
            continue
        a, b = y[train[train < mid]], y[train[train >= mid]]
        prior = a.mean() if len(a) else np.nan
        recent = b.mean() if len(b) else np.nan
        state = update_alert(state, recent, prior, len(b), len(a))
        day = {
            "date": cal[j],
            "dernier_signal_admis": cal[stop - 1],
            "n20": len(b),
            "n106": len(a),
            "cumul": np.nanmean(y[:right]),
            "long126": y[train].mean(),
            "court20": recent,
            "precedent106": prior,
            "retard": prior - recent,
            "alerte": state,
        }
        idx = slice(bounds[j], bounds[j + 1])
        if idx.start != idx.stop:
            for k, cols in enumerate(([0], [0, 1], [0, 2])):
                model = LogisticRegression(C=1.0, solver="lbfgs", tol=1e-8, max_iter=300)
                model.fit(features[train][:, cols], y[train])
                assert model.n_iter_[0] < model.max_iter
                scores[idx, k] = model.predict_proba(features[idx][:, cols])[:, 1]
                if k == 0:
                    day["pente"] = model.coef_[0, 0]
                if k == 1:
                    day["coef_delta"] = model.coef_[0, 1]
        days.append(day)
    daily = pd.DataFrame(days)
    x[["calibre", "traj", "recalcul"]] = scores
    x["gain"] = y
    return x.merge(daily, on="date", validate="m:1"), daily


def baskets(x, k=10):
    daily = []
    for key in RANKS:
        order = x.sort_values(["date", key, "oracle_rank", "symbol"], ascending=[True, False, True, True])
        top = order.groupby("date").head(k)
        stats = top.groupby("date").agg(
            n=("symbol", "size"),
            connus=("net", "count"),
            net=("net", "mean"),
            liste=("symbol", lambda s: " ".join(sorted(s))),
        )
        daily.append(stats.add_suffix("_" + key))
    t = pd.concat(daily, axis=1)
    assert all(t["n_" + m].eq(t.n_p).all() for m in RANKS)
    t["complet"] = np.logical_and.reduce([t["connus_" + m].eq(t.n_p) for m in RANKS])
    t.loc[~t.complet, ["net_" + m for m in RANKS]] = np.nan
    t["alerte"] = x.groupby("date").alerte.first()
    t["net_demi"] = t.net_p * t.alerte.map({True: 0.5, False: 1.0})
    t["modif_B"] = t.liste_p.ne(t.liste_calibre)
    t["modif_D"] = t.liste_calibre.ne(t.liste_traj)
    return t.reset_index()


def periods(x):
    yield "total", x
    for year, f in x.groupby(x.date.dt.year):
        yield str(year), f


def summary(x):
    rows = []
    for period, group in periods(x):
        for label, f in [("tous", group), ("historique", group[group.delta.notna()])]:
            for m in METHODS:
                rows.append(
                    {
                        "periode": period,
                        "population": label,
                        "methode": m,
                        "n": len(f),
                        "dates": f.date.nunique(),
                        "score": f[m].mean(),
                        "gain": f.gain.mean(),
                        "brier": ((f[m] - f.gain) ** 2).mean(),
                    }
                )
    return pd.DataFrame(rows)


def basket_stats(t):
    rows = []
    for period, g in periods(t):
        for label, f in [("tous", g), ("alerte", g[g.alerte]), ("normal", g[~g.alerte]), ("D_modifie", g[g.modif_D])]:
            rows.append(
                dict(
                    periode=period,
                    groupe=label,
                    dates=len(f),
                    modif_B=f.modif_B.sum(),
                    modif_D=f.modif_D.sum(),
                    **f[["net_p", "net_calibre", "net_traj", "net_demi"]].mean(),
                )
            )
    return pd.DataFrame(rows)


def intervals(x, t, cal):
    w = blocks(len(cal), seed=124).astype(float)
    rows = []

    def paired(name, f, diff):
        z = diff.groupby(f.date).agg(["sum", "count"]).reindex(cal, fill_value=0)
        assert z["count"].sum() == len(f)
        sums, counts = (w @ z.to_numpy()).T
        draws = sums[counts > 0] / counts[counts > 0]
        lo, hi = np.quantile(draws, [0.025, 0.975])
        rows.append({"test": name, "n": len(f), "ecart": diff.mean(), "bas": lo, "haut": hi, "tirages": len(draws)})

    for m, ref in [
        ("long126", "p"),
        ("long126", "cumul"),
        ("court20", "long126"),
        ("calibre", "p"),
        ("calibre", "long126"),
        ("traj", "calibre"),
        ("recalcul", "calibre"),
    ]:
        paired("brier_" + m + "-" + ref, x, (x[m] - x.gain) ** 2 - (x[ref] - x.gain) ** 2)
    h = x[x.delta.notna()]
    paired("brier_historique_traj-calibre", h, (h.traj - h.gain) ** 2 - (h.calibre - h.gain) ** 2)
    for m, ref in [("net_calibre", "net_p"), ("net_traj", "net_calibre"), ("net_traj", "net_p"), ("net_demi", "net_p")]:
        paired(m + "-" + ref, t, t[m] - t[ref])
    return pd.DataFrame(rows)


def episodes(days, t):
    events = []
    start = None
    for d, alarm in days[["date", "alerte"]].itertuples(index=False):
        if alarm and start is None:
            start = d
        if not alarm and start is not None:
            events.append((start, d))
            start = None
    if start is not None:
        events.append((start, pd.NaT))
    rows = []
    for begin, end in events:
        g = days[days.date.ge(begin) & (pd.isna(end) | days.date.lt(end))]
        f = t[t.date.isin(g.date)]
        rows.append(
            {
                "debut": begin,
                "retour": end,
                "seances": len(g),
                "paniers": len(f),
                "net_p": f.net_p.mean(),
                "net_demi": f.net_demi.mean(),
            }
        )
    return pd.DataFrame(rows)


def chart(days, monthly):
    os.environ.setdefault("MPLCONFIGDIR", str((sim.OUT / "mpl").resolve()))
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.ticker import PercentFormatter

    navy, gray, green, red = "#162f47", "#54687e", "#007568", "#ae4227"
    fig, (a, b) = plt.subplots(2, 1, figsize=(11, 6.7), height_ratios=[1.35, 1])
    fig.subplots_adjust(left=0.085, right=0.96, top=0.825, bottom=0.15, hspace=0.41)
    fig.text(
        0.045,
        0.925,
        "E124   /   La baisse de fiabilité et le délai de réaction",
        weight="bold",
        fontsize=17,
        color=navy,
    )
    m = monthly.loc["2024-09":"2025-05"]
    for c, name, color in [
        ("p", "Score brut", gray),
        ("calibre", "Recalibrage sur 126 séances", "#2358a8"),
        ("gain", "Gains observés après coup", green),
    ]:
        a.plot(range(len(m)), m[c], marker="o", ls="--" if c == "p" else "-", lw=2.2, label=name, color=color)
    a.legend(loc="lower left", bbox_to_anchor=(0, 1.005), frameon=False, ncol=3, fontsize=10)
    a.set_xticks(range(len(m)), ["Sept. 24", "Oct.", "Nov.", "Déc.", "Janv. 25", "Févr.", "Mars", "Avril", "Mai"])
    a.set_xlim(-0.35, 8.35)
    a.set_ylim(0, 0.70)
    a.yaxis.set_major_formatter(PercentFormatter(1, decimals=0))
    d = days[days.date.between("2024-09-01", "2025-05-31")]
    b.set_title(
        "Retard du taux de gain récent sur les 106 séances précédentes  ·  en points",
        loc="left",
        color=navy,
        weight="bold",
        fontsize=11,
        pad=10,
    )
    b.fill_between(d.date, 0, 1, where=d.alerte, step="post", transform=b.get_xaxis_transform(), color="#fde1d5")
    b.plot(d.date, 100 * d.retard, color=red, lw=1.8)
    for y in (5, 10):
        b.axhline(y, color=gray, ls="--", lw=1)
    b.set_xticks(
        pd.date_range("2024-09-01", "2025-05-01", freq="MS"),
        ["1 sept.", "1 oct.", "1 nov.", "1 déc.", "1 janv.", "1 févr.", "1 mars", "1 avril", "1 mai"],
    )
    b.set_xlim(pd.Timestamp("2024-09-01"), pd.Timestamp("2025-06-01"))
    for ax in (a, b):
        ax.grid(axis="y", color="#dce4ec")
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0, pad=6, labelcolor=gray)
    fig.text(
        0.045,
        0.064,
        "Fond orange   /   Alerte dès 10 points de retard, levée à 5 points ou moins.",
        color=red,
        weight="bold",
    )
    fig.text(
        0.045,
        0.029,
        "Le suivi quotidien utilise les 20 dernières séances dont les résultats ont eu 11 séances pour arriver à échéance.",
        color=gray,
    )
    fig.savefig(DOC / "suivi.png", dpi=140)
    plt.close(fig)


def save(x, name):
    x.to_csv(DOC / f"{name}.csv", index=False, sep=";", decimal=",", float_format="%.10f", encoding="utf-8-sig")


def main():
    hashes = json.loads((PREV / "manifest.json").read_text())
    for path in (SOURCE, GRID):
        assert hashlib.sha256(path.read_bytes()).hexdigest() == hashes[path.as_posix()]
    x = pd.read_parquet(SOURCE)
    x = x[x.B & x.date.le(END)].copy()
    assert x.p.gt(0.5).all() and x.long_auc_available_date.lt(x.date).all()
    grid = pd.read_parquet(GRID, columns=["SPY"]).index
    cal = grid[(grid >= "2021-01-04") & (grid <= END)]
    z, days = replay(x, cal)
    assert days.date.equals(pd.Series(cal[WINDOW + LAG - 1 :]))
    assert days.alerte.notna().all() and z[METHODS].notna().all().all()
    assert (cal.get_indexer(days.date) - cal.get_indexer(days.dernier_signal_admis) == LAG).all()
    t = baskets(z)
    valid = t[t.complet]
    f = z[z.net.notna()].copy()
    print("source, eligible, valides, jours, paniers, complets", len(x), len(z), len(f), len(days), len(t), len(valid))
    save(z[["date", "symbol", "oracle_rank", *METHODS, "delta", "delta_recalcul", "alerte", "gain", "net"]], "signaux")
    save(days, "suivi")
    save(t, "paniers")
    save(summary(f), "fiabilite")
    save(basket_stats(valid), "rendements")
    save(episodes(days, valid), "alertes")
    save(intervals(f, valid, cal[WINDOW + LAG - 1 :]), "intervalles")
    f["mois"] = f.date.dt.strftime("%Y-%m")
    monthly = f.groupby("mois")[[*METHODS, "gain", "net"]].mean()
    monthly["n"] = f.groupby("mois").size()
    monthly["jours_alerte"] = days.groupby(days.date.dt.strftime("%Y-%m")).alerte.sum()
    save(monthly.reset_index(), "mensuel")
    save(
        f.groupby("alerte")
        .agg(
            n=("symbol", "size"),
            dates=("date", "nunique"),
            gain=("gain", "mean"),
            net=("net", "mean"),
            brut=("p", "mean"),
            calibre=("calibre", "mean"),
        )
        .reset_index(),
        "regimes",
    )
    chart(days, monthly)
    files = [
        SOURCE,
        GRID,
        PREV / "manifest.json",
        DOC / "protocole.md",
        *DOC.glob("*.csv"),
        DOC / "suivi.png",
        Path("scripts/research/us_e124_recalibrage.py"),
        Path("tests/test_us_e124_recalibrage.py"),
        Path("scripts/research/us_e119_rapport.py"),
    ]
    (DOC / "manifest.json").write_text(
        json.dumps({f.as_posix(): hashlib.sha256(f.read_bytes()).hexdigest() for f in files}, indent=2),
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
