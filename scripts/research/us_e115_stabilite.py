"""E115: explain E114 from frozen historical orders and NAV. No trading or fitting."""

import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research import us_e114_correlation as replay
from scripts.research.us_e113_correlation import sim

DOC = Path("doc/backtesting/us_e115_stabilite_20261231")
ENTRY = ["entry", "symbol"]
DRAWS = 5000
YEARS = range(2021, 2027)
WINDOWS = {"ensemble": list(YEARS), "avant_2026": list(YEARS)[:-1], **{str(y): [y] for y in YEARS}}


def save(frame, name):
    frame.to_csv(DOC / f"{name}.csv", index=False, sep=";", decimal=",", float_format="%.9f", encoding="utf-8-sig")


def load():
    paths = [
        replay.prior.DOC / "decisions.csv",
        replay.DOC / "courbes.csv",
        replay.DOC / "ordres.csv",
        replay.DOC / "bilan.csv",
    ]
    checks = json.loads((replay.DOC / "manifest.json").read_bytes())
    for path in paths:
        assert hashlib.sha256(path.read_bytes()).hexdigest() == checks[path.as_posix()]

    def read(i, dates):
        return pd.read_csv(paths[i], sep=";", decimal=",", parse_dates=dates)

    days = read(0, ["date", "entry"]).set_index("date")
    nav = read(1, ["date"]).set_index("date")
    orders = read(2, ["day", "entry"])
    assert nav.index.is_unique and nav.index.is_monotonic_increasing and nav.gt(0).all().all()
    assert nav.loc["2026-11-02":].diff().fillna(0).eq(0).all().all()
    nav = nav.loc[:"2026-11-02"]
    assert days.index.equals(nav.index[: len(days)]) and days.entry.tolist() == nav.index[1 : len(days) + 1].tolist()
    assert days.factor.eq(np.where(days.delta.le(0), 0.5, 1.0)).all()
    days["etat"] = np.select([days.delta.isna(), days.factor.eq(0.5)], ["absent", "demi"], "normal")
    return days, nav, orders


