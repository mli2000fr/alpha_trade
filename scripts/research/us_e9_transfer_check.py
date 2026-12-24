"""Post-hoc E9 diagnostic. Benchmark on historical Oracle names outside the withheld group."""

import pandas as pd

from scripts.research.us_e9_hierarchy import DOC, ROOT, YEARS, audit, bucket


def main():
    history = pd.read_parquet(audit.PANEL, columns=["date", "symbol", "available", "long"])
    history["bucket"] = history.symbol.map(bucket)
    test = pd.read_parquet(ROOT / "scores.parquet")
    test = test[test.long.notna()].copy()
    for year in YEARS:
        cutoff = pd.Timestamp(year, 1, 1)
        train = history[history.date.ge("2021-01-01") & history.available.lt(cutoff) & history.long.notna()]
        for part in range(5):
            eligible = train[train.bucket.ne(part)]
            reference = eligible.groupby("date").long.mean().mean()
            test.loc[test.date.dt.year.eq(year) & test.bucket.eq(part), "oracle_rate"] = reference
    if test.oracle_rate.isna().any():
        raise ValueError("Missing Oracle-only benchmark")
    categories = pd.cut(
        test.history, [-1, 251, 755, 1259, float("inf")], labels=["0-251", "252-755", "756-1259", "1260+"]
    )
    rows = []
    for key in ["all", *categories.cat.categories]:
        g = test if key == "all" else test[categories.eq(key)]
        row = {"history": key, "observations": len(g), "symbols": g.symbol.nunique()}
        for arm in ["oracle_rate", "excluded_common", "excluded_hierarchy"]:
            row[arm] = (g[arm] - g.long).pow(2).groupby(g.date).mean().mean()
        rows.append(row)
    result = pd.DataFrame(rows)
    result.to_csv(DOC / "diagnostic_transfert.csv", index=False)
    print(result.to_string(index=False))


if __name__ == "__main__":
    main()
