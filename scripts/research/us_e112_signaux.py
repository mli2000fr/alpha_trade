"""E112. Closing-time diagnostics for tomorrow's Top 10 LONG entries."""

import numpy as np
import pandas as pd

from scripts.research import us_e111_fiabilite as diag
from scripts.research.us_e112_univers import CACHE, DOC, VINTAGES
from scripts.research.us_virtual30_train import OUT

NAMES = {
    "A": "Part de scores LONG > 50 %",
    "B": "Écart entre les deux groupes de dix",
    "C": "Accord des classements",
    "D_sec": "Concentration sectorielle estimée",
    "D_corr": "Corrélation entre titres",
    "E1": "Résultat après 1 séance",
    "E3": "Résultat après 3 séances",
    "E5": "Résultat après 5 séances",
}
HORIZONS = (1, 3, 5)


def save(df, name):
    df.to_csv(DOC / f"{name}.csv", sep=";", decimal=",", encoding="utf-8-sig", index=False, float_format="%.8f")


def scores(cal):
    f = pd.read_parquet(OUT / "enhanced.parquet", columns=["date", "symbol", "oracle_rank", "long_probability"])
    f = f[f.date.isin(cal)].dropna().copy()
    assert f.groupby("date").size().reindex(cal).ge(20).all()
    g = f.groupby("date")
    rank = g.long_probability.rank(ascending=False, method="first")
    gap = gaps(f, rank)
    # Spearman with high Oracle priority (small numeric rank) oriented up.
    left = g.oracle_rank.rank(ascending=False)
    right = g.long_probability.rank()

    def std(r):
        groups = r.groupby(f.date)
        return (r - groups.transform("mean")) / groups.transform("std", ddof=0)

    agree = (std(left) * std(right)).groupby(f.date).mean()
    z = pd.concat([pd.read_parquet(CACHE / f"{year}.parquet") for year in VINTAGES], ignore_index=True)
    by = z.groupby("date").p
    a = by.agg(["size", "mean", "std"]).join(
        by.quantile([0.1, 0.5, 0.9]).unstack().set_axis(["q10", "q50", "q90"], axis=1)
    )
    a["A"] = z.p.gt(0.5).groupby(z.date).mean()
    # Sensitivity: substitute original archived probabilities wherever they exist.
    o = f.merge(z, on=["date", "symbol"], validate="1:1", how="left")
    assert o.p.notna().all()
    change = o.long_probability.gt(0.5).astype(int) - o.p.gt(0.5).astype(int)
    a["A_archive"] = (z.p.gt(0.5).groupby(z.date).sum() + change.groupby(o.date).sum()) / a["size"]
    return a.assign(B=gap, C=agree, oracle_scores=g.size()).loc[cal]


def gaps(f, rank):
    def avg(mask):
        return f.loc[mask].groupby("date").long_probability.mean()

    return avg(rank <= 10) - avg(rank.between(11, 20))


def early(top, cal, p):
    """Mark cohorts on observation dates, never filtering on future label availability."""
    top = top[top.date < cal[-1]]
    idx = p.dates.get_indexer(top.date)
    col = top.symbol.map(p.cols).to_numpy()
    assert (idx >= 0).all() and cal.equals(p.dates[p.dates.get_loc(cal[0]) : p.dates.get_loc(cal[-1]) + 1])
    entry = p.open[idx + 1, col]
    factor = np.ones(len(idx))
    alive = np.ones(len(idx), bool)
    valid = np.isfinite(entry) & (entry > 0)
    price = entry.copy()
    result = pd.DataFrame(index=cal)
    for h in range(1, max(HORIZONS) + 1):
        reached = idx + h <= p.dates.get_loc(cal[-1])
        day = np.minimum(idx + h, p.dates.get_loc(cal[-1]))
        valid &= reached
        if h > 1:
            factor *= p.split[day, col]
        op, lo, cl = [x[day, col] * factor for x in (p.open, p.low, p.close)]
        valid &= ~alive | (np.isfinite(op + lo + cl) & (lo > 0) & (lo <= op) & (lo <= cl))
        hit = lo <= entry * 0.95
        price = np.where(alive, np.where(hit, np.minimum(op, entry * 0.95), cl), price)
        alive &= ~hit
        if h in HORIZONS:
            net = pd.Series(np.where(valid, price * (1 - 0.0008) / (entry * (1 + 0.0008)) - 1, np.nan), index=top.index)
            g = net.groupby(top.date)
            result[f"E{h}"] = g.mean().where(g.count() == g.size()).reindex(cal).shift(h)
    return result


