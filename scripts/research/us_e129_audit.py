"""Audit après réparation. Rapports en clair hors des artefacts de production."""
from pathlib import Path
import numpy as np
import pandas as pd

from common.daily_bar_sources import select_daily_bars
from modelFactory.oracle.build_labels import nyse_sessions
from scripts.research.us_e128_sources import WORK as HISTORY
from scripts.research.us_e128_audit import scan
from scripts.research.us_e129_sources import WORK, DOC, END, START, KEY, symbols
from scripts.repair_e129_splits import OTHER, SPLITS


def save(frame, name):
    DOC.mkdir(parents=True, exist_ok=True)
    frame.to_csv(DOC / f"{name}.csv", encoding="utf-8-sig", index=False,
                 sep=";", decimal=",", float_format="%.8f")


def consecutive(x, flag):
    return flag.groupby([x.symbol, (~flag).cumsum()]).transform("sum").where(flag, 0)


def verify(x, cal):
    """x est trié et dédoublonné. Séparer manque de séances et fin de cotation."""
    x = x.copy()
    if x.duplicated(KEY).any():
        raise ValueError("Plusieurs lignes pour une même séance")
    group = x.groupby("symbol", sort=False)
    x["hors_calendrier"] = ~x.date.isin(cal)
    x["seance"] = cal.get_indexer(x.date)
    x["trou"] = (x.seance.where(~x.hors_calendrier).groupby(x.symbol).diff() - 1).clip(lower=0).fillna(0)
    x["miroir_absent"] = x.mirror.isna() & x.is_filled.eq(0)
    x["autre_source"] = x.mirror.notna() & x.mirror.ne(x.data_source)
    x["conflit"] = x.mirror.eq(x.data_source) & (
        x.price_diff.ne(0) | x.vol_diff.ne(0) | x.data_adjustment.ne(x.mirror_adj))
    x["base_suspecte"] = x.adj_close.ne(x.close) | x.data_adjustment.ne("split")
    x["rupture_id"] = group.instrument_id.diff().fillna(0).ne(0)
    x["fige"] = consecutive(x, x.volume.eq(0))
    x["plat"] = consecutive(x, x.close.eq(group.close.shift()) & x.low.eq(x.high))
    x["cloture_avant"] = group.close.shift()
    x["retour"] = x.close / x.cloture_avant - 1
    x["ratio"] = x.open / x.cloture_avant
    x["rendement_ecart"] = x.trou.eq(0) & x.daily_return.sub(x.retour).abs().gt(.001)
    x["extrême"] = x.ratio.ge(2) | x.ratio.le(.5) | x.high.ge(x.low * 2)
    x["fin_source"] = group.data_source.shift().notna() & x.data_source.ne(group.data_source.shift())
    x["saut_source"] = x.fin_source & ~x.ratio.between(.85, 1.15)
    median = group.volume.transform(lambda col: col.shift().rolling(30, min_periods=20).median())
    x["pic"] = (x.volume > 100 * median) & median.gt(0) & x.volume.gt(1000)
    x["volume_recent_nul"] = x.date.ge("2020") & x.volume.le(0)
    fields = ["hors_calendrier", "trou", "miroir_absent", "autre_source", "conflit",
              "base_suspecte", "rupture_id", "rendement_ecart", "extrême", "saut_source", "pic", "volume_recent_nul"]
    agg = x.groupby("symbol")[fields].sum().join(x.groupby("symbol")[["fige", "plat"]].max())
    x["detail"] = x[[c for c in fields if c != "autre_source"]].astype(bool).any(axis=1) | x.fige.ge(5) | x.plat.ge(5)
    keys = KEY + ["open", "close", "volume", "data_source", "ratio", "fige", "plat"] + fields
    return agg, x.loc[x.detail, keys]


