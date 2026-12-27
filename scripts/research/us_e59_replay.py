"""E59. Frozen B29 guide, independent mixed accounts, no replacement or broker."""

import numpy as np
import pandas as pd

from scripts.research import us_e41_tailles as e41
from scripts.research.us_e59_confiance import DIM, DOC, KEY, OUT, PROPOSALS, SEED, load, sizing


def weights(guides, z, factors):
    factors = np.asarray(factors, float)
    if not np.isfinite(factors).all() or not ((factors >= 0) & (factors <= 1)).all():
        raise ValueError("Invalid size")
    plans = [{} for _ in guides]
    for i, s, f in zip(z.i, z.symbol, factors, strict=True):
        if f:
            plans[i][s] = guides[i][s] * f
    return plans


def variants(z):
    result = {
        "B29": np.ones(len(z)),
        "fixed75": np.full(len(z), 0.75),
        "half": np.full(len(z), 0.5),
        "E59": z.factor.to_numpy(),
        "inverse": 1 - z.factor.to_numpy(),
    }
    for k in DIM:
        result["without_" + k] = sizing(z[[c for c in DIM if c != k]].mean(axis=1))
    result["reset"] = sizing(z.confidence + (z.new_only - z.individual) / 4)
    return result


def shuffle(z, rng):
    f = z.factor.to_numpy(copy=True)
    for ids in z.groupby(z.date.dt.to_period("Q")).indices.values():
        f[ids] = rng.permutation(f[ids])
    return f


def replay():
    p, _ = load()
    ref = pd.read_csv(e41.e40.REF, index_col=0, parse_dates=True)
    days, pilot, past, books = e41.setup(ref)
    guides = e41.guide_path(pilot, past, days, [set() for _ in days])
    z = pd.read_csv(PROPOSALS, parse_dates=["date"], float_precision="round_trip")
    expected = [(i, s, w) for i, g in enumerate(guides) for s, w in g.items()]
    if expected != list(zip(z.i, z.symbol, z.weight, strict=True)) or any(
        d.signal != str(day.date()) for d, day in zip(days, ref.index[:-1], strict=True)
    ):
        raise ValueError("Different pilot")
    for bp, b in books.items():
        _, nav, _ = e41.account(days, guides, b, bp, "B29")
        np.testing.assert_allclose(nav, ref[f"B29_{bp}"].iloc[1:], rtol=0, atol=1e-6)
    print("B29 reference OK", len(days), len(z), flush=True)
    z = z[["i", *KEY, "entry", "weight"]].merge(p, on=KEY, how="left", validate="1:1")
    if z.factor.isna().any():
        raise ValueError("Missing signal")
    z["keep"] = ~z.symbol.isin(["EXPI", "SATS"])
    z.to_csv(DOC / "proposals.csv", index=False)
    results, orders, curves = [], [], {}
    rng = np.random.default_rng(SEED)
    for original in (False, True):
        x = z if original else z[z.keep].reset_index(drop=True)
        arms = variants(x)
        if original:
            arms = {k: arms[k] for k in ("B29", "half", "E59", "inverse")}
        else:
            arms.update({f"random{i:02d}": shuffle(x, rng) for i in range(40)})
        for label, factors in arms.items():
            arm = ("original_" if original else "") + label
            random = label.startswith("random")
            plans = weights(guides, x, factors)
            allowed = {(str(d.day), s) for d, g in zip(days, plans, strict=True) for s in g}
            for bp in (8,) if random else (8, 18):
                b = e41.engine.Book(
                    "account", e41.engine.CFG, 100000, bp / 10000, e41.engine.ARGS.margin_interest_annual
                )
                r, nav, events = e41.account(days, plans, b, bp, arm)
                if any((o["day"], o["symbol"]) not in allowed for o in events if o["reason"] == "OPEN"):
                    raise ValueError("Replacement trade")
                curve = pd.Series(np.r_[b.nav, nav], index=ref.index)
                r.update(
                    stress=curve["2025-04-08"] / curve["2024-11-27"] - 1,
                    early=curve["2025-02-28"] / curve["2024-11-27"] - 1,
                    average_size=factors.mean(),
                    rejected=int((factors == 0).sum()),
                )
                results.append(r)
                if not random:
                    curves[f"{arm}_{bp}"] = curve
                    orders.append(pd.DataFrame(events).assign(arm=arm, bp=bp))
            if not random or arm.endswith("0"):
                print(arm, round(results[-1]["end"]), flush=True)
    pd.DataFrame(results).drop(columns=["shift", "guides_scaled", "buys_scaled"]).to_csv(
        DOC / "accounts.csv", index=False
    )
    pd.DataFrame(curves).to_csv(DOC / "equity.csv", index_label="date")
    pd.concat(orders, ignore_index=True).to_csv(OUT / "orders.csv", index=False)


if __name__ == "__main__":
    replay()
