"""E111-A. Point-in-time diagnostic only. Reads the frozen virtual-30 backtest."""

import hashlib
import json
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd

from scripts.research.us_virtual30_train import OUT

DOC = Path("doc/backtesting/us_e111_fiabilite_20261231")
END = pd.Timestamp("2026-09-30")
KEY = ["date", "symbol"]
MAIN = ["Top10", "Rangs", "B5"]
GROUPS = MAIN + ["11_20", "Ajouts_B5", "Retraits_B5", "Ecartes_B5"]
WINDOWS = (20, 60)


def save(df, name):
    df.to_csv(DOC / f"{name}.csv", sep=";", decimal=",", float_format="%.8f", encoding="utf-8-sig", index=False)


def timing():
    """Exercise the actual production forecasting functions with synthetic constant prices."""
    from backtesting.winner_pilot_book import Book, PilotSettings
    from service.q051_paper import e74, pilot

    dates = pd.bdate_range("2026-01-05", periods=65)
    price = pd.DataFrame(100.0, index=dates[:-1], columns=["A", "B"])
    px = pilot.Prices(dict.fromkeys(("open", "low", "close"), price))
    day, entry = dates[-2].date(), dates[-1].date()
    slate = pd.DataFrame(
        [
            {
                "date": day,
                "symbol": "B",
                "rank": 1,
                "oracle_rank": 1,
                "ev": 0.01,
                "long_probability": 0.6,
                "fold_start": "2026-01-05",
                "long_model_sha256": "test",
            }
        ]
    )
    rows = []
    for age in (8, 9):
        book = Book("pilot", PilotSettings(positions=1), 100000, 0.0008, 0.065)
        tape = {"A": np.array([[100.0, 100.0, 100.0]])}
        book.settle(dates[-age - 2].date(), 20 - age, {"A": 100.0}, tape, 1, [], {"A": 0.2})
        plain = pilot.forecast(book, 20, px, entry, slate, [])
        with (
            patch.object(pilot, "advance", return_value=(book, 20, [], [])),
            patch.object(pilot, "rescore", return_value=slate),
            patch.object(e74.virtual_p2, "predict", return_value={"B": {"score": 0.0}}),
        ):
            advanced = e74.guide(None, None, None, day, entry, slate, None, [], px, None, 20, None)
        book.settle(entry, 21, {"A": 100.0}, tape, 1, [], {})
        rows.append(
            {
                "age": age,
                "libre_demain": "A" not in book.held,
                "prevision_B29": bool(plain["targets"]),
                "prevision_E74": bool(advanced["targets"]),
            }
        )
    return pd.DataFrame(rows)


def panel():
    from scripts.research.us_virtual30_b5 import rank_only

    grid = pd.read_parquet(OUT / "close.parquet", columns=["SPY"]).index
    cal = grid[(grid >= pd.Timestamp("2021-01-04")) & (grid <= END)]
    x = pd.read_parquet(
        OUT / "enhanced.parquet",
        columns=KEY
        + ["long_probability", "long_rank", "long_auc", "long_auc_available_date", "oracle_rank", "net", "available"],
    )
    assert cal.equals(pd.DatetimeIndex(x.date[x.date <= END].drop_duplicates()))
    x = x[x.date.le(END) & x.long_probability.gt(0.5) & x.long_rank.le(20) & x.long_auc.ge(0.5)].copy()
    assert x.long_auc_available_date.lt(x.date).all() and not x.duplicated(KEY).any()
    x["maturity"] = grid[grid.get_indexer(x.date) + 11]
    assert x.available.eq(x.maturity).all() and x.net.dropna().abs().lt(10).all()
    archived = pd.read_parquet(OUT / "slates.parquet", columns=KEY + ["signal"])
    x["Top10"] = x.long_rank.le(10)
    x["11_20"] = ~x.Top10
    for name, group in [
        ("Top10", archived[archived.signal == "base"]),
        ("Rangs", rank_only()),
        ("B5", archived[archived.signal == "B5"]),
    ]:
        keys = pd.MultiIndex.from_frame(group.loc[group.date.le(END), KEY])
        chosen = pd.MultiIndex.from_frame(x[KEY]).isin(keys)
        assert chosen.sum() == len(keys)
        if name == "Top10":
            assert np.array_equal(chosen, x.Top10)
        x[name] = chosen
    assert x.groupby("date")[MAIN].sum().nunique(axis=1).eq(1).all()
    x["Ajouts_B5"] = x.B5 & ~x.Top10
    x["Retraits_B5"] = x.Top10 & ~x.B5
    x["Ecartes_B5"] = ~x.B5
    x["complete"] = x.net.notna().groupby(x.date).transform("all")
    return x, cal


