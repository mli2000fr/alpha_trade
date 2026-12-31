"""Recreate eligible Per Symbol observations for the two labels and the reused ticker."""

import pandas as pd

from modelFactory.oracle.build_labels import nyse_sessions
from modelFactory.oracle_path import directional
from scripts.research.us_e48_identite import DOC, LIVE, PAIR, digest, js


def rebuild():
    manifest = js(LIVE / "directional/manifest.json")
    cfg = js(LIVE / "protocol.json")["training_config"]["data"]
    calendar = nyse_sessions(
        pd.Timestamp(cfg["training_start_date"]).date(), pd.Timestamp(cfg["training_end_date"]).date()
    )
    bench = LIVE / manifest["benchmark_file"]
    if digest(bench) != manifest["benchmark_sha256"]:
        raise ValueError("Benchmark mismatch")
    benchmark = pd.read_parquet(bench)
    policy = directional.Settings(**manifest["contract"])
    symbols = [*PAIR, "SATS"]
    models = {
        m["symbol"]: m
        for m in manifest["models"]
        if m["side"] == "long" and m["year"] == 2026 and m["symbol"] in symbols
    }
    frames = {}
    rows = []
    for symbol in symbols:
        chunks = [f for f in (LIVE / "chunks").glob("*/done.json") if symbol in js(f)["symbols"]]
        (marker,) = chunks
        f = marker.parent / "bars.parquet"
        if digest(f) != js(marker)["files"][f.name]:
            raise ValueError("Unverified bars")
        bars = pd.read_parquet(f, filters=[("symbol", "==", symbol)])
        features = directional.panels(bars, benchmark, calendar, feature_mode=policy.feature_mode)
        targets = directional.labels(bars, calendar, policy)
        x = features.merge(targets, on="date", validate="1:1")
        fit, cal = directional.split(x, 2026, "long")
        m = models[symbol]
        if (len(fit), len(cal)) != (m["fit_rows"], m["calibration_rows"]) or digest(LIVE / m["file"]) != m["sha256"]:
            raise ValueError(f"Different head {symbol}")
        for sample, g in (("train", fit), ("calibration", cal)):
            frame = g.set_index("date").sort_index()[[*manifest["features"], "long", "available"]]
            frames[symbol, sample] = frame
            rows.append(
                {
                    "symbol": symbol,
                    "sample": sample,
                    "n": len(frame),
                    "start": frame.index.min(),
                    "end": frame.index.max(),
                    "positive": frame.long.sum(),
                    "latest_feature": features.date.max(),
                    "latest_bar": bars.date.max(),
                    "rows_since_oct20": int(bars.date.ge("2026-10-20").sum()),
                }
            )
    for sample in ["train", "calibration"]:
        pd.testing.assert_frame_equal(frames["AGNT", sample], frames["EXPI", sample], check_exact=True)
    return pd.DataFrame(rows)


if __name__ == "__main__":
    table = rebuild()
    table.to_csv(DOC / "training.csv", index=False)
    print(table.to_string(index=False))