def volume_segments(x):
    bars = pd.read_parquet(WORK / "volumes")
    z = x.merge(bars, on=KEY, validate="1:1")
    z = z[z.n.ge(45) & z.raw_v.gt(0) & z.volume.gt(0)].sort_values(KEY)
    # Les cinq minutes régulières omettent notamment une partie des enchères.
    # Une médiane trop éloignée du niveau récent alerte sans définir un correctif.
    z["k"] = z.hi / z.high
    z["rel"] = z.volume / z.raw_v / z.k
    z["segment"] = np.log(z.k).groupby(z.symbol).diff().abs().gt(.05).cumsum()
    info = z.groupby(["symbol", "segment"]).agg(
        debut=("date", "min"), fin=("date", "max"), jours=("date", "size"),
        echelle=("k", "median"), dispersion=("k", "std"), ratio=("rel", "median")).reset_index()
    info = info[info.jours.ge(15)].copy()
    info["reference"] = info.groupby("symbol").ratio.transform("last")
    info["ecart"] = info.ratio / info.reference
    info["alerte"] = ~info.ecart.between(.6, 1.65) | ~info.ratio.between(.85, 3.5)
    info["double_possible"] = (info.alerte & info.jours.ge(60) & info.echelle.ge(1.45)
                               & info.fin.ge("2020") & info.dispersion.div(info.echelle).lt(.01)
                               & info.ratio.div(info.echelle).between(.95, 1.8))
    save(info[info.double_possible].sort_values("ratio", ascending=False), "volumes_prioritaires")
    witnesses = info.loc[info.double_possible, ["symbol", "fin"]].rename(columns={"fin": "date"})
    witnesses = witnesses.merge(x[KEY + ["close", "volume"]], on=KEY, validate="1:1")
    save(witnesses, "temoins_volume")
    save(info, "volumes")
    print("Volumes", bars.symbol.nunique(), len(bars), info[info.alerte].symbol.nunique())
    return info.groupby("symbol").agg(segments_volume=("alerte", "sum"), doubles_possibles=("double_possible", "sum"))


def monthly(x, raw, events):
    a = x[KEY + ["open"]].merge(raw, on=KEY)
    a["k"] = a.raw_open / a.open
    a["mois"] = a.date.dt.to_period("M")
    m = a.groupby(["symbol", "mois"]).k.agg(["median", "size", "std"]).reset_index()
    m["dispersion"] = m["std"] / m["median"]
    m = m[m["size"].ge(10)]
    # Une divergence persistante peut aussi signaler un ancien porteur du même ticker.
    shifts = events.loc[events.stable & ~events.compensation, KEY].copy()
    shifts["mois"] = shifts.date.dt.to_period("M")
    unstable = m[m.dispersion.gt(.06)].merge(
        shifts[["symbol", "mois"]].drop_duplicates(), how="left", indicator=True)
    unstable = unstable[unstable._merge.eq("left_only")].drop(columns="_merge")
    save(unstable, "ecarts_mensuels")
    return unstable.groupby("symbol").size().rename("mois_instables")


def cross(x):
    independent = pd.read_parquet(WORK / "independent.parquet").sort_values("observed_at").drop_duplicates(KEY, keep="last")
    independent["date"] = pd.to_datetime(independent.date)
    both = x.merge(independent[KEY + ["open", "close"]], on=KEY, suffixes=("", "_brut"), validate="1:1")
    # Les deux événements de fin d'année sont postérieurs au début du flux brut.
    k = np.ones(len(both))
    for s, (_, ex, f) in SPLITS.items():
        k[(both.symbol == s) & (both.date < ex)] = float(f)
    both["ecart"] = (both.close_brut / both.close / k - 1).abs()
    both["alerte"] = both.ecart.gt(.10)
    save(both[both.alerte][KEY + ["close", "close_brut", "ecart"]], "ecarts_independants")
    print("Indépendant", len(both), both.symbol.nunique(), both.alerte.sum())
    return both.groupby("symbol").alerte.sum().rename("ecarts_independants")