def concentration(top, cal, p):
    etf = pd.read_parquet(CACHE / "etf.parquet")
    closes = etf[etf.is_filled.eq(0)].pivot(index="date", columns="symbol", values="close").reindex(p.dates)
    et = closes.pct_change(fill_method=None)
    used = et.loc[p.dates[p.dates.get_loc(cal[0]) - 59] : cal[-1]]
    assert used.shape[1] == 11 and used.notna().all().all() and not used.abs().ge(0.2).any().any()
    ret = (p.ret + 1) * p.split - 1
    ret[np.abs(ret) >= 0.8] = np.nan
    rows = []
    for d, grp in top.groupby("date"):
        i = p.dates.get_loc(d)
        assert i >= 59
        window = slice(i - 59, i + 1)
        cols = grp.symbol.map(p.cols).to_numpy()
        daily = ret[window][:, cols]
        rho = pd.DataFrame(daily).corr(min_periods=45).to_numpy()[np.triu_indices(len(cols), 1)]
        relative = np.column_stack([daily, et.iloc[window].to_numpy()]) - ret[window, p.cols["SPY"], None]
        match = pd.DataFrame(relative).corr(min_periods=45).to_numpy()[: len(cols), len(cols) :]
        match = np.where(np.isfinite(match), match, -np.inf)
        sectors = match.argmax(axis=1)[match.max(axis=1) >= 0.20]
        u, v = np.triu_indices(len(sectors), 1)
        rows.append(
            {
                "date": d,
                "classified": len(sectors),
                "D_sec": (sectors[u] == sectors[v]).mean() if len(u) else np.nan,
                "D_corr": np.nanmean(rho) if np.isfinite(rho).any() else np.nan,
            }
        )
    return pd.DataFrame(rows).set_index("date").reindex(cal)


def trajectory(s, annual=False):
    if annual:
        return s.groupby(s.index.year).transform(trajectory)
    delta = s.rolling(5, min_periods=3).mean() - s.shift(5).rolling(20, min_periods=12).mean()
    delta.iloc[:24] = np.nan
    return delta


def features():
    from backtesting.winner_pilot_data import Prices

    x, cal = diag.panel()
    p = Prices({s: pd.read_parquet(OUT / f"{s}.parquet") for s in ("open", "low", "close")})
    top = x.loc[x.Top10, ["date", "symbol"]]
    a = scores(cal).join(early(top, cal, p)).join(concentration(top, cal, p))
    a["n"] = top.groupby("date").size()
    a["spy5"] = pd.Series(p.close[:, p.cols["SPY"]], index=p.dates).pct_change(5, fill_method=None).reindex(cal)
    for name in [*NAMES, "A_archive"]:
        a["delta_" + name] = trajectory(a[name], name in ("A", "B", "C", "A_archive"))
        a["flag_" + name] = alert(a["delta_" + name], name)
    # Score the experiment only after building all eight signals.
    a["net"] = x[x.Top10 & x.complete].groupby("date").net.mean()
    a["maturity"] = p.dates[p.dates.get_indexer(cal) + 11]
    a["mature20"] = a.net.shift(11).rolling(20, min_periods=10).mean()
    a["flag_J11"] = alert(a.mature20, "J11")
    return a


def alert(delta, name):
    return (delta.gt(0) if name.startswith("D_") else delta.lt(0)).astype(float).where(delta.notna())


def summary(y, flag):
    row = {}
    for val, prefix in [(1, "alerte"), (0, "autres")]:
        z = y[flag.eq(val)].dropna()
        row["n_" + prefix] = len(z)
        row["net_" + prefix] = z.mean()
        row["perdants_" + prefix] = z.lt(0).mean()
        row["gain_" + prefix] = z[z > 0].mean()
        row["perte_" + prefix] = z[z < 0].mean()
    row["ecart"] = row["net_alerte"] - row["net_autres"]
    return row


