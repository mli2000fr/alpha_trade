"""E125. Same-day matched comparisons of the LONG eligibility filter."""

import hashlib
import json
import os
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import linear_sum_assignment
from scipy.spatial.distance import cdist

from backtesting.winner_pilot_data import Prices
from scripts.research.us_e119_rapport import blocks
from scripts.research.us_e123_probabilites import DOC as PREV
from scripts.research.us_e123_probabilites import END, OUT, SOURCE, VINTAGES, sim
from scripts.research.us_e124_recalibrage import DOC as BASE
from scripts.research.us_e124_recalibrage import update_alert

DOC = Path("doc/backtesting/us_e125_selection_20261231")
OBS = SOURCE / "observations.parquet"
FILES = {c: sim.OUT / f"{c}.parquet" for c in ("open", "low", "close")}
AXES = ["oracle_rank", "momentum", "vol"]
H = [1, 3, 5, 11]


def save(frame, name):
    frame.to_csv(DOC / f"{name}.csv", index=False, sep=";", decimal=",", float_format="%.10f", encoding="utf-8-sig")


def marks(x, p):
    """Stop-aware marks by observed horizon. Later gaps never invalidate an earlier mark."""
    i = p.dates.get_indexer(x.date)
    col = x.symbol.map(p.cols).to_numpy()
    assert (i >= 0).all() and (i + 11 < len(p.dates)).all() and pd.notna(col).all()
    entry = p.open[i + 1, col]
    valid = np.isfinite(entry) & (entry > 0)
    live = np.ones(len(i), bool)
    fac = np.ones(len(i))
    stop = entry * 0.95
    out = {}
    price = entry.copy()
    for j in range(1, 12):
        if j > 1:
            fac *= p.split[i + j, col]
        op = p.open[i + j, col] * fac
        if j <= 10:
            lo, cl = [v[i + j, col] * fac for v in (p.low, p.close)]
            valid &= ~live | (np.isfinite(op + lo + cl) & (lo > 0) & (lo <= op) & (lo <= cl))
            hit = lo <= stop
            price = np.where(live, np.where(hit, np.minimum(stop, op), cl), price)
            live &= ~hit
        else:
            valid &= ~live | (np.isfinite(op) & (op > 0))
            price = np.where(live, op, price)
        if j in H:
            with np.errstate(divide="ignore", invalid="ignore"):
                out[j] = np.where(valid, price * (1 - 0.0008) / (entry * (1 + 0.0008)) - 1, np.nan)
    return out


def characteristics(x, p):
    i = p.dates.get_indexer(x.date)
    col = x.symbol.map(p.cols).to_numpy()
    assert (i >= 20).all() and pd.notna(col).all()
    rows = i[:, None] + np.arange(-19, 1)
    ret = (p.ret[rows, col[:, None]] + 1) * p.split[rows, col[:, None]] - 1
    ret[~np.isfinite(ret) | (ret <= -1)] = np.nan
    x = x.assign(momentum=np.prod(ret + 1, axis=1) - 1, vol=ret.std(axis=1, ddof=1))
    covered = x.long_probability.notna() & x[AXES].notna().all(axis=1)
    ranks = x[covered].groupby("date")[AXES].rank(pct=True)
    return x.join(ranks.add_prefix("q_"))


def match(v, mask):
    """Maximise cardinality, then minimise total distance within the caliper."""
    a, b = np.flatnonzero(mask), np.flatnonzero(~mask)
    dist = cdist(v[a], v[b])
    good = cdist(v[a], v[b], "chebyshev") <= 0.2 + 1e-12
    i, j = linear_sum_assignment(np.where(good, dist, len(a) + 1.0))
    keep = good[i, j]
    return a[i[keep]], b[j[keep]]


def pair_ids(x, strict=False):
    selected = x.q_vol.notna()
    if strict:
        selected &= x.long_auc.ge(0.5)
    z = x[selected].sort_values(["date", "symbol"])
    pairs = []
    for _date, f in z.groupby("date"):
        v = f[["q_" + c for c in AXES]].to_numpy()
        left, right = match(v, f.B.to_numpy())
        pairs.extend(zip(f.index[left], f.index[right], strict=True))
    ids = np.asarray(pairs, dtype=int).reshape(-1, 2)
    assert len(np.unique(ids)) == ids.size
    return ids


