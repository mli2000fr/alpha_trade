"""E51. Compare the old and new US portfolios with the same clocks, prices and fees."""

import json

import numpy as np
import pandas as pd

from scripts.research.us_e50_inputs import DOC, OLD, OUT, PREVIOUS, REPORT, e49
from scripts.research.us_e50_replay import FEES, compare, follow, guide, load, omissions


def compare_inputs():
    a, b = [pd.read_parquet(f / "bars.parquet").set_index(["date", "symbol"]).sort_index() for f in (OLD, OUT)]
    shared = a.index.intersection(b.index)
    pd.testing.assert_frame_equal(a.loc[shared], b.loc[shared])
    with np.load(OLD / "tape.npz") as left, np.load(OUT / "tape.npz") as right:
        names = set(left.files) & set(right.files)
        for name in names:
            np.testing.assert_array_equal(left[name], right[name])
    print("Cours communs", len(shared), len(names))
    return len(shared), len(names)


def purchases(folder, arm="B29"):
    x = pd.read_csv(folder / "orders.csv")
    f = x[(x.bp == 8) & (x.arm == arm)]
    entries = f[f.reason == "OPEN"][["day", "symbol", "qty", "price"]].rename(columns={"day": "entry"})
    exits = f[f.pnl.notna()][["entry", "symbol", "pnl", "net_return", "day"]]
    return entries.merge(exits, how="left", on=["entry", "symbol"], validate="1:1").set_index(["entry", "symbol"])


def changes(before, after):
    p = before.join(after, how="outer", lsuffix="_before", rsuffix="_after")
    p["kind"] = np.select([p.qty_before.isna(), p.qty_after.isna()], ["added", "lost"], "common")
    return p


def slates():
    ranks = [pd.read_parquet(f / "ranks.parquet") for f in (OLD, OUT)]
    stats = []
    trajectory = []
    for arm, r in zip(["old", "new"], ranks, strict=True):
        if r.duplicated(["date", "symbol"]).any():
            raise ValueError("Duplicate scores")
        selection = r[r.selected].copy()
        pool = r.pivot(index="date", columns="symbol", values="long_probability")
        for n in (5, 20, 60):
            delta = pool.diff(n).where(pool.rolling(n + 1).count().eq(n + 1))
            idx = pd.MultiIndex.from_frame(selection[["date", "symbol"]])
            selection[f"change_{n}"] = delta.stack().reindex(idx).values
        cols = ["date", "symbol", "oracle_rank", "long_probability", "long_auc", "change_5", "change_20", "change_60"]
        trajectory.append(selection[cols].assign(arm=arm))
    for (date, a), (stamp, b) in zip(*(f.groupby("date") for f in ranks), strict=True):
        if date != stamp:
            raise ValueError("Dates")
        pool = [set(x[x.oracle_rank.le(179)].symbol) for x in (a, b)]
        candidates = [set(x[x.selected].symbol) for x in (a, b)]
        before, after = candidates
        stats.append(
            {
                "date": date,
                "common_top": len(pool[0] & pool[1]),
                "old": len(before),
                "new": len(after),
                "common": len(before & after),
                "lost": ",".join(sorted(before - after)),
                "added": ",".join(sorted(after - before)),
            }
        )
    pd.DataFrame(stats).to_csv(REPORT / "daily.csv", index=False)
    return pd.concat(trajectory, ignore_index=True)


def outcomes(selections):
    from modelFactory.oracle.build_labels import nyse_sessions
    from modelFactory.oracle.security_continuity import load_security_discontinuities
    from modelFactory.oracle_path.directional import Settings, labels

    cal = nyse_sessions(e49.SIGNAL, str(e49.END))
    breaks = load_security_discontinuities()
    rows = []
    for r, names in (
        (e49.ROOT, set(selections.symbol) - e49.REMOVED),
        (e49.ROOT.parents[1] / PREVIOUS / "oracle_path", set(selections.symbol) & e49.REMOVED),
    ):
        if not names:
            continue
        for path in r.glob("chunks/*/bars.parquet"):
            if not names.intersection(json.loads(path.with_name("done.json").read_bytes())["symbols"]):
                continue
            bars = pd.read_parquet(path)
            for s, g in bars[bars.symbol.isin(names)].groupby("symbol"):
                x = labels(g, cal, Settings(horizon_sessions=10), breaks.get(s, ()), include_net=True)
                rows.append(x[["date", "available", "net"]].assign(symbol=s))
    data = selections.merge(pd.concat(rows), on=["date", "symbol"], how="left", validate="m:1")
    data.to_csv(REPORT / "signals.csv", index=False)
    print(data.dropna(subset=["net"]).groupby("arm").net.agg(["size", "mean", lambda x: x.gt(0).mean()]))


def main():
    checks = json.loads((OLD / "checks.json").read_bytes())
    checks["bars"], checks["tapes"] = compare_inputs()
    old = load(OLD)
    compare(old, ["B29"], OLD)
    bridge = []
    for key in ("oracle", "ev"):
        sample = load(OUT, OLD / (key + ".parquet"))
        targets = guide(sample)
        for bp in FEES:
            summary, _, _ = follow(sample, targets, "B29", bp)
            bridge.append(dict(summary, arm=key))
    before = pd.read_csv(OLD / "accounts.csv").assign(arm="old")
    after = pd.read_csv(OUT / "accounts.csv").query("arm=='B29'").assign(arm="new")
    results = pd.concat([before, pd.DataFrame(bridge), after], ignore_index=True)
    results.to_csv(REPORT / "accounts.csv", index=False)
    print(results.round(4).to_string(index=False), flush=True)
    for name in ("monthly", "equity"):
        a, b = [pd.read_csv(f / (name + ".csv"), index_col=0)[["B29_8", "B29_18"]] for f in (OLD, OUT)]
        pd.testing.assert_index_equal(a.index, b.index)
        a.join(b, lsuffix="_old", rsuffix="_new").to_csv(REPORT / (name + ".csv"))
    changes(purchases(OLD), purchases(OUT)).to_csv(REPORT / "purchases.csv")
    outcomes(slates())
    prior = omissions(old).set_index("excluded").B29
    current = pd.read_csv(DOC / "omissions.csv", index_col="excluded").B29
    om = pd.concat([prior.rename("old"), current.rename("new")], axis=1)
    for arm in ("old", "new"):
        om[arm] = om[arm].fillna(results.loc[results.arm.eq(arm) & results.bp.eq(8), "end"].item())
    om["difference"] = om.new - om.old
    om.to_csv(REPORT / "omissions.csv")
    (REPORT / "checks.json").write_text(json.dumps(checks, indent=2) + "\n")


if __name__ == "__main__":
    main()
