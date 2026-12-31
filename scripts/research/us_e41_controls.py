"""E41. Descriptive tests on the leading size within each signal ahead of B29."""

import numpy as np
import pandas as pd

from scripts.research.us_e41_tailles import DOC, RULES, account, flags, load, scale


def random_mask(z, rule, rng):
    years = z.date.str[:4]
    mask = pd.Series(False, index=z.index)
    for year, k in z[z[rule]].groupby(years).size().items():
        pool = z.index[years.eq(year) & z["known_" + rule]]
        mask.loc[rng.choice(pool, size=k, replace=False)] = True
    return mask


def alternatives(z, rule, rng):
    for s in sorted(z.loc[z[rule], "symbol"].unique()):
        yield "restore", s, z[rule] & z.symbol.ne(s)
    for trial in range(99):
        yield "random", str(trial), random_mask(z, rule, rng)


def main():
    ref, _, (days, _, _, books), guides, z = load()
    pd.testing.assert_frame_equal(z, pd.read_csv(DOC / "proposals.csv", float_precision="round_trip"))
    results = pd.read_csv(DOC / "accounts.csv").query("bp==8")
    rng = np.random.default_rng(41041)
    rows = []
    for rule in RULES:
        lead = results[results.rule.eq(rule)].nlargest(1, "end").iloc[0]
        if lead.end <= ref.B29_8.iloc[-1]:
            continue
        for kind, name, mask in alternatives(z, rule, rng):
            weights = scale(guides, flags(z, mask, len(days)), int(lead["size"]))
            for bp, b in books.items():
                r, _, _ = account(days, weights, b, bp, lead.arm)
                rows.append(
                    [
                        lead.arm,
                        kind,
                        name,
                        bp,
                        mask.sum(),
                        r["end"],
                        r["end"] - ref[f"B29_{bp}"].iloc[-1],
                        r["intraday_dd"],
                        r["large"],
                    ]
                )
        print(lead.arm, len(rows), flush=True)
    pd.DataFrame(rows, columns=["arm", "kind", "item", "bp", "affected", "end", "delta", "dd", "large"]).to_csv(
        DOC / "controls.csv", index=False
    )


if __name__ == "__main__":
    main()