def outcome(net):
    return np.where(np.isnan(net), np.nan, net > 0).astype(float)


def paired(x, ids):
    a, b = [x.loc[index].reset_index(drop=True) for index in ids.T]
    assert a.date.equals(b.date) and a.B.all() and not b.B.any()
    z = pd.DataFrame({"date": a.date, "retenu": a.symbol, "rejete": b.symbol})
    for key in AXES + ["q_" + c for c in AXES]:
        z[key + "_a"] = a[key]
        z[key + "_b"] = b[key]
    for h in H:
        key = f"r{h}"
        ok = a[key].notna() & b[key].notna()
        for side, group in [("a", a), ("b", b)]:
            z[key + side] = group[key].where(ok)
            z[f"g{h}" + side] = outcome(z[key + side])
    return z


def aggregate(x):
    return x.groupby("date").agg(n=("net", "count"), g=("gain", "mean"), r=("net", "mean"))


def groups(x, cal, p):
    daily = pd.DataFrame(index=cal)
    scored = x.long_probability.notna()
    ok = x.long_auc.ge(0.5)
    assert ((ok & x.long_probability.gt(0.5)) == x.B).all()
    groups = {
        "oracle": x,
        "score": x[scored],
        "sans_score": x[~scored],
        "long": x[x.B],
        "rejet": x[scored & ~x.B],
        "seuil": x[scored & ok & ~x.B],
        "auc_seule": x[~ok & x.long_probability.gt(0.5)],
        "deux": x[~ok & x.long_probability.le(0.5)],
    }
    universe = pd.concat([pd.read_parquet(OUT / f"univers_{y}.parquet", columns=["date", "net"]) for y in VINTAGES])
    groups["univers"] = universe
    spy = pd.DataFrame({"date": cal, "symbol": "SPY"})
    spy["net"] = marks(spy, p)[11]
    groups["spy"] = spy
    for name, f in groups.items():
        daily = daily.join(aggregate(f.assign(gain=outcome(f.net))).add_prefix(name + "_"))
    return daily


def monitor(agg, h, absolute=False):
    """A cohort from date t becomes visible at the close of t+h."""
    a = agg[f"g{h}a"]
    diff = a if absolute else a - agg[f"g{h}b"]
    by = diff.groupby(level=0).agg(["sum", "count"])
    return by


def alerts(pairs, cal, h, absolute=False):
    z = monitor(pairs, h, absolute).reindex(cal, fill_value=0).shift(h)
    recent = z.rolling(20).sum()
    prior = z.shift(20).rolling(106).sum()
    short = recent["sum"] / recent["count"]
    long = prior["sum"] / prior["count"]
    state = None
    status = []
    for now, before, n, m in zip(short, long, recent["count"], prior["count"], strict=True):
        if np.isfinite(now + before):
            state = update_alert(state, now, before, n, m)
        status.append(state)
    return pd.DataFrame(
        {"recent": short, "avant": long, "n20": recent["count"], "n106": prior["count"], "alerte": status}, index=cal
    )


def previous(name):
    return pd.read_csv(BASE / f"{name}.csv", sep=";", decimal=",", parse_dates=["date"]).set_index("date")