def main():
    names = symbols()
    full = pd.read_parquet(WORK / "audit")
    if set(full.symbol) != set(names) | {"DD", "MLI", "SPY"}:
        raise ValueError("Couverture de la base modifiée")
    x = select_daily_bars(full).sort_values(KEY).reset_index(drop=True)
    del full
    external = x[~x.symbol.isin(names)]
    print("Hors liste", external.groupby("symbol").size().to_dict())
    x = x[x.symbol.isin(names)].reset_index(drop=True)
    raw = pd.concat([pd.read_parquet(HISTORY / name, columns=KEY + ["raw_open"])
                     for name in ("before", "openings", "late.parquet")], ignore_index=True).drop_duplicates(KEY)
    cal = nyse_sessions(START, END)
    frames, details, transitions = [], [], []
    for i in range(0, len(names), 200):
        syms = names[i:i+200]
        part = x[x.symbol.isin(syms)]
        stats, _, events = scan(part, raw[raw.symbol.isin(syms)])
        check, alerts = verify(part, cal)
        frames.append(stats.set_index("symbol").join(check))
        details.append(alerts)
        transitions.append(events)
    report = pd.concat(frames)
    events = pd.concat(transitions)
    report = report.join(monthly(x, raw, events))
    del raw
    save(events[events.alerte | events.compensation], "ruptures")
    save(pd.concat(details), "details")
    report = report.join(volume_segments(x)).join(cross(x))
    ids = pd.read_parquet(WORK / "identity.parquet").set_index("symbol")
    report = report.join(ids[["is_active", "mapping_status", "exchange_mic"]], validate="1:1")
    for column, file in [("present_collecte", "stock_bars_daily"), ("liste_ordinaire", "action_ordinaire")]:
        data = Path("config/univers_batch", file + ".txt").read_text(encoding="utf-8-sig")
        report[column] = report.index.isin(data.strip().split(","))
    report["retard"] = len(cal) - cal.searchsorted(report.fin, side="right")
    report["couverture_brute"] = report.controles / report.jours
    report["priorite"] = np.select([
        report[["conflit", "ohlc_invalides", "base_suspecte", "miroir_absent", "rupture_id"]].sum(axis=1).gt(0)
        | ~report.present_collecte | report.mapping_status.ne("mapped"),
        report.fige.ge(5) | report.extrême.gt(0) | report.alertes.gt(0) | report.ecarts_independants.gt(0)
        | report.mois_instables.ge(2),
        report.retard.gt(0) | report.controles.eq(0) | report.segments_volume.gt(0) | report.trou.gt(0)
        | report.is_active.ne(1) | report.saut_source.gt(0) | report.volume_recent_nul.gt(0)
        | report.rendement_ecart.gt(0) | report.hors_calendrier.gt(0) | report.pic.gt(0) | report.plat.ge(5)
    ], ["structure", "prix", "couverture ou volume"], default="aucune alerte prioritaire")
    save(report.reset_index(), "univers")
    save(report.loc[report.retard.gt(0)].sort_values("fin").reset_index(), "historiques_arretes")
    print(report.priorite.value_counts(), report.sum(numeric_only=True))
    earlier = select_daily_bars(pd.read_parquet(WORK / "before")).set_index(KEY).sort_index()
    now = pd.concat([x, external]).set_index(KEY).sort_index()
    pd.testing.assert_index_equal(earlier.index, now.index)
    cols = ["open", "high", "low", "close", "adj_close", "volume", "vwap", "daily_return"]
    changes = (earlier[cols].fillna(-99999) != now[cols].fillna(-99999)).any(axis=1)
    changed = now[changes].reset_index()
    assert set(changed.symbol) == set(SPLITS) | set(OTHER)
    print("Lignes modifiées dans le périmètre", changes.sum())
    save(changed.groupby("symbol").agg(debut=("date", "min"), fin=("date", "max"), lignes=("date", "size")).reset_index(), "modifications")


if __name__ == "__main__":
    main()