def baskets(x, cal):
    daily = []
    for name in GROUPS:
        f = x[x[name] & x.net.notna()].copy()
        f["win"] = f.net.gt(0).astype(float)
        f["gain"] = f.net.clip(lower=0)
        f["loss"] = (-f.net).clip(lower=0)
        f["maxgain"] = f.groupby("date").gain.transform("max") / f.groupby("date").gain.transform("size")
        g = f.groupby("date")
        a = g[["net", "win", "long_probability", "gain", "loss", "maxgain"]].mean().reindex(cal)
        a["count"] = g.size().reindex(cal, fill_value=0)
        a["group"] = name
        daily.append(a)
    return pd.concat(daily).rename_axis("date").reset_index()


def metrics(d, period):
    a = d.groupby([period, "group"]).agg(
        n=("count", "sum"),
        seances=("net", "count"),
        net=("net", "mean"),
        win=("win", "mean"),
        score=("long_probability", "mean"),
        gain=("gain", "sum"),
        loss=("loss", "sum"),
        best=("maxgain", "sum"),
    )
    a["ecart_score"] = a.score - a.win
    a["ratio"] = (a.gain / a.win) / (a.loss / (1 - a.win))
    a["part_meilleur"] = a.best / a.gain
    return a.drop(columns=["gain", "loss", "best"]).reset_index()


