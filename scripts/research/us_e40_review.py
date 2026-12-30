"""Evaluate the frozen rules at signal level, on matched pairs and in the actual replay."""

import json
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.us_e7_report import bootstrap
from scripts.research.us_e40_degradation import A39, ARMS, DOC, IDS, LABELS, OUT, REF, digest
from scripts.research.us_e40_replay import ALL, HIGH, LOW, masks, verify


def matches(p, arm):
    """Match within decision date using scores only. Controls can be reused."""
    known, skipped = masks(p, arm)
    groups = p[known & ~skipped].sort_values("symbol").groupby("date")
    pairs = []
    for day, left in p[skipped].groupby("date"):
        if day not in groups.groups:
            continue
        right = groups.get_group(day)
        distance = np.abs(left.current.to_numpy()[:, None] - right.current.to_numpy())
        best = distance.argmin(axis=1)
        for i, j in enumerate(best):
            if distance[i, j] <= 0.02 + 1e-12:
                pairs.append((left.index[i], right.index[j]))
    return pairs


def baskets(p):
    groups = p.groupby("date").net
    valid = groups.transform("count").eq(groups.transform("size"))
    rows = []
    pairs = []
    for arm in ALL[1:]:
        known, skip = masks(p, arm)
        blocked = p[valid & skip]
        allowed = p[valid & known & ~skip]
        net = p.net[valid]
        cash = net.mask(skip, 0).groupby(p.date).mean()
        raw = net.groupby(p.date).mean()
        rows.append(
            [
                arm,
                known.sum(),
                len(raw),
                len(net),
                len(blocked),
                blocked.net.mean(),
                allowed.net.mean(),
                blocked.net.ge(0.15).sum(),
                net.ge(0.15).sum(),
                raw.mean(),
                cash.mean(),
            ]
        )
        if arm in ARMS or arm in ("day", "low10"):
            for i, j in matches(p, arm):
                if valid[i]:
                    pairs.append(
                        [
                            arm,
                            p.at[i, "date"],
                            p.at[i, "symbol"],
                            p.at[j, "symbol"],
                            p.at[i, "current"],
                            p.at[j, "current"],
                            p.at[i, "net"],
                            p.at[j, "net"],
                            p.at[j, "net"] - p.at[i, "net"],
                        ]
                    )
    pd.DataFrame(
        rows,
        columns=[
            "arm",
            "known",
            "days",
            "valid",
            "blocked",
            "net_blocked",
            "net_kept",
            "big_blocked",
            "big_total",
            "raw",
            "cash",
        ],
    ).to_csv(DOC / "baskets.csv", index=False)
    pd.DataFrame(
        pairs, columns=["arm", "date", "blocked", "control", "score", "control_score", "net", "control_net", "gap"]
    ).to_csv(DOC / "pairs.csv", index=False)


def overlap(events, results):
    rows = []
    for bp in (8, 18):
        for arm in ALL:
            g = events[events.arm.eq(arm) & events.bp.eq(bp)]
            buys = g[g.reason.eq("OPEN")][["day", "symbol", "qty", "price"]].rename(columns={"day": "entry"})
            sales = g[g.pnl.notna()][["entry", "symbol", "pnl"]]
            t = buys.merge(sales, on=["entry", "symbol"], how="left", validate="1:1").set_index(["entry", "symbol"])
            big = t.index[t.pnl.ge(0.15 * t.qty * t.price)]
            r = results.loc[(arm, bp)]
            if (len(big), len(t), t.pnl.count()) != (r.large, r.buys, r.closed):
                raise ValueError(f"Unreconciled orders {arm} {bp}")
            if arm == "B29":
                base, winners = t.index, big
            rows.append([arm, bp, t.index.isin(base).sum(), len(big), big.isin(winners).sum(), len(winners)])
    return pd.DataFrame(rows, columns=["arm", "bp", "same", "large", "kept", "original"]).set_index(["arm", "bp"])