def bounds(changes):
    n = len(changes)
    starts = np.random.default_rng(115).integers(n, size=(DRAWS, (n + 59) // 60))
    idx = ((starts[:, :, None] + np.arange(60)) % n).reshape(DRAWS, -1)[:, :n]
    delta = changes.to_numpy()[idx].mean(axis=1) * 252
    return dict(
        zip(
            ["bas_corrige", "bas95", "haut95", "haut_corrige"],
            np.quantile(delta, [0.003125, 0.025, 0.975, 0.996875]),
            strict=True,
        )
    )


def stability(nav):
    log = np.log(nav / nav.shift().fillna(sim.CAPITAL))
    rows = []
    mobile = {}
    skip = []
    for base, m in replay.ARMS.items():
        for ref in (base, m + " fixe"):
            diff = log[m] - log[ref]
            spread = nav[m].pct_change(252, fill_method=None) - nav[ref].pct_change(252, fill_method=None)
            mobile[m + " vs " + ref] = spread
            for period, years in WINDOWS.items():
                mask = nav.index.year.isin(years)
                mov = spread[mask].dropna()
                delta = diff[mask]
                gain = np.expm1(log.loc[mask, [m, ref]].sum())
                rows.append(
                    dict(
                        variante=m,
                        temoin=ref,
                        periode=period,
                        performance=gain[m],
                        base=gain[ref],
                        ecart=gain[m] - gain[ref],
                        croissance_log=252 * delta.mean(),
                        n_fenetres=len(mov),
                        part_devant=mov.gt(0).mean(),
                        min_252=mov.min(),
                        max_252=mov.max(),
                        **(bounds(delta) if len(years) > 1 else {}),
                    )
                )
            for year in YEARS:
                mask = log.index.year != year
                skip.append(
                    {"variante": m, "temoin": ref, "annee_retiree": year, "rapport_relatif": np.expm1(diff[mask].sum())}
                )
    save(pd.DataFrame(rows), "stabilite")
    save(pd.DataFrame(mobile).dropna().reset_index(), "fenetres")
    save(pd.DataFrame(skip), "annees_retirees")


def positions(orders, nav, days):
    ids = ["mode", *ENTRY]
    buys = orders.loc[orders.reason.eq("OPEN"), ["mode", "day", "symbol", "qty", "price"]].rename(
        columns={"day": "entry"}
    )
    buys["montant"] = buys.qty * buys.price
    closed = orders.loc[orders.pnl.notna(), ids + ["day", "pnl", "reason"]]
    result = buys.merge(closed, on=ids, how="outer", validate="1:1")
    assert result.notna().all().all() and (result.day >= result.entry).all()
    np.testing.assert_allclose(
        result.groupby("mode").pnl.sum().reindex(nav.columns), nav.iloc[-1] - sim.CAPITAL, atol=0.0001, rtol=0
    )
    result = result.merge(days[["entry", "etat", "factor"]], on="entry", how="left", validate="m:1")
    assert result.factor.notna().all() and result.montant.gt(0).all()
    result["net"] = result.pnl / result.montant
    return result


def compare(trades, base, arm, days):
    def group(name):
        return trades.loc[trades["mode"].eq(name)].set_index(ENTRY)[["pnl", "net", "montant"]]

    a = group(base).join(group(arm).add_suffix("_var"), how="outer").reset_index()
    a = a.merge(days[["entry", "etat", "factor"]], on="entry", how="left", validate="m:1")
    a["base"] = base
    a["variante"] = arm
    a["ecart"] = a.pnl_var.fillna(0) - a.pnl.fillna(0)
    a["direct"] = (a.factor - 1) * a.pnl.fillna(0)
    a["reste"] = a.ecart - a.direct
    if base in ("E33", "E74-B5"):
        other = "E33" if base == "E74-B5" else "E74-B5"
        a["groupe"] = np.where(pd.MultiIndex.from_frame(a[ENTRY]).isin(group(other).index), "communes", "distinctes")
    else:
        a["groupe"] = "autres"
    return a


def analyze_trades(all_pairs):
    rows = []
    risk = []
    for (m, base), arm in all_pairs.groupby(["variante", "base"]):
        for period, years in WINDOWS.items():
            subset = arm[arm.entry.dt.year.isin(years)]
            for state in ("normal", "demi", "absent", "tous"):
                g = subset if state == "tous" else subset[subset.etat.eq(state)]
                for group in ["ensemble", "communes", "distinctes"] if base in ("E33", "E74-B5") else ["ensemble"]:
                    f = g if group == "ensemble" else g[g.groupe.eq(group) & g.pnl.notna()]
                    original = f.dropna(subset="pnl")
                    if original.empty:
                        continue
                    rows.append(
                        {
                            "variante": m,
                            "base": base,
                            "periode": period,
                            "etat": state,
                            "groupe": group,
                            "achats": len(original),
                            "taux_gain": original.net.gt(0).mean(),
                            "moyenne": original.net.mean(),
                            "par_dollar": original.pnl.sum() / original.montant.sum(),
                            "pnl": original.pnl.sum(),
                            "pnl_var": f.pnl_var.sum(),
                            "ecart": f.ecart.sum(),
                            "direct": f.direct.sum(),
                            "reste": f.reste.sum(),
                            "pertes_evitees": f.direct.clip(lower=0).sum(),
                            "profits_reduits": -f.direct.clip(upper=0).sum(),
                        }
                    )
            by_symbol = subset.groupby("symbol").direct.sum()
            risk.append(
                {
                    "variante": m,
                    "periode": period,
                    "direct": by_symbol.sum(),
                    "sans_meilleur": by_symbol.sum() - by_symbol.max(),
                    "sans_cinq_meilleurs": by_symbol.sum() - by_symbol.nlargest(5).sum(),
                    "sans_cinq_pires": by_symbol.sum() - by_symbol.nsmallest(5).sum(),
                    "meilleur": by_symbol.idxmax(),
                    "pire": by_symbol.idxmin(),
                }
            )
    save(pd.DataFrame(rows), "attribution")
    save(pd.DataFrame(risk), "concentration")
    save(all_pairs, "positions")


def membership(pairs, days):
    """Post-hoc check: identify actual entry names outside the signal universe."""
    slates = pd.read_parquet(sim.OUT / "slates.parquet", columns=["date", "symbol", "signal"])
    top = slates[slates.signal.eq("base")].merge(days[["entry"]], left_on="date", right_index=True, validate="m:1")
    assert not top.duplicated(ENTRY).any()
    x = pairs.loc[pairs.pnl.notna()].copy()
    x["top_b29"] = pd.MultiIndex.from_frame(x[ENTRY]).isin(pd.MultiIndex.from_frame(top[ENTRY]))
    assert x.loc[x.base.eq("E33"), "top_b29"].all()
    x = x[x.base.isin(["E33", "E74-B5"])].copy()
    x["meme_seance"] = x.groupby("entry").base.transform("nunique").eq(2)
    save(x[["base", *ENTRY, "etat", "groupe", "top_b29", "meme_seance", "montant", "pnl", "direct"]], "perimetre")
    for file, cols in [
        ("top10", ["base", "etat", "top_b29"]),
        ("memes_seances", ["base", "etat", "meme_seance", "groupe"]),
    ]:
        rows = []
        for period, years in WINDOWS.items():
            subset = x[x.entry.dt.year.isin(years)]
            by = subset.groupby(cols).agg(
                achats=("symbol", "size"), profit=("pnl", "sum"), montant=("montant", "sum"), effet=("direct", "sum")
            )
            rows.append(by.assign(periode=period, par_dollar=by.profit / by.montant).reset_index())
        save(pd.concat(rows), file)


def circular(contrib, cut):
    """One independent whole-sequence rotation per year, on available days only."""
    row = np.arange(len(cut))
    idx = (row[None, :] - row[:, None]) % len(cut)
    return -0.5 * (cut[idx] @ contrib)


def placebo(days, nav, pairs):
    results = []
    for m, arm in pairs.groupby("variante"):
        base = arm.base.iloc[0]
        cash = arm.groupby("entry").pnl.sum().reindex(days.entry, fill_value=0)
        contribution = cash / nav[base].shift().reindex(days.entry)
        rng = np.random.default_rng(115)
        draws = {}
        actual = {}
        for y in YEARS:
            part = days[(days.entry.dt.year == y) & days.delta.notna()]
            x = contribution.loc[part.entry].to_numpy()
            cuts = part.factor.eq(0.5).to_numpy(float)
            sim_all = circular(x, cuts)
            draws[y] = sim_all[rng.integers(len(cuts), size=DRAWS)]
            actual[y] = sim_all[0]
        for period, years in WINDOWS.items():
            observed = sum(actual[y] for y in years)
            simulated = sum(draws[y] for y in years)
            results.append(
                {
                    "variante": m,
                    "periode": period,
                    "observe": observed,
                    "mediane": np.median(simulated),
                    "part_aussi_bonne": (simulated >= observed - 1e-12).mean(),
                    "bas": np.quantile(simulated, 0.025),
                    "haut": np.quantile(simulated, 0.975),
                }
            )
    save(pd.DataFrame(results), "decalages")


def same_names(ret, idx, cols, valid):
    """Apply the same current basket to all past 60-day windows through current close."""
    if len(cols) < 2:
        return np.nan
    prices = pd.DataFrame(ret[idx - 83 : idx + 1, cols])
    series = []
    upper = np.triu_indices(len(cols), 1)
    for j in range(25):
        if not valid[j]:
            series.append(np.nan)
            continue
        r = prices.iloc[j : j + 60].corr(min_periods=45).to_numpy()[upper]
        if not np.isfinite(r).any():
            return np.nan
        series.append(np.nanmean(r))
    return np.nanmean(series[-5:]) - np.nanmean(series[:20])


def composition(days):
    p = sim.b.Prices({s: pd.read_parquet(sim.OUT / f"{s}.parquet") for s in ("open", "low", "close")})
    signals = sim.get_slates(p)
    full = replay.prior.decisions(p, signals)
    assert days.factor.equals(full.factor)
    ret = (1 + p.ret) * p.split - 1
    ret[np.abs(ret) >= 0.8] = np.nan
    a = days.copy()
    valid = a.rho.notna().to_numpy()
    a["fixe"] = np.nan
    for i, d in enumerate(a.index):
        if pd.isna(a.delta.iloc[i]):
            continue
        cols = [p.cols[r.symbol] for r in signals[d]["base"]]
        a.loc[d, "fixe"] = same_names(ret, p.dates.get_loc(d), cols, valid[i - 24 : i + 1])
    a["residu"] = full.delta - a.fixe
    a["accord"] = (a.fixe.gt(0) == a.delta.gt(0)).astype(float).where(a.fixe.notna())
    valid = a.delta.notna()
    adjacent = valid & valid.shift(fill_value=False)
    a["bascule"] = a.factor.ne(a.factor.shift()).astype(float).where(adjacent)
    rows = []
    for period, years in WINDOWS.items():
        g = a[a.index.year.isin(years)]
        sub = g.dropna(subset="fixe")
        rows.append(
            {
                "periode": period,
                "seances": len(g),
                "mesures": g.delta.count(),
                "reductions": g.factor.eq(0.5).sum(),
                "changements": g.bascule.sum(),
                "paires": g.bascule.count(),
                "comparables": len(sub),
                "accord": sub.accord.mean(),
                "amplitude_fixe": sub.fixe.abs().median(),
                "amplitude_residu": sub.residu.abs().median(),
                "residu_dominant": sub.residu.abs().gt(sub.fixe.abs()).mean(),
            }
        )
    save(a.reset_index(), "signal")
    save(pd.DataFrame(rows), "composition")


def main():
    days, nav, orders = load()
    stability(nav)
    trades = positions(orders, nav, days)
    pairs = pd.concat([compare(trades, b, m, days) for b, m in replay.ARMS.items()], ignore_index=True)
    analyze_trades(pairs)
    membership(pairs, days)
    placebo(days, nav, pairs)
    composition(days)


if __name__ == "__main__":
    main()
