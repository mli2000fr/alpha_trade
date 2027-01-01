"""E128 · Détection de ruptures dans les prix du candidat, hors production."""
import numpy as np
import pandas as pd

from scripts.research.us_e128_sources import DOC, KEY, WORK, universe


def save(x, name):
    DOC.mkdir(parents=True, exist_ok=True)
    x.to_csv(DOC / f"{name}.csv", encoding="utf-8-sig", index=False,
             decimal=",", sep=";", float_format="%.8f")


def scan(daily, raw):
    """Le quotient brut / quotidien doit rester stable entre deux ajustements."""
    x = daily.sort_values(KEY).reset_index(drop=True)
    assert not x.duplicated(KEY).any() and not raw.duplicated(KEY).any()
    x = x.merge(raw[KEY + ["raw_open"]], how="left", on=KEY)
    g = x.groupby("symbol", sort=False)
    x["precedent"] = g.close.shift()
    x["r"] = x.open / x.precedent
    x["c"] = x.close / x.precedent
    x["saut"] = (x[["r", "c"]].max(axis=1) >= 1.4) | (x[["r", "c"]].min(axis=1) <= 1 / 1.4)
    x["invalide"] = ((x[["open", "low", "close", "high"]] <= 0).any(axis=1)
                     | x.high.lt(x[["close", "open", "low"]].max(axis=1))
                     | x.low.gt(x[["close", "open"]].min(axis=1)))
    x["sans_volume"] = x.volume.le(0)
    x["k"] = x.raw_open / x.open
    y = x.loc[x.k.gt(0), KEY + ["k", "r", "precedent"]].copy()
    h = y.groupby("symbol", sort=False)
    y["avant"] = h.k.shift()
    y["facteur"] = y.k / y.avant
    y["ecart_jours"] = h.date.diff().dt.days
    y["stable"] = ((h.k.shift(2) / y.avant - 1).abs().lt(.018)
                   & (h.k.shift(-1) / y.k - 1).abs().lt(.018)
                   & y.ecart_jours.le(7))
    # Reconstituer la clôture précédente sur l'échelle brute, seulement si J-1 observé.
    y["brut_estime"] = (y.r * y.facteur).where(g.date.shift().loc[y.index] == h.date.shift())
    a, b = np.log(y.r).abs(), np.log(y.brut_estime).abs()
    y["compensation"] = a.gt(.05) & (b.lt(.06) | b.lt(.5 * a)) & b.lt(a)
    y["transition"] = np.log(y.facteur).abs().gt(.05)
    y["alerte"] = y.transition & y.compensation & y.stable
    x["alerte"] = y.alerte.reindex(x.index, fill_value=False)
    stats = x.groupby("symbol").agg(
        debut=("date", "min"), fin=("date", "max"), jours=("date", "size"),
        controles=("k", "count"), sauts=("saut", "sum"), alertes=("alerte", "sum"),
        ohlc_invalides=("invalide", "sum"), sans_volume=("sans_volume", "sum"),
        remplis=("is_filled", "sum")).reset_index()
    return stats, x.loc[x.saut | x.alerte | x.invalide], y.loc[y.transition]


def main():
    daily, events, changes = [], [], []
    for file, folder in [("warmup", "before"), ("batch", "openings")]:
        expected = {f"{i:04d}.parquet" for i in range(0, len(universe()), 25)}
        assert expected == {p.name for p in (WORK / folder).glob("*.parquet")}
        raw = pd.read_parquet(WORK / folder, columns=KEY + ["raw_open"])
        if folder == "openings":
            raw = pd.concat([raw, pd.read_parquet(WORK / "late.parquet", columns=KEY + ["raw_open"])]
                            ).drop_duplicates(KEY, keep="first")
        daily.append((pd.read_parquet(WORK / f"{file}.parquet"), raw))
    x, raw = [pd.concat(v, ignore_index=True) for v in zip(*daily)]
    daily.clear()
    assert sorted(x.symbol.unique()) == universe()
    # Découpage par titre, y compris au passage de 2019 à 2020.
    by_symbol = universe()
    for i in range(0, len(by_symbol), 300):
        part = by_symbol[i:i+300]
        stat, event, change = scan(x[x.symbol.isin(part)], raw[raw.symbol.isin(part)])
        daily.append(stat)
        events.append(event)
        changes.append(change)
    stats = pd.concat(daily, ignore_index=True)
    for name, f, r in [("lot", x[x.date.dt.year >= 2020], raw[raw.date.dt.year >= 2020]),
                       ("historique", x[x.date.dt.year < 2020], raw[raw.date.dt.year < 2020])]:
        z = f[KEY].merge(r, how="left", on=KEY).groupby("symbol").raw_open.agg(["size", "count"])
        stats = stats.join(z.add_prefix(name + "_"), on="symbol")
    assert stats.controles.sum() == stats.lot_count.sum() + stats.historique_count.sum()
    for name, frame in [("univers", stats), ("sauts", pd.concat(events)), ("transitions", pd.concat(changes))]:
        print(name, len(frame), flush=True)
        save(frame, name)
    print(stats.sum(numeric_only=True), flush=True)


if __name__ == "__main__":
    main()