def history(d, w):
    """History for a decision made after close j, latest possible signal j-11."""
    means = d.shift(11).rolling(w, min_periods=w // 2).mean()
    return means


def evaluate(d, w, offset=0):
    past = history(d, w)
    forward = d.rolling(20, min_periods=10).mean().shift(-19)
    grid = d.loc["2024":].index
    grid = grid[offset : len(grid) - 19 : 20]
    old = past.loc[grid]
    new = forward.loc[grid]
    ok = old[MAIN].notna().all(axis=1) & new[MAIN].notna().all(axis=1)
    old, new = old[ok], new[ok]
    result = old.add_prefix("passe_").join(new.add_prefix("futur_"))
    result["fin"] = d.index[d.index.get_indexer(old.index) + 19]
    result["dernier_signal_connu"] = d.index[d.index.get_indexer(old.index) - 11]
    result["leader"] = old[MAIN].idxmax(axis=1)
    result["retenu"] = [new.at[t, k] for t, k in result.leader.items()]
    result["gain"] = result.retenu - new.Top10
    result["alerte"] = old[MAIN].max(axis=1) < 0
    result["futur_negatif"] = new[MAIN].max(axis=1) < 0
    result["avance_B5"] = old.Top10 < old.B5
    result["ecart_B5"] = new.B5 - new.Top10
    result["avance_11_20"] = old["11_20"].gt(old.Top10).where(old["11_20"].notna())
    result["ecart_11_20"] = new["11_20"] - new.Top10
    result["fenetre"] = w
    result["decalage"] = offset
    return result.rename_axis("date").reset_index()


def interval(g):
    a = g.to_numpy()
    idx = np.random.default_rng(111).integers(0, len(a), size=(10000, (len(a) + 2) // 3))
    ix = ((idx[:, :, None] + np.arange(3)) % len(a)).reshape(10000, -1)[:, : len(a)]
    return np.quantile(a[ix].mean(axis=1), [0.025, 0.975])


def summary(q):
    lo, hi = interval(q.gain)
    return {
        "n": len(q),
        "leader": q.retenu.mean(),
        "top": q.futur_Top10.mean(),
        "rangs": q.futur_Rangs.mean(),
        "b5": q.futur_B5.mean(),
        "gain": q.gain.mean(),
        "bas": lo,
        "haut": hi,
        "mieux": int((q.gain > 1e-12).sum()),
        "pire": int((q.gain < -1e-12).sum()),
        "alertes": int(q.alerte.sum()),
        "confirmees": int((q.alerte & q.futur_negatif).sum()),
        "negatives": int(q.futur_negatif.sum()),
        "rendement_alerte": q.loc[q.alerte, "futur_Top10"].mean(),
        "rendement_normal": q.loc[~q.alerte, "futur_Top10"].mean(),
    }


def calculate():
    DOC.mkdir(parents=True, exist_ok=True)
    test = timing()
    save(test, "calendrier")
    x, cal = panel()
    save(x[KEY + ["maturity", "long_rank", "oracle_rank", "long_probability", "net", "complete", *GROUPS]], "candidats")
    daily = baskets(x[x.complete], cal)
    annual = metrics(daily, daily.date.dt.year.rename("annee"))
    save(annual, "annuel")
    save(metrics(daily, daily.date.dt.to_period("Q").rename("trimestre")), "trimestres")
    d = daily.pivot(index="date", columns="group", values="net")
    loose = baskets(x, cal).pivot(index="date", columns="group", values="net")
    rolling = []
    for w in WINDOWS:
        values = {}
        for field in ["net", "win", "long_probability", "gain", "loss", "maxgain"]:
            values[field] = history(daily.pivot(index="date", columns="group", values=field), w)
        values["ratio"] = (values["gain"] / values["win"]) / (values["loss"] / (1 - values["win"]))
        values["concentration"] = values["maxgain"] / values["gain"]
        values["ecart_score"] = values["long_probability"] - values["win"]
        frame = pd.concat([v.add_prefix(k + "_") for k, v in values.items()], axis=1)
        frame["fenetre"] = w
        frame["dernier_signal_connu"] = cal.to_series().shift(11)
        rolling.append(frame.reset_index())
    save(pd.concat(rolling, ignore_index=True), "trajectoires")
    blocks = pd.concat([evaluate(d, w, k) for w in WINDOWS for k in range(20)], ignore_index=True)
    primary = blocks[blocks.decalage.eq(0)]
    save(primary, "periodes")
    tests = pd.DataFrame(
        [dict(fenetre=w, decalage=k, **summary(q)) for (w, k), q in blocks.groupby(["fenetre", "decalage"])]
    )
    save(tests, "sensibilite")
    save(pd.DataFrame([dict(fenetre=w, **summary(evaluate(loose, w))) for w in WINDOWS]), "partiel")
    print(test.to_string(index=False))
    print(len(cal), len(x), x.date.nunique(), x.loc[~x.complete, "date"].nunique(), len(x[x.complete]))
    print(tests[tests.decalage == 0].round(5).to_string(index=False))
    print(tests.groupby("fenetre").gain.agg(["min", "median", "max", lambda a: (a > 0).sum()]))
    print(annual.pivot(index="annee", columns="group", values="net").round(5).to_string())
    return primary, rolling


def graph(primary, rolling):
    import os

    os.environ.setdefault("MPLCONFIGDIR", str((OUT / "mpl").resolve()))
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D

    ink = "#183446"
    green = "#007466"
    red = "#B9402D"
    purple = "#922367"
    light = "#697C8B"
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.spines.left": False,
            "axes.spines.bottom": False,
            "text.color": ink,
            "font.size": 10,
        }
    )
    fig = plt.figure(figsize=(13, 8), dpi=128, facecolor="white")
    fig.text(
        0.028,
        0.949,
        "E111-A    /    CLASSEMENT LONG    •    DIAGNOSTIC HISTORIQUE",
        color=green,
        fontsize=10,
        weight="bold",
    )
    fig.text(0.028, 0.898, "Un classement en tête le reste-t-il ?", fontsize=21, weight="bold")
    fig.text(
        0.028,
        0.855,
        "En 2026, rendement net moyen par signal sur les 20 dernières séances de résultats connus.",
        fontsize=12,
    )
    ax = fig.add_axes([0.075, 0.543, 0.89, 0.241])
    ax.set_axisbelow(True)
    ax.grid(axis="y", color="#dee6e9")
    a = rolling[0].set_index("date").loc["2026":]
    pos = [0.055, 0.248, 0.537]
    for k, color, title, x in zip(
        MAIN,
        [green, light, purple],
        ["Top 10 LONG", "LONG et Oracle sans pente", "E74-B5 avec pente"],
        pos,
        strict=True,
    ):
        ax.plot(
            a.index, 100 * a["net_" + k], color=color, lw=1.6 if k == "Rangs" else 2, ls="--" if k == "Rangs" else "-"
        )
        fig.add_artist(
            Line2D([x, x + 0.027], [0.816, 0.816], color=color, lw=2.6, linestyle="--" if k == "Rangs" else "-")
        )
        fig.text(x + 0.034, 0.809, title, color=color, weight="bold")
    fig.text(0.782, 0.809, "Les trois sous zéro", color=red, weight="bold")
    ax.set_xlim(pd.Timestamp("2026-01-01"), pd.Timestamp("2026-10-01"))
    ax.set_ylim(-4, 7)
    bad = a[["net_" + k for k in MAIN]].max(axis=1).lt(0)
    for i, day in enumerate(a.index):
        if bad.iloc[i]:
            end = a.index[i + 1] if i + 1 < len(a) else day + pd.Timedelta(days=1)
            ax.axvspan(day, end, color="#FCE1DA", lw=0, zorder=-2)
    ax.axhline(0, color="#899AA2", lw=0.9)
    ax.set_yticks(range(-4, 7, 2), [f"{k} %" for k in range(-4, 7, 2)])
    ax.set_xticks(
        pd.date_range("2026-01-01", periods=9, freq="MS") + pd.Timedelta(days=14),
        ["janv.", "févr.", "mars", "avr.", "mai", "juin", "juil.", "août", "sept."],
    )
    ax.tick_params(length=0, pad=6, colors=light)
    fig.text(0.028, 0.452, "Que gagne-t-on face au Top 10 sur les 20 séances suivantes ?", fontsize=15, weight="bold")
    fig.text(
        0.028,
        0.413,
        "Chaque barre représente une période de 20 signaux journaliers. Les points gris indiquent une égalité.",
        fontsize=11,
    )
    for w, left in zip(WINDOWS, [0.075, 0.56], strict=True):
        q = primary[primary.fenetre.eq(w)]
        ax = fig.add_axes([left, 0.135, 0.405, 0.198])
        ax.set_axisbelow(True)
        ax.grid(axis="y", color="#dee6e9")
        values = 100 * q.gain
        ax.set_ylim(-1.7, 1.7)
        ax.set_yticks([-1.5, 0, 1.5], ["−1,5 pt", "0", "+1,5 pt"])
        ax.axhline(0, color="#899AA2", lw=0.9)
        ax.bar(q.date, values, width=20, color=np.where(values > 0, green, red))
        ax.scatter(q.date[values.eq(0)], values[values.eq(0)], color=light, s=13, zorder=4)
        ax.set_xlim(pd.Timestamp("2024-01-01") - pd.Timedelta(days=13), pd.Timestamp("2026-09-30"))
        ax.set_xticks(pd.to_datetime(["2024-06-30", "2025-06-30", "2026-05-01"]), ["2024", "2025", "2026"])
        ax.tick_params(length=0, pad=6, colors=light)
        label = f"{values.mean():+.2f}".replace(".", ",")
        fig.text(left, 0.36, f"Choix sur {w} séances     {label} point en moyenne", weight="bold", fontsize=11)
    fig.text(
        0.028,
        0.058,
        "Les résultats entrent dans le calcul à J+11. Les périodes évaluables varient avec la disponibilité des données.",
        color=light,
    )
    fig.text(
        0.028,
        0.029,
        "Les différences sont exprimées en points de rendement par signal. Elles ne se cumulent pas comme un portefeuille.",
        color=light,
    )
    fig.savefig(DOC / "e111.png")
    plt.close(fig)


def manifest():
    inputs = [OUT / f for f in ("enhanced.parquet", "slates.parquet", "close.parquet", "controle_b5.csv")]
    inputs.extend(
        [
            DOC / "protocole.md",
            Path(__file__).relative_to(Path.cwd()),
            Path("scripts/research/us_virtual30_b5.py"),
            Path("service/q051_paper/pilot.py"),
            Path("service/q051_paper/e74.py"),
            Path("backtesting/winner_pilot_book.py"),
        ]
    )
    files = [*inputs, *sorted(DOC.glob("*.csv")), DOC / "e111.png"]
    sums = {}
    for path in files:
        with path.open("rb") as f:
            sums[path.as_posix()] = hashlib.file_digest(f, "sha256").hexdigest()
    (DOC / "manifest.json").write_text(json.dumps(sums, indent=2), encoding="utf-8")


def common_clock():
    controls = pd.read_csv(OUT / "controle_b5.csv", index_col="date", parse_dates=True)
    daily = controls[["B29", "rangs", "B5_pilote_B29"]].copy()
    daily.columns = MAIN
    annual = daily.groupby(daily.index.year).last()
    save((annual / annual.shift().fillna(5000) - 1).reset_index(), "portefeuilles_J1")
    return daily.iloc[-1]


if __name__ == "__main__":
    periods, signals = calculate()
    print(common_clock())
    graph(periods, signals)
    manifest()
