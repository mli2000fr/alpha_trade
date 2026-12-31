"""E48. Offline identity audit of frozen US prices, Oracle samples and LONG models."""

import json
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.us_e1_inputs import digest

DOC = Path("doc/backtesting/us_e48_identite_20261227")
ROOT = Path("artifacts/research")
OUT = ROOT / "us_e48_identite/20261227-v1"
B = ROOT / "us_q051_feature_groups/20261116-lot1/variants/B"
MODELS = Path("artifacts/models")
LIVE = MODELS / "model-factory-20261213163023-2320eb/oracle_path"
PAIR = ["AGNT", "EXPI"]
CHANGE = pd.Timestamp("2026-05-08")
FIELDS = ["date", "symbol", "open", "high", "low", "close", "volume", "is_filled"]


def js(f):
    return json.loads(f.read_bytes())


def invalid(date, symbol):
    return (symbol.eq("AGNT") & date.lt(CHANGE)) | (symbol.eq("EXPI") & date.ge(CHANGE))


def collisions(bars):
    """Report exact daily coincidences. No decision to merge is based on this alone."""
    x = bars.dropna(subset=FIELDS)
    x = x[x.is_filled.eq(0) & x.volume.gt(0) & x.close.gt(0)]
    keys = ["date", "close", "volume"]
    y = x.loc[x.duplicated(keys, keep=False), FIELDS]
    p = y.merge(y, on=keys, suffixes=("_a", "_b")).query("symbol_a<symbol_b").copy()
    p["exact"] = p.open_a.eq(p.open_b) & p.high_a.eq(p.high_b) & p.low_a.eq(p.low_b)
    return (
        p.groupby(["symbol_a", "symbol_b"])
        .agg(start=("date", "min"), end=("date", "max"), common=("date", "size"), exact=("exact", "sum"))
        .reset_index()
    )


def bars_for(path):
    if path is None:
        files = sorted((ROOT / "us_e9_hierarchy/20261223-v1/bars").glob("*.parquet"))
        hashes = js(ROOT / "us_e31_divergences/20261226-v1/protocol.json")["hashes"]
    else:
        files = sorted((path / "chunks").glob("*/bars.parquet"))
    chunks = []
    for f in files:
        h = hashes[f.as_posix()] if path is None else js(f.parent / "done.json")["files"][f.name]
        if digest(f) != h:
            raise ValueError(f"Different bars {f}")
        chunks.append(pd.read_parquet(f, columns=FIELDS))
    return pd.concat(chunks, ignore_index=True)


def oracle(path):
    from modelFactory.oracle.walk_forward import build_folds_adaptive

    config = js(path / "protocol.json")
    wf = config["training_config"]["walk_forward"]
    target = "oracle_path_extreme10"
    labels = pd.read_parquet(
        path / "labels.parquet", columns=["date", "symbol", target, "oracle_available_date"]
    ).dropna(subset=[target])
    folds = build_folds_adaptive(
        labels[["date"]].drop_duplicates(),
        min_train_dates=wf["min_train_size"],
        val_dates=wf["val_size"],
        test_dates=wf["test_size"],
        step_dates=wf["step_size"],
        max_splits=wf["max_splits"],
        forecast_horizon=config["horizon"],
        materialize=False,
    )
    cols = js(path / "feature_profile.json")["feature_columns"]
    base = [c for c in cols if not c.endswith("_xs_rank")]
    # Equal inputs on the same date also receive the same percentile ranks.
    if not all(c.removesuffix("_xs_rank") in base for c in cols):
        raise ValueError("Missing rank source")
    parts = []
    for f in sorted((path / "chunks").glob("*/done.json")):
        m = js(f)
        if set(m["symbols"]).intersection(PAIR):
            data = f.parent / "features.parquet"
            if digest(data) != m["files"][data.name]:
                raise ValueError("Changed features")
            parts.append(pd.read_parquet(data, columns=["date", "symbol", *base], filters=[("symbol", "in", PAIR)]))
    pair = labels[labels.symbol.isin(PAIR)].merge(pd.concat(parts), on=["date", "symbol"], validate="1:1")
    a, b = [pair[pair.symbol.eq(s)].set_index("date").sort_index() for s in PAIR]
    dates = a.index.intersection(b.index)
    a, b = a.loc[dates], b.loc[dates]
    same = (a[base].eq(b[base]) | (a[base].isna() & b[base].isna())).all(axis=1)
    near = np.isclose(a[base].to_numpy(float), b[base].to_numpy(float), rtol=1e-5, atol=1e-7, equal_nan=True).all(
        axis=1
    )
    y = a[target].eq(b[target])
    for fold in folds:
        metrics = js(path / "folds" / fold["t_start"] / "done.json")["metrics"]
        for section, bound in [("train", "val_start"), ("val", "t_start")]:
            d = fold[section + "_dates"]
            cutoff = pd.Timestamp(fold[bound])
            count = int((labels.date.isin(d) & labels.oracle_available_date.lt(cutoff)).sum())
            if count != metrics["n_" + section]:
                raise ValueError(f"Unexpected {section} count {count} vs {metrics['n_' + section]}")
            keep = dates.isin(d) & a.oracle_available_date.lt(cutoff) & b.oracle_available_date.lt(cutoff)
            yield {
                "fold": fold["t_start"],
                "section": section,
                "rows": count,
                "paired": int(keep.sum()),
                "same_target": int((keep & y).sum()),
                "exact_inputs_target": int((keep & same & y).sum()),
                "near_raw_target": int((keep & near & y).sum()),
                "inputs": len(cols),
                "raw_inputs": len(base),
            }


