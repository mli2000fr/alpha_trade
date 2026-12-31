"""E70: compare precomputed signals to realized N outcomes, before policy replay."""

import numpy as np
import pandas as pd

from scripts.research.us_e70_gagnants import DOC, FLAGS, KEY, OUT, base, prior, verify

ID = ["selection", "bp", "entry", "symbol"]


def detection():
    verify()
    files = [prior.DOC / f for f in ("orders.csv", "buys.csv", "winners.csv")]
    base.verified(prior.DOC, files)
    orders, buys, winners = map(pd.read_csv, files)
    buys = buys[buys.period == "continuous"]
    n = buys[buys.arm == "N"][[*ID, "signal"]]
    reduced = buys[buys.arm == "C"][[*ID, "multiplier"]]
    closed = orders[(orders.arm == "N") & (orders.period == "continuous") & orders.pnl.notna()].copy()
    closed["initial"] = closed.initial_qty.fillna(closed.qty) * closed.entry_price
    closed["ret"] = closed.pnl / closed.initial
    closed["large"] = closed.pnl.ge(0.15 * closed.initial)
    closed["loss"] = closed.pnl.lt(0)
    labels = closed[[*ID, "day", "initial", "pnl", "ret", "large", "loss"]].merge(n, on=ID, how="left", validate="1:1")
    labels = labels.merge(reduced, on=ID, how="left", validate="1:1")
    labels["reduced"] = labels.multiplier.lt(1)
    labels["signal"] = pd.to_datetime(labels.signal)
    if not (labels.signal < pd.to_datetime(labels.entry)).all():
        raise ValueError("Invalid signal calendar")
    ref = winners[winners.arm == "N"].set_index(["selection", "bp"]).total.sort_index()
    pd.testing.assert_series_equal(labels.groupby(["selection", "bp"]).large.sum(), ref, check_names=False)
    parts = []
    for generation, mask in (("B29", labels.selection == "B29"), ("E49", labels.selection != "B29")):
        x = pd.read_parquet(OUT / (generation + ".parquet"))
        parts.append(labels[mask].merge(x, on=KEY, validate="m:1", how="left"))
    z = pd.concat(parts, ignore_index=True)
    if z.votes.isna().any():
        raise ValueError("Unmatched entry")
    z["period"] = np.where(z.selection == "B29", z.entry.str[:4], np.where(z.entry < "2026-06-18", "first", "second"))
    z.to_csv(DOC / "labels.csv", index=False)
    return z


def describe(frame, keys):
    rows = []
    for key, part in frame.groupby(keys):
        for focus, x in (("all", part), ("reduced", part[part.reduced])):
            for tag in ["base", *FLAGS, "0", "1", "2", "3", "4"]:
                match = (
                    x[tag]
                    if tag in FLAGS
                    else x.votes.eq(int(tag))
                    if tag != "base"
                    else pd.Series(True, index=x.index)
                )
                hit = x[match]
                rest = x[~match]
                rows.append(
                    {
                        **dict(zip(keys, key, strict=True)),
                        "focus": focus,
                        "rule": tag,
                        "total": len(x),
                        "n": len(hit),
                        "large": hit.large.sum(),
                        "rate": hit.large.mean(),
                        "other_rate": rest.large.mean(),
                        "recall": hit.large.sum() / x.large.sum() if x.large.sum() else np.nan,
                        "losses": hit.loss.sum(),
                        "loss_rate": hit.loss.mean(),
                        "mean": hit.ret.mean(),
                        "median": hit.ret.median(),
                        "other_mean": rest.ret.mean(),
                    }
                )
    return pd.DataFrame(rows)


def main():
    z = detection()
    s = describe(z, ["selection", "bp"])
    s.to_csv(DOC / "detection.csv", index=False)
    describe(z, ["selection", "bp", "period"]).to_csv(DOC / "periods.csv", index=False)
    print(
        s[(s.selection.isin(["B5", "B29"])) & (s.bp == 8) & (s.rule.isin(["base", *FLAGS]))][
            ["selection", "focus", "rule", "n", "large", "rate", "losses", "mean"]
        ]
        .round(4)
        .to_string(index=False)
    )


if __name__ == "__main__":
    main()