def comparison(pairs, cal, daily):
    base = previous("suivi")
    raw = previous("paniers")
    index = base.index
    assert cal[cal >= index[0]].equals(index)
    d = pd.DataFrame(index=index)
    for h in H:
        d = d.join(alerts(pairs, cal, h).add_prefix(f"J{h}_"))
    d = d.join(alerts(pairs, cal, 3, True).add_prefix("absolu_"))
    d["E124_alerte"] = base.alerte
    d["panier"] = raw.net_p.where(raw.complet)
    d["long"] = daily.long_r
    d["relatif"] = daily.r11a - daily.r11b
    d["gain_relatif"] = daily.g11a - daily.g11b
    events, stats = [], []
    diffs = {}
    for key in ["J1", "J3", "J5", "J11", "absolu", "E124"]:
        v = d[key + "_alerte"]
        assert v.notna().all()
        v = v.astype(bool)
        effect = d.panier * np.where(v, -0.5, 0.0)
        diffs["demi_" + key] = effect
        for period, g in [("total", d), *((str(y), f) for y, f in d.groupby(d.index.year))]:
            active = v.loc[g.index]
            f = g[active]
            stats.append(
                {
                    "test": key,
                    "periode": period,
                    "jours": len(f),
                    "paniers": f.panier.count(),
                    "brut": g.panier.mean(),
                    "alerte": f.panier.mean(),
                    "normal": g[~active].panier.mean(),
                    "demi": (g.panier + effect.loc[g.index]).mean(),
                    "effet": effect.loc[g.index].mean(),
                    "ecart_paires_alerte": f.relatif.mean(),
                    "ecart_paires_normal": g[~active].relatif.mean(),
                    "gain_relatif_alerte": f.gain_relatif.mean(),
                    "gain_relatif_normal": g[~active].gain_relatif.mean(),
                }
            )
        for _, f in d[v].groupby(v.ne(v.shift()).cumsum()[v]):
            j = d.index.get_loc(f.index[-1]) + 1
            events.append(
                {
                    "test": key,
                    "debut": f.index[0],
                    "retour": d.index[j] if j < len(d) else pd.NaT,
                    "jours": len(f),
                    "paniers": f.panier.count(),
                    "net": f.panier.mean(),
                    "relatif": f.relatif.mean(),
                }
            )
    return d, pd.DataFrame(events), pd.DataFrame(stats), diffs


def analysis():
    for source, files in [
        (PREV, [OBS, FILES["close"], *[OUT / f"univers_{y}.parquet" for y in VINTAGES]]),
        (BASE, [BASE / "paniers.csv", BASE / "suivi.csv"]),
    ]:
        manifest = json.loads((source / "manifest.json").read_text())
        for file in files:
            assert hashlib.sha256(file.read_bytes()).hexdigest() == manifest[file.as_posix()]
    p = Prices({k: pd.read_parquet(f) for k, f in FILES.items()})
    x = pd.read_parquet(OBS, filters=[("date", "<=", END)]).reset_index(drop=True)
    cal = p.dates[(p.dates >= x.date.min()) & (p.dates <= END)]
    assert pd.DatetimeIndex(sorted(x.date.unique())).equals(cal)
    assert not x.duplicated(["date", "symbol"]).any()
    assert (
        x.loc[x.long_probability.notna(), "long_auc_available_date"].lt(x.loc[x.long_probability.notna(), "date"]).all()
    )
    x = characteristics(x, p)
    ids = {name: pair_ids(x, strict) for name, strict in [("principal", False), ("auc", True)]}
    calc = marks(x, p)
    for h in H:
        x[f"r{h}"] = calc[h] if h != 11 else x.net
    gap = (x.net - calc[11]).abs()
    print("audit", x.net.count(), gap.count(), gap.gt(1e-6).sum(), gap.max(), flush=True)
    print("pairs", len(ids["principal"]), len(ids["auc"]), flush=True)
    daily = groups(x, cal, p)
    pairs = paired(x, ids["principal"]).set_index("date")
    strict = paired(x, ids["auc"]).set_index("date")
    for frame, prefix in [(pairs, ""), (strict, "auc_")]:
        stats = frame.groupby(level=0)[[f"{k}{h}{s}" for h in H for s in ("a", "b") for k in ("r", "g")]].mean()
        counts = frame.groupby(level=0)[[f"r{h}a" for h in H]].count().rename(columns={f"r{h}a": f"n{h}" for h in H})
        daily = daily.join(stats.join(counts).add_prefix(prefix))
    d, e, s, diffs = comparison(pairs, cal, daily)
    return x, daily, pairs, strict, d, e, s, diffs, gap