def intervals(y, flag):
    n = len(y)
    starts = np.random.default_rng(112).integers(n, size=(5000, (n + 59) // 60))
    idx = ((starts[:, :, None] + np.arange(60)) % n).reshape(len(starts), -1)[:, :n]

    def mean(value):
        s = y.where(flag.eq(value))
        return s.fillna(0).to_numpy()[idx].sum(axis=1) / s.notna().to_numpy()[idx].sum(axis=1)

    diff = mean(1) - mean(0)
    return dict(
        zip(
            ["bas_corrige", "bas95", "haut95", "haut_corrige"],
            np.quantile(diff, [0.003125, 0.025, 0.975, 0.996875]),
            strict=True,
        )
    )


def forecast(a, name):
    f = a[["spy5", "mature20", "flag_" + name, "net", "maturity"]].dropna()
    rows = []
    for year in range(2022, 2027):
        cutoff = pd.Timestamp(year, 1, 1)
        train = f[f.maturity < cutoff]
        test = f[f.index.year == year]
        assert train.index.max() < cutoff and train.maturity.max() < test.index.min()
        row = {
            "signal": name,
            "year": year,
            "n_train": len(train),
            "dernier_resultat": train.maturity.max(),
            "n_test": len(test),
        }
        for k, cols in [("base", ["spy5", "mature20"]), ("ajout", ["spy5", "mature20", "flag_" + name])]:
            design = f[cols].assign(intercept=1.0)
            coef = np.linalg.lstsq(design.loc[train.index], train.net, rcond=None)[0]
            row[k] = float(np.square(design.loc[test.index] @ coef - test.net).sum())
        rows.append(row)
    result = pd.DataFrame(rows)
    result["gain_relatif"] = 1 - result.ajout / result.base
    return result


def exploratory(a):
    """Post-hoc sensitivity checks, never used to define an alert."""
    cal = a.index
    prices = pd.read_parquet(OUT / "open.parquet", columns=["SPY"]).SPY
    market = (prices.shift(-11) / prices.shift(-1) - 1).reindex(cal)
    assert market.notna().all()
    rows = []
    for name in ("D_corr", "E1", "E3", "E5"):
        flag = a["flag_" + name]
        for label, y in {
            "brut": a.net,
            "borne_10pct": a.net.clip(-0.1, 0.1),
            "5_titres_minimum": a.net.where(a.n >= 5),
            "10_titres": a.net.where(a.n == 10),
            "SPY_sans_stop": market.where(a.net.notna()),
            "ecart_SPY": a.net - market,
            "2021_2025": a.net.where(cal.year < 2026),
            "2026": a.net.where(cal.year == 2026),
        }.items():
            rows.append(dict(signal=name, controle=label, **summary(y, flag)))
    save(pd.DataFrame(rows), "exploration")


def evaluate(a):
    rows = []
    year_rows = []
    predictions = []
    for name in [*NAMES, "J11"]:
        flag = a["flag_" + name]
        row = dict(signal=name, **summary(a.net, flag), **intervals(a.net, flag))
        annual = []
        for year, g in a.groupby(a.index.year):
            annual.append(dict(signal=name, year=year, **summary(g.net, flag.reindex(g.index))))
        year_rows.extend(annual)
        row["annees_favorables"] = sum(r["ecart"] < 0 for r in annual)
        row["ecart_2026"] = annual[-1]["ecart"]
        if name != "J11":
            z = forecast(a, name)
            predictions.append(z)
            row["gain_prevision"] = 1 - z.ajout.sum() / z.base.sum()
            row["retenu"] = row["haut_corrige"] < 0 and row["annees_favorables"] >= 4 and row["gain_prevision"] > 0
        rows.append(row)
    controls = []
    for name in ["A", "B", "C", "A_archive"]:
        flag = alert(trajectory(a[name]), name) if name != "A_archive" else a.flag_A_archive
        orig = a["flag_" + name[0]]
        controls.append(
            dict(
                signal=name,
                differences=int((orig.notna() & flag.notna() & orig.ne(flag)).sum()),
                **summary(a.net, flag),
            )
        )
    save(pd.DataFrame(controls), "sensibilite")
    save(pd.DataFrame(rows), "bilan")
    save(pd.DataFrame(year_rows), "annees")
    save(pd.concat(predictions), "previsions")
    save(a.reset_index(), "quotidien")
    exploratory(a)
    print(
        pd.DataFrame(rows)[
            [
                "signal",
                "n_alerte",
                "n_autres",
                "ecart",
                "bas95",
                "haut95",
                "annees_favorables",
                "ecart_2026",
                "gain_prevision",
            ]
        ].to_string(index=False)
    )


if __name__ == "__main__":
    evaluate(features())
