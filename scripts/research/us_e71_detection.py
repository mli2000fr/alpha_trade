"""E71: compare frozen features against matched closed trades from E70."""

import pandas as pd

from scripts.research.us_e70_detection import ID
from scripts.research.us_e71_rebonds import DOC, FLAGS, OUT, base, prior, verify


def labels():
    verify()
    files = [prior.DOC / "labels.csv", prior.DOC / "orders.csv"]
    base.verified(prior.DOC, files)
    z = pd.read_csv(
        files[0],
        parse_dates=["signal"],
        usecols=[*ID, "day", "initial", "pnl", "ret", "large", "loss", "signal", "multiplier", "reduced", "period"],
    )
    trades = pd.read_csv(files[1])
    closed = trades[(trades.arm == "N") & (trades.period == "continuous") & trades.pnl.notna()]
    z = z.merge(closed[[*ID, "reason"]], on=ID, how="left", validate="1:1")
    if z.reason.isna().any() or not (z.signal < pd.to_datetime(z.entry)).all():
        raise ValueError("Invalid matched outcomes")
    z["stop"] = z.reason.str.startswith("STOP")
    parts = []
    for generation, mask in (("B29", z.selection == "B29"), ("E49", z.selection != "B29")):
        x = pd.read_parquet(OUT / (generation + ".parquet"))
        parts.append(z[mask].merge(x, on=["signal", "symbol"], validate="m:1", how="left"))
    data = pd.concat(parts, ignore_index=True)
    if data.votes.isna().any():
        raise ValueError("Missing signal")
    data.to_csv(DOC / "labels.csv", index=False)
    return data


def describe(data, keys):
    result = []
    for key, part in data.groupby(keys):
        for focus, x in (("all", part), ("reduced", part[part.reduced])):
            for rule in ("base", "drop", *FLAGS):
                match = x[rule] if rule != "base" else pd.Series(True, index=x.index)
                hit = x[match]
                # B-F are conditional tests on the same strong declines.
                peer = x[~match & x["drop"]] if rule in ("B", "C", "D", "E", "F") else x[~match]
                result.append(
                    {
                        **dict(zip(keys, key, strict=True)),
                        "focus": focus,
                        "rule": rule,
                        "total": len(x),
                        "n": len(hit),
                        "large": hit.large.sum(),
                        "rate": hit.large.mean(),
                        "losses": hit.loss.sum(),
                        "loss_rate": hit.loss.mean(),
                        "stops": hit.stop.sum(),
                        "stop_rate": hit.stop.mean(),
                        "mean": hit.ret.mean(),
                        "median": hit.ret.median(),
                        "other_n": len(peer),
                        "other_rate": peer.large.mean(),
                        "other_mean": peer.ret.mean(),
                        "other_loss_rate": peer.loss.mean(),
                        "other_stop_rate": peer.stop.mean(),
                    }
                )
    return pd.DataFrame(result)


def main():
    data = labels()
    det = describe(data, ["selection", "bp"])
    det.to_csv(DOC / "detection.csv", index=False)
    describe(data, ["selection", "bp", "period"]).to_csv(DOC / "periods.csv", index=False)
    print(
        det[
            (det.focus == "reduced") & det.selection.isin(["B5", "B29"]) & (det.bp == 8) & ~det.rule.str.startswith("H")
        ][["selection", "rule", "n", "large", "losses", "stops", "mean", "median"]]
        .round(4)
        .to_string(index=False)
    )


if __name__ == "__main__":
    main()