def paired_ci(series, cal):
    f = pd.DataFrame(series).reindex(cal)
    w = blocks(len(cal), seed=125).astype(float)
    arr = f.to_numpy()
    den = w @ np.isfinite(arr).astype(float)
    boot = (w @ np.nan_to_num(arr)) / np.where(den > 0, den, np.nan)
    results = []
    for k in f.columns:
        if k.endswith("_actif"):
            key = k.removesuffix("_actif")
            diff = boot[:, f.columns.get_loc(k)] - boot[:, f.columns.get_loc(key + "_normal")]
            value = f[k].mean() - f[key + "_normal"].mean()
        elif k.endswith("_normal"):
            continue
        else:
            key = k
            diff = boot[:, f.columns.get_loc(k)]
            value = f[k].mean()
        lo, hi = np.nanquantile(diff, [0.025, 0.975])
        results.append({"test": key, "ecart": value, "bas": lo, "haut": hi, "tirages": np.isfinite(diff).sum()})
    return pd.DataFrame(results)


def periods(daily):
    yield "total", daily
    for freq in ["Y", "Q", "M"]:
        for name, f in daily.groupby(daily.index.to_period(freq)):
            yield str(name), f


def summaries(daily):
    raw, context, paths = [], [], []
    for name, f in periods(daily):
        for group in ["long", "rejet", "seuil", "auc_seule", "deux", "sans_score"]:
            g = f.dropna(subset=["long_r", "rejet_r", group + "_r"])
            raw.append(
                {
                    "periode": name,
                    "groupe": group,
                    "dates": len(g),
                    "n": g[group + "_n"].sum(),
                    "net": g[group + "_r"].mean(),
                    "gain": g[group + "_g"].mean(),
                }
            )
        cols = [k + "_" + m for k in ["spy", "univers", "oracle", "score", "long", "rejet"] for m in ["r", "g"]]
        cols += ["r11a", "r11b", "g11a", "g11b"]
        common = f[cols].dropna()
        context.append({"periode": name, "dates": len(common), **common.mean()})
        for pref in ["", "auc_"]:
            for h in H:
                c = [pref + f"{k}{h}{a}" for k in ("r", "g") for a in ("a", "b")]
                g = f.dropna(subset=c)
                a, b, u, v = g[c].mean()
                paths.append(
                    {
                        "periode": name,
                        "test": pref or "principal",
                        "h": h,
                        "dates": len(g),
                        "n": g[pref + f"n{h}"].sum(),
                        "net_a": a,
                        "net_b": b,
                        "net_diff": a - b,
                        "gain_a": u,
                        "gain_b": v,
                        "gain_diff": u - v,
                    }
                )
    for name, rows in [("groupes", raw), ("contexte", context), ("trajectoires", paths)]:
        save(pd.DataFrame(rows), name)


def balance(x, pairs, strict):
    rows = []
    for name, f in [("principal", pairs), ("auc", strict)]:
        for key in AXES + ["q_" + k for k in AXES]:
            a, b = f[key + "_a"], f[key + "_b"]
            mask = x.q_vol.notna()
            if name == "auc":
                mask &= x.long_auc.ge(0.5)
            rows.append(
                {
                    "test": name,
                    "axe": key,
                    "avant_a": x.loc[mask & x.B, key].mean(),
                    "avant_b": x.loc[mask & ~x.B, key].mean(),
                    "apres_a": a.mean(),
                    "apres_b": b.mean(),
                    "moy_abs": (a - b).abs().mean(),
                    "max_abs": (a - b).abs().max(),
                }
            )
    save(pd.DataFrame(rows), "equilibre")