def long_models(label, path):
    if label == "pipeline":
        manifest = js(path / "directional/manifest.json")
        records = [
            dict(m, model_year=m["year"], file=str(path / m["file"])) for m in manifest["models"] if m["side"] == "long"
        ]
    else:
        files = js(B / "models.json")[label]["research_model_files"]
        records = [
            m
            for f in sorted((B.parents[1] / "jobs").glob(f"{label}-*/models.json"))
            for m in js(f)["models"]
            if m["variant"] == "B" and m["file"] in files
        ]
        if {m["file"]: m["sha256"] for m in records} != files:
            raise ValueError(f"Different research heads {label}")
    df = pd.DataFrame(records)
    dupe = df.duplicated(["model_year", "sha256"], keep=False)
    group = df[dupe | df.symbol.isin(PAIR)].copy()
    for m in group.itertuples():
        if digest(Path(m.file)) != m.sha256:
            raise ValueError(f"Different weights {m.symbol}")
    group["identical"] = dupe.loc[group.index]
    return group[
        [
            "symbol",
            "model_year",
            "fit_start",
            "fit_end",
            "fit_rows",
            "calibration_rows",
            "available",
            "identical",
            "sha256",
        ]
    ].assign(source=label, heads=len(df))


def main():
    OUT.mkdir(exist_ok=True, parents=True)
    prices = []
    overlaps = []
    folds = []
    heads = []
    sources = {
        "E9": None,
        "pipeline": LIVE,
        **{y: MODELS / m["batch_id"] / "oracle_path" for y, m in js(B / "models.json").items()},
    }
    for label, path in sources.items():
        bars = bars_for(path)
        if bars.duplicated(["symbol", "date"]).any():
            raise ValueError("Duplicate key")
        universe = bars.symbol.nunique()
        planned = set(js(path / "protocol.json")["universe"]) if path else set(bars.symbol)
        if not set(bars.symbol) <= planned or not set(PAIR) <= set(bars.symbol):
            raise ValueError("Unexpected symbol coverage")
        c = collisions(bars)
        prices.append(
            {
                "source": label,
                "start": bars.date.min(),
                "end": bars.date.max(),
                "rows": len(bars),
                "symbols": universe,
                "missing": len(planned) - universe,
                "pairs": len(c),
                "exact_pairs": c.exact.gt(0).sum(),
                "outside": invalid(bars.date, bars.symbol).sum(),
            }
        )
        overlaps.append(c.assign(source=label))
        del bars
        if path:
            folds.append(pd.DataFrame(oracle(path)).assign(source=label))
            heads.append(long_models(label, path))
        print(label, c.nlargest(3, "common").to_dict("records"), flush=True)
        for k, parts in {"prices": prices, "collisions": overlaps, "oracle": folds, "long_models": heads}.items():
            if parts:
                frame = pd.DataFrame(parts) if k == "prices" else pd.concat(parts, ignore_index=True)
                frame.to_csv(DOC / f"{k}.csv", index=False)


if __name__ == "__main__":
    main()
