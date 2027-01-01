"""Recompute both annual LONG probability panels on the identical corrected data."""
import joblib
import sys
import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from modelFactory.oracle_path import directional
from modelFactory.oracle_path.directional_metrics import predict
from modelFactory.oracle_path.train import digest
from scripts.research.us_e131_data import DATES, NAMES, KEY, ROOTS, WORK as SOURCE
from scripts.research.us_e135_replay import WORK, NATIVE


def main(snapshot=False):
    WORK.mkdir(exist_ok=True, parents=True)
    window = ("date","==",DATES[-1]) if snapshot else ("date","<=",DATES[-12])
    data = pd.read_parquet(SOURCE/"panel", filters=[window])
    # Apply the two available 2027 heads to a single fixed input only.
    # Never use the snapshot as a dated trade or a backtest.
    start, end = (pd.Timestamp("2027-01-01"),)*2 if snapshot else (DATES[0], DATES[-12])
    assert not data.duplicated(KEY).any() and set(data.symbol) <= set(NAMES)
    result = data[KEY+["net","available"]].copy()
    for label, name in NATIVE.items():
        root = ROOTS[name]
        manifest, _ = directional.load_manifest(root)
        selector = directional.ModelSelector(manifest)
        result[label] = np.nan
        result["hash_"+label] = ""
        for i, (s, rows) in enumerate(data.groupby("symbol", observed=True)):
            record = selector.select(s,"long",start)
            assert record == selector.select(s,"long",end)
            if record is None:
                continue
            path = root/record["file"]
            assert pd.Timestamp(record["available"]) < start and digest(path) == record["sha256"]
            weights = joblib.load(path)
            assert weights["features"] == manifest["features"]
            result.loc[rows.index, label] = predict(weights, rows)
            result.loc[rows.index, "hash_"+label] = record["sha256"]
            if not i%400:
                print(name, i, flush=True)
        if snapshot:
            continue
        archived = pd.read_parquet(SOURCE/name/"long.parquet", filters=[window])
        check = archived.merge(result, on=KEY, how="left", validate="1:1")
        np.testing.assert_allclose(check.long_probability,check[label],atol=1e-12,rtol=0.)
        assert check.long_model_sha256.eq(check["hash_"+label]).all()
    if snapshot:
        result = result.drop(columns=["net","available"])
    result.to_parquet(WORK/("snapshot.parquet" if snapshot else "panel.parquet"),index=False)


if __name__ == "__main__":
    with threadpool_limits(limits=1):
        main("snapshot" in sys.argv)