def audit(x, daily, pairs, prices):
    # Sensitivity only. Preserve the same qualification and matching as the main study.
    rows = []
    for year in VINTAGES:
        u = pd.read_parquet(OUT / f"univers_{year}.parquet", columns=["date", "symbol", "net"])
        u["matrice"] = marks(u, prices)[11]
        rows.append(u)
    universe = pd.concat(rows, ignore_index=True)
    broad = x[["date", "symbol", "net", "B"]].copy()
    broad["matrice"] = marks(broad, prices)[11]
    audit_rows = []
    for pop, f in [("univers", universe), ("oracle", broad)]:
        f["ecart"] = (f.net - f.matrice).abs()
        assert f.ecart.count() == f.net.count()
        audit_rows.append(f.loc[f.ecart.gt(1e-6), ["date", "symbol", "net", "matrice", "ecart"]].assign(population=pop))
        f["matrice"] = f.matrice.where(f.net.notna())
    save(pd.concat(audit_rows, ignore_index=True), "divergences")
    y = pairs.reset_index()
    for symbol in ["retenu", "rejete"]:
        y = y.merge(
            broad[["date", "symbol", "matrice"]].rename(columns={"symbol": symbol, "matrice": symbol + "_m"}),
            on=["date", symbol],
            how="left",
            validate="1:1",
        )
    valid = y.r11a.notna()
    y["diff"] = (y.retenu_m - y.rejete_m).where(valid)
    y["gain"] = ((y.retenu_m > 0).astype(float) - (y.rejete_m > 0).astype(float)).where(valid)
    new = daily[["univers_r", "oracle_r", "long_r", "r11a", "r11b", "g11a", "g11b"]].copy()
    new["ecart"] = new.r11a - new.r11b
    new["ecart_gain"] = new.g11a - new.g11b
    new["ecart_m"] = y.groupby("date")["diff"].mean()
    new["ecart_gain_m"] = y.groupby("date").gain.mean()
    for name, f in [("univers", universe), ("oracle", broad), ("long", broad[broad.B])]:
        new[name + "_m"] = f.groupby("date").matrice.mean()
    save(pd.DataFrame([{"periode": period, **g.mean()} for period, g in periods(new)]), "sensibilite")
    assert new.ecart.notna().equals(new.ecart_m.notna())


def chart(daily, d):
    os.environ.setdefault("MPLCONFIGDIR", str((sim.OUT / "mpl").resolve()))
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.ticker import PercentFormatter

    navy, gray, green, rust = "#162f47", "#51677c", "#007568", "#b04921"
    fig, (a, b) = plt.subplots(1, 2, figsize=(12, 5.25), gridspec_kw={"width_ratios": [1.45, 1]})
    fig.subplots_adjust(left=0.07, right=0.97, top=0.712, bottom=0.228, wspace=0.43)
    fig.text(
        0.037,
        0.886,
        "E125   /   En février 2025, les deux groupes chutent ensemble",
        color=navy,
        weight="bold",
        fontsize=17,
    )
    m = daily.loc["2024-09":"2025-05", ["g11a", "g11b"]].dropna()
    monthly = m.groupby(m.index.to_period("M")).mean()
    a.set_title("Part des signaux gagnants dans les paires", color=navy, weight="bold", loc="left", pad=38, fontsize=12)
    a.plot(range(9), monthly.g11b, ls="--", marker="s", lw=2.2, color=rust, label="Rejetés comparables")
    a.plot(range(9), monthly.g11a, marker="o", lw=2.2, color=green, label="Retenus")
    a.legend(frameon=False, ncol=2, loc="lower left", bbox_to_anchor=(0, 1.005), borderaxespad=0)
    a.set_xticks(range(9), ["Sept. 24", "Oct.", "Nov.", "Déc.", "Janv. 25", "Févr.", "Mars", "Avril", "Mai"])
    a.set_ylim(0, 0.62)
    a.yaxis.set_major_formatter(PercentFormatter(1, decimals=0))
    a.grid(axis="y", color="#dce4ec")
    a.set_axisbelow(True)
    a.text(5, 0.048, "≈ 13 %", ha="center", color=navy, weight="bold")
    b.set_title("Rendement net en février 2025", color=navy, weight="bold", loc="left", pad=38, fontsize=12)
    b.text(0, 1.063, "Même stop et mêmes frais pour chaque groupe", transform=b.transAxes, color=gray, fontsize=10)
    r = daily.loc["2025-02", ["spy_r", "univers_r", "oracle_r", "r11b", "r11a"]].dropna().mean()
    b.barh(range(5), r, color=[gray, gray, gray, rust, green], height=0.58)
    b.set_yticks(range(5), ["SPY", "Univers élargi", "Liste Oracle", "Rejetés appariés", "Retenus appariés"])
    b.set_xticks([])
    b.invert_yaxis()
    b.set_xlim(-0.038, 0)
    for i, v in enumerate(r):
        b.text(
            -0.001,
            i,
            f"{v * 100:.2f} %".replace(".", ",").replace("-", "−"),
            ha="right",
            va="center",
            color="white",
            weight="bold",
        )
    for ax in (a, b):
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0, pad=6, labelcolor=gray, labelsize=9)
    fig.text(
        0.038,
        0.098,
        "Les paires rapprochent les titres du même jour selon leur rang Oracle, leur rendement et leur volatilité sur 20 séances.",
        color=navy,
        fontsize=10,
    )
    fig.text(
        0.038,
        0.048,
        "Mois du signal   •   Chaque date a le même poids   •   Entrée le lendemain, sortie au plus tard à l’ouverture J+11",
        color=gray,
        fontsize=10,
    )
    fig.savefig(DOC / "comparaison.png", dpi=140)
    plt.close(fig)


