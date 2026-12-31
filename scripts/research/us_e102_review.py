"""E102. Compare four-session paths and match contemporaneous one-vote controls."""

import json
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.us_e102_panel import DOC, KEY, base, e, old, prior

PAIRS = [
    ("steady", "new"),
    ("drop", "new"),
    ("drop", "no_drop"),
    ("drop_same", "new"),
    ("drop_switch", "new"),
    ("drop_same", "drop_switch"),
    ("drop_removed", "new"),
    ("repeat_same", "new"),
    ("repeat_switch", "new"),
]


def read(name):
    return prior.read(name, DOC)


def load_panel():
    x = read("signals")
    x = x.merge(read("prices"), on=KEY, how="left", validate="many_to_one")
    x = x.merge(read("fills")[["offset", *KEY, "qty"]], on=["offset", *KEY], how="left", validate="one_to_one")
    return x


def groups(x):
    drop = x.before.gt(1)
    return {
        "new": x.state.eq("new"),
        "steady": x.state.eq("steady"),
        "exact4321": x.path.eq("4-3-2-1"),
        "repeat": x.state.eq("repeat"),
        "revived": x.state.eq("revived"),
        "drop": drop,
        "no_drop": ~drop,
        "drop_same": x.state.eq("drop_same"),
        "drop_switch": x.state.eq("drop_switch"),
        "drop_first": drop & x.role.eq("first"),
        "drop_return": drop & x.role.eq("return"),
        "drop_removed": drop & x.reason.eq("removed"),
        "repeat_same": x.before.eq(1) & x.role.eq("same"),
        "repeat_switch": x.before.eq(1) & x.role.ne("same"),
        "steady_same": x.unchanged,
    }


def populations(x):
    roll = x.completed.lt(40)
    ranked = x["rank"].notna()
    return {
        "rolling": roll,
        "main": x.offset.eq(20),
        "disjoint": roll & x.offset.isin(old.STARTS[::40]),
        "ranked": roll & ranked,
        "alert": roll & ranked & x.widening,
        "bought": roll & x.qty.notna(),
        "main_alert": x.offset.eq(20) & ranked & x.widening,
    }


def unique_rows(x, member):
    """One return per date and symbol in a group, regardless of launch count."""
    z = x.loc[member].drop_duplicates(KEY).copy()
    conflict = x.loc[~member, KEY].drop_duplicates().assign(ambiguous=True)
    z = z.merge(conflict, on=KEY, how="left", validate="one_to_one")
    z["ambiguous"] = z.ambiguous.notna()
    return z


def stats(z):
    v = z.ret.dropna()
    return {
        "n": len(v),
        "positive": int(v.gt(0).sum()),
        "win_rate": v.gt(0).mean(),
        "mean": v.mean(),
        "median": v.median(),
        "excess": z.excess.mean(),
        "days": z.loc[z.ret.notna(), "entry"].nunique(),
        "symbols": z.loc[z.ret.notna(), "symbol"].nunique(),
    }


def nonoverlap(z, calendar, h):
    keep = []
    last = {}
    for i, r in z.sort_values(["entry", "symbol"]).iterrows():
        if calendar[r.entry] >= last.get(r.symbol, -1):
            keep.append(i)
            last[r.symbol] = calendar[r.entry] + h
    return z.loc[keep]


def pair_rows(x, candidate, reference, adjacent=False, equal_before=False):
    keys = ["offset", "entry"]
    if equal_before:
        keys.append("before")
    cols = keys + ["symbol", "rank", "ret"]
    links = x.loc[candidate, cols].merge(x.loc[reference, cols], on=keys, suffixes=("", "_ref"))
    links = links[links.symbol != links.symbol_ref]
    if adjacent:
        links = links[(links["rank"] - links.rank_ref).abs() <= 1]
    links = links.drop_duplicates(["entry", "symbol", "symbol_ref"]).copy()
    links["gap"] = links.ret - links.ret_ref
    return links[["entry", "symbol", "symbol_ref", "gap"]]


def daily(links):
    return links.groupby(KEY).gap.mean().groupby("entry").mean()


