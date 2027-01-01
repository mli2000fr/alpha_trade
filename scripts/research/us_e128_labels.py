"""E128 · Effet mécanique d'un ajustement homogène des prix, toutes choses égales."""
import numpy as np
import pandas as pd

from modelFactory.oracle.build_labels import nyse_sessions
from modelFactory.oracle.security_continuity import load_security_discontinuities
from modelFactory.oracle_path import directional, labels
from scripts.research.us_e128_sources import BATCH, KEY, WORK
from scripts.research.us_e128_audit import save

# Multiplicateur du nombre d'actions, premier jour de rupture, jour ex observé.
SPLITS = {
    "SNEX": (1.5, "2026-06-09", "2026-07-20"),
    "MNST": (2, "2026-07-13", "2026-08-11"),
    "SFBS": (2, "2026-07-13", "2026-08-21"),
    "RUSHA": (1.5, "2026-07-13", "2026-09-01"),
    "EMBJ": (4, "2026-11-09", "2026-11-16"),
    "SITM": (3, "2026-11-30", "2026-12-07"),
}


def harmonize(bars, symbol):
    result = bars.copy()
    factor, first, _ = SPLITS[symbol]
    assert set(bars.symbol) == {symbol}
    mask = bars.date.lt(first)
    if symbol == "SNEX":
        mask |= bars.date.between("2026-06-22", "2026-07-13", inclusive="left")
    cols = ["open", "high", "low", "close", "adj_close"]
    result.loc[mask, cols] = bars.loc[mask, cols] / factor
    return result


def verify_boundaries():
    from scripts.research.us_e128_sources import DOC
    transitions = pd.read_csv(DOC / "transitions.csv", sep=";", decimal=",")
    confirmed = []
    for symbol, (factor, first, ex) in SPLITS.items():
        expected = {first: factor, ex: 1 / factor}
        if symbol == "SNEX":
            expected.update({"2026-06-22": 1 / factor, "2026-07-13": factor})
        for day, ratio in expected.items():
            row, = transitions[(transitions.symbol == symbol) & (transitions.date == day)].itertuples()
            assert np.isclose(row.facteur, ratio, rtol=.015) and row.stable
            assert row.alerte == (day != ex)
            confirmed.append(dict(symbol=symbol, date=day, ex=ex, facteur_attendu=ratio,
                                  facteur_observe=row.facteur, ouverture_sur_cloture=row.r,
                                  estimation_brute=row.brut_estime, rupture=row.alerte))
    save(pd.DataFrame(confirmed).sort_values(KEY), "bornes")


def compare():
    cal = nyse_sessions("2020-01-01", "2026-12-31")
    reg = load_security_discontinuities()
    cfg = directional.Settings(horizon_sessions=10)
    effects, details = [], []
    target = "oracle_path_extreme10"
    stored = pd.read_parquet(BATCH / "labels.parquet", filters=[("date", ">=", pd.Timestamp("2026-01-01"))])
    eligible = stored[stored.feature_eligible].set_index(KEY)
    old = eligible[target].copy()
    pd.testing.assert_series_equal(labels.classify(eligible.reset_index(), horizon=10).set_index(KEY)[target], old,
                                   check_dtype=False)
    for symbol, (factor, first, ex) in SPLITS.items():
        subset = pd.read_parquet(sorted(BATCH.glob("chunks/*/bars.parquet")), filters=[("symbol", "=", symbol)],
                                 columns=KEY + labels.PRICE_COLUMNS + labels.LINEAGE_COLUMNS)
        subset = subset.sort_values("date").reset_index(drop=True)
        fixed = harmonize(subset, symbol)
        before, after = [labels.symbol_paths(g, cal, start=cal[0], end=cal[-1],
                                             registry=reg, horizon=10)[0].set_index(KEY)
                         for g in (subset, fixed)]
        a, b = [directional.labels(g, cal, cfg, reg.get(symbol, ()), include_net=True).set_index("date")
                for g in (subset, fixed)]
        pd.testing.assert_index_equal(before.index, after.index)
        pd.testing.assert_index_equal(a.index, b.index)
        idx = eligible.index.intersection(before.index)
        np.testing.assert_allclose(eligible.loc[idx, "path_amplitude"], before.loc[idx, "path_amplitude"])
        change = (before.path_amplitude - after.path_amplitude).abs().gt(1e-8)
        hit = idx.intersection(before.index[change])
        eligible.loc[hit, "path_amplitude"] = after.loc[hit, "path_amplitude"]
        net = (a.net - b.net).abs().gt(1e-8)
        flips = a.long.ne(b.long) & a.long.notna() & b.long.notna()
        effects.append(dict(symbol=symbol, facteur=factor, rupture=first, ex=ex,
                            amplitude_H10=int(change.sum()), eligibles=len(hit),
                            rendement_LONG=int(net.sum()), inversion_LONG=int(flips.sum()),
                            gain_vers_perte=int((flips & a.long.eq(1)).sum())))
        details.append(pd.DataFrame({"symbol": symbol, "net_archive": a.net, "harmonise": b.net,
                                     "inverse": flips, "disponible": a.available})[net].reset_index())
    new = labels.classify(eligible.reset_index(), horizon=10).set_index(KEY)[target]
    changed = pd.concat([old.rename("archive"), new.rename("harmonise")], axis=1).dropna()
    changed = changed[changed.archive != changed.harmonise].reset_index()
    save(changed, "oracle")
    save(pd.DataFrame(effects), "cibles")
    save(pd.concat(details), "long")
    print(pd.DataFrame(effects).to_string(index=False), len(changed), changed.symbol.nunique())


def mirrors():
    x = pd.read_parquet(WORK / "mirrors.parquet")
    model = pd.read_parquet(WORK / "batch.parquet", filters=[("symbol", "in", list(x.symbol.unique())),
                                                            ("date", ">=", pd.Timestamp("2026-01-01"))])
    both = x.merge(model, on=KEY, how="outer", suffixes=("", "_lot"), validate="1:1", indicator=True)
    assert both._merge.eq("both").all()
    cols = ["open", "low", "high", "close"]
    both["ecart_lot"] = (both[cols] - both[[c + "_lot" for c in cols]].to_numpy()).abs().max(axis=1)
    both["ecart_miroir"] = (both[cols] - both[[c + "_price" for c in cols]].to_numpy()).abs().max(axis=1)
    both["volume_different"] = both.volume.ne(both.mirror_volume)
    assert both.open_price.notna().all()
    delta = both[(both.ecart_lot > 1e-5) | (both.ecart_miroir > 1e-5) | both.volume_different]
    save(delta, "ecarts_tables")
    print("Miroir", len(x), both.ecart_lot.max(), len(delta), both.ecart_miroir.max(), both.volume_different.sum())


if __name__ == "__main__":
    verify_boundaries()
    mirrors()
    compare()