def weights_check(daily):
    """Post-hoc sensitivity to weighting by the number of observable pairs."""
    rows = []
    for period, group in periods(daily):
        x = group[group.n11.gt(0)]
        if x.empty:
            continue
        row = {"periode": period, "dates": len(x), "paires": x.n11.sum()}
        for key in ["r11a", "r11b", "g11a", "g11b"]:
            row[key] = x[key].mean()
            row[key + "_pondere"] = np.average(x[key], weights=x.n11)
        rows.append(row)
    w = blocks(len(daily), seed=125).astype(float)
    n = daily.n11.fillna(0).to_numpy()
    den = w @ n
    for m in ["r11", "g11"]:
        delta = (daily[m + "a"] - daily[m + "b"]).fillna(0).to_numpy()
        lo, hi = np.quantile((w @ (n * delta)) / den, [0.025, 0.975])
        rows[0][m + "_bas"] = lo
        rows[0][m + "_haut"] = hi
    return pd.DataFrame(rows)


def main():
    x, daily, pairs, strict, d, e, s, diffs, gap = analysis()
    balance(x, pairs, strict)
    summaries(daily)
    save(weights_check(daily), "ponderation")
    save(daily.reset_index(), "quotidien")
    save(pairs.reset_index(), "paires")
    save(strict.reset_index(), "paires_auc")
    save(d.reset_index(), "suivi")
    save(e, "episodes")
    save(s, "alertes")
    audit(x, daily, pairs, Prices({k: pd.read_parquet(f) for k, f in FILES.items()}))
    spread = {m + "_brut": daily["long_" + m] - daily["rejet_" + m] for m in ("r", "g")}
    for pref in ["", "auc_"]:
        for h in H:
            for m in ("r", "g"):
                k = pref + f"{m}{h}"
                spread[k] = daily[k + "a"] - daily[k + "b"]
    active = d.J3_alerte.astype(bool)
    for name in ["relatif", "gain_relatif", "panier"]:
        diffs[name + "_actif"] = d[name].where(active)
        diffs[name + "_normal"] = d[name].where(~active)
    save(pd.concat([paired_ci(spread, daily.index), paired_ci(diffs, d.index)]), "intervalles")
    chart(daily, d)
    files = [
        OBS,
        *FILES.values(),
        sim.b.SPLITS,
        PREV / "manifest.json",
        BASE / "manifest.json",
        BASE / "paniers.csv",
        BASE / "suivi.csv",
        *[OUT / f"univers_{y}.parquet" for y in VINTAGES],
        *DOC.glob("*.csv"),
        DOC / "protocole.md",
        DOC / "comparaison.png",
        Path("scripts/research/us_e125_selection.py"),
        Path("tests/test_us_e125_selection.py"),
        Path("backtesting/winner_pilot_data.py"),
        Path("scripts/research/us_e119_rapport.py"),
        Path("scripts/research/us_e124_recalibrage.py"),
    ]
    (DOC / "manifest.json").write_text(
        json.dumps({f.as_posix(): hashlib.sha256(f.read_bytes()).hexdigest() for f in files}, indent=2),
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
