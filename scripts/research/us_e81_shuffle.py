"""Descriptive check only. Additional permutations never enter the portfolio comparison."""

from unittest.mock import patch

import numpy as np
import pandas as pd

from scripts.research.us_e81_train import DOC, KEY, OUT, base, predict_groups


def evaluate(x, counts, seed):
    ranked = x.sort_values(["t", "E", "oracle_rank", "symbol"], ascending=[True, False, True, True])
    z = ranked[ranked.groupby("t").cumcount() < ranked.t.map(counts)]
    return {
        "seed": seed,
        "auc": base.auc(x, "E").mean(),
        "candidates": len(z),
        "known": z.net.count(),
        "net": z.net.mean(),
        "positive": z.y.mean(),
    }


def main():
    directory = OUT / "diagnostics"
    directory.mkdir(exist_ok=True)
    train = pd.read_parquet(base.OUT / "panel", filters=[("date", "<", base.p.CUT)])
    profile = pd.read_csv(DOC / "families.csv", index_col="symbol")
    f = pd.read_parquet(base.src.OUT / "features.parquet")
    ref = pd.read_csv(DOC / "predictions.csv", parse_dates=["trade_date"], float_precision="round_trip")
    x = ref.merge(f[[*KEY, *base.p.BASE]], on=KEY, validate="1:1")
    counts = pd.read_csv(DOC / "selections.csv").query("arm=='A'").groupby("trade_date").size()
    counts.index = range(len(counts))
    results = [evaluate(x, counts, 81)]
    with patch("scripts.research.us_e81_train.OUT", directory):
        for seed in range(82, 86):
            profile["other"] = np.random.default_rng(seed).permutation(profile.family)
            predict_groups(train, x, profile, "other", f"seed{seed}_")
            x["E"] = x[f"seed{seed}_"]
            results.append(evaluate(x, counts, seed))
    summary = pd.DataFrame(results)
    summary.to_csv(DOC / "permutations.csv", index=False)
    print(summary)


if __name__ == "__main__":
    main()