def main():
    verify()
    if digest(LABELS) != json.loads((A39 / "protocol.json").read_bytes())["hashes"][LABELS.as_posix()]:
        raise ValueError("Different outcome sample")
    nav = pd.read_csv(OUT / "equity.csv", index_col=0, parse_dates=True)
    ref = pd.read_csv(REF, index_col=0, parse_dates=True)
    pd.testing.assert_frame_equal(nav[["B29_8", "B29_18"]], ref[["B29_8", "B29_18"]], atol=1e-6, rtol=0)
    p = pd.read_csv(DOC / "choices.csv", parse_dates=["date"], float_precision="round_trip")
    labels = pd.read_parquet(LABELS, columns=[*IDS, "net", "available"])
    p = p.merge(labels, on=IDS, how="left", validate="1:1", indicator=True)
    valid = p.net.notna()
    if not p._merge.eq("both").all() or not np.array_equal(
        nav.index.get_indexer(p.date[valid]) + 11, nav.index.get_indexer(p.available[valid])
    ):
        raise ValueError("J+11 alignment")
    baskets(p)
    results = pd.read_csv(DOC / "portfolios.csv", index_col=["arm", "bp"])
    matched = overlap(pd.read_csv(OUT / "orders.csv"), results)
    matched.to_csv(DOC / "overlap.csv")
    direct = pd.read_csv(DOC / "direct.csv")
    for (arm, bp), r in results.iterrows():
        c = nav[f"{arm}_{bp}"]
        np.testing.assert_allclose(
            [r.initial, r.end, r.close_dd, r.stress],
            [c.iloc[0], c.iloc[-1], (c / c.cummax() - 1).min(), c[LOW] / c[HIGH] - 1],
        )
        if arm != "B29" and (r.blocked != p[arm].sum() or r.direct != direct.loc[direct.arm.eq(arm), "changed"].sum()):
            raise ValueError("Veto audit")
    ret = nav.pct_change(fill_method=None).iloc[1:]
    annual = (ret + 1).groupby(ret.index.year).prod() - 1
    annual.to_csv(DOC / "annual.csv", index_label="year")
    samples = []
    for bp in (8, 18):
        gap = pd.DataFrame({a: ret[f"{a}_{bp}"] - ret[f"B29_{bp}"] for a in ARMS})
        samples.extend(bootstrap(gap, block).assign(bp=bp) for block in (10, 20, 40))
    tests = pd.concat(samples, ignore_index=True)
    tests.to_csv(DOC / "tests.csv", index=False)
    rules = {}
    for arm in ARMS:
        m = matched.loc[(arm, 8)]
        criteria = {
            "statistics": bool(tests.query("bp==8 and block==20 and arm==@arm").passed.item()),
            "years": bool((annual[f"{arm}_8"] > annual.B29_8 + 1e-12).sum() >= 3),
            "large": bool(m.kept >= 0.9 * m.original),
            "winter": bool(results.loc[(arm, 8), "same_start"] > results.loc[("B29", 8), "same_start"]),
        }
        for bp in (8, 18):
            r, b = results.loc[(arm, bp)], results.loc[("B29", bp)]
            criteria[f"capital_{bp}"] = bool(r.end > b.end)
            criteria[f"risk_{bp}"] = bool(r.intraday_dd >= b.intraday_dd)
        rules[arm] = criteria
    files = [
        *sorted(Path("scripts/research").glob("us_e40_*.py")),
        Path("tests/test_us_e40_degradation.py"),
        *sorted(DOC.glob("*.csv")),
        DOC / "protocole.md",
        DOC / "diagnostic.md",
        DOC / "e40.png",
        *sorted(OUT.glob("*.*")),
    ]
    report = {
        "criteria": rules,
        "eligible": {a: all(v.values()) for a, v in rules.items()},
        "hashes": {f.as_posix(): digest(f) for f in files if f.is_file()},
    }
    (DOC / "manifest.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(report["eligible"])


if __name__ == "__main__":
    main()