def bootstrap(series, dates):
    # Circular blocks retain neighbouring dates, including sessions with no eligible pair.
    s = series.reindex(dates).to_numpy()
    if series.size < 10:
        return np.nan, np.nan
    rng = np.random.default_rng(102)
    starts = rng.integers(len(s), size=(5000, (len(s) + 9) // 10))
    idx = (starts[:, :, None] + np.arange(10)) % len(s)
    sample = s[idx.reshape(len(idx), -1)[:, : len(s)]]
    valid = np.isfinite(sample).any(axis=1)
    return np.quantile(np.nanmean(sample[valid], axis=1), [0.025, 0.975])


def matched(x, scope, h, dates):
    masks = groups(x)
    results = []
    details = []
    for a, b in PAIRS:
        links = pair_rows(x, masks[a], masks[b], scope in ("ranked", "alert"), (a, b) == ("drop_same", "drop_switch"))
        if links.empty:
            continue
        d = daily(links)
        low, high = bootstrap(d, dates)
        meta = {"scope": scope, "horizon": h, "group": a, "ref": b}
        results.append(
            {
                **meta,
                "titles": len(links[KEY].drop_duplicates()),
                "pairs": len(links),
                "dates": len(d),
                "wins": int((d > 0).sum()),
                "mean": d.mean(),
                "median": d.median(),
                "low": low,
                "high": high,
            }
        )
        details.append(links.assign(**meta))
    return results, details


def analyze(x, dates):
    calendar = {day: i for i, day in enumerate(dates)}
    records, checks, comparisons, details = [], [], [], []
    for scope, mask in populations(x).items():
        sub = x[mask]
        length = 178 if scope.startswith("main") else 40
        raw = groups(sub)
        for h in base.HORIZONS:
            y = sub[sub.completed + h <= length].copy()
            y["ret"] = y[f"r{h}"]
            y["excess"] = y[f"excess{h}"]
            if y[f"flag{h}"].isna().any() or not y.ret.notna().eq(y[f"flag{h}"].eq("ok")).all():
                raise ValueError("Missing or invalid horizon")
            for name, member in groups(y).items():
                z = unique_rows(y, member)
                item = {"scope": scope, "horizon": h, "group": name}
                records.append(
                    {
                        **item,
                        "rows": int(raw[name].sum()),
                        "complete": int(member.sum()),
                        "rejected": int(z.ret.isna().sum()),
                        "conflicts": int((z.ambiguous & z.ret.notna()).sum()),
                        **stats(z),
                    }
                )
                if scope != "rolling" or h != 5:
                    continue
                valid = z.dropna(subset=["ret"])
                if valid.empty:
                    continue
                totals = valid.groupby("symbol").ret.agg(["sum", "size"])
                denom = len(valid) - totals["size"]
                removed = (valid.ret.sum() - totals["sum"]) / denom.replace(0, np.nan)
                for mode, group in [
                    ("unambiguous", valid[~valid.ambiguous]),
                    ("nonoverlap", nonoverlap(valid, calendar, h)),
                ]:
                    checks.append(
                        {
                            **item,
                            "mode": mode,
                            **stats(group),
                            "omit_min": removed.min(),
                            "omit_max": removed.max(),
                            "most_common": totals["size"].idxmax(),
                            "most_count": totals["size"].max(),
                        }
                    )
            if scope in ("rolling", "ranked", "main", "alert", "disjoint"):
                scores, links = matched(y.dropna(subset=["ret"]), scope, h, dates)
                comparisons.extend(scores)
                details.extend(links)
    return {
        "summary": pd.DataFrame(records),
        "sensitivity": pd.DataFrame(checks),
        "matched": pd.DataFrame(comparisons),
        "pairs": pd.concat(details, ignore_index=True),
    }


def main():
    report = json.loads((DOC / "panel.json").read_bytes())
    for name, value in report["sha256"].items():
        if e.digest(Path(name)) != value:
            raise ValueError(name)
    x = load_panel()
    dates = prior.read("signals").query("offset==20 and bp==8").entry.tolist()
    outputs = analyze(x, dates)
    for name, table in outputs.items():
        path = DOC / f"{name}.csv"
        table.to_csv(path, index=False)
        report["sha256"][path.as_posix()] = e.digest(path)
    for path in [DOC / "panel.json", Path("scripts/research/us_e102_review.py")]:
        report["sha256"][path.as_posix()] = e.digest(path)
    (DOC / "review.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(outputs["summary"].query('scope=="rolling" and horizon==5').round(5).to_string(index=False))


if __name__ == "__main__":
    main()
