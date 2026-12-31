"""Audit timing and cash conservation. Contrast executable sleeves to a return index."""

import json
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.us_e76_chart import draw
from scripts.research.us_e76_replay import DOC, FILES, HORIZONS, OUT, cap, e75, inputs, target

KEY = ["bp", "period", "offset"]
ID = [*KEY, "arm", "month"]


def gather(name):
    x = pd.concat([pd.read_csv(OUT / f"{bp}_{name}.csv") for bp in (8, 18)], ignore_index=True)
    x.to_csv(DOC / f"{name}.csv", index=False)
    return x


def audit(accounts, daily, orders):
    if len(accounts) != 242 or accounts.duplicated(ID).any() or daily.duplicated(ID + ["date"]).any():
        raise ValueError("Missing or repeated replay")
    if (
        not (daily.signal < daily.date).all()
        or not (orders.date == orders.day).all()
        or not (orders.signal < orders.day).all()
    ):
        raise ValueError("Signal timing")
    if not daily.positions.between(0, 10).all() or not daily.actual.between(0, 1).all():
        raise ValueError("Capacity or transfer")
    if not orders.qty.gt(0).all() or not orders.qty.mod(1).eq(0).all():
        raise ValueError("Share quantity")
    np.testing.assert_allclose(daily.c5_end + daily.b5_end, daily.nav, rtol=0, atol=1e-6)
    np.testing.assert_allclose(daily.actual, daily.before + daily.moved / daily.prior, atol=1e-10)
    if ((daily.actual - daily.goal).abs() > (daily.before - daily.goal).abs() + 1e-10).any():
        raise ValueError("Wrong direction")
    fees = (orders.qty * orders.price * orders.bp / 10000).groupby([orders[c] for c in ID + ["date"]]).sum()
    index = daily.set_index(ID + ["date"])
    if not fees.index.isin(index.index).all():
        raise ValueError("Unexpected order")
    np.testing.assert_allclose(index.fees, fees.reindex(index.index, fill_value=0.0), atol=1e-7, rtol=0)
    paths = {k: g.set_index("date") for k, g in daily.groupby(ID)}
    expected = accounts[accounts.period != "ongoing"].set_index(ID)
    if set(expected.index) != set(paths):
        raise ValueError("Missing daily records")
    for key, g in paths.items():
        row = expected.loc[key]
        if len(g) != row.sessions or not g.index.is_monotonic_increasing:
            raise ValueError("Calendar drift")
        np.testing.assert_allclose(g.prior, [row.initial, *g.nav.iloc[:-1]], atol=1e-6, rtol=0)
        np.testing.assert_allclose([row.end, row.fees], [g.nav.iloc[-1], g.fees.sum()])
        if key[1] == "fork":
            source = paths[key[0], "whole", 0, "A", "all"].iloc[114:]
            np.testing.assert_allclose(g.prior.iloc[0], source.prior.iloc[0])
            np.testing.assert_allclose(g.before.iloc[0], source.before.iloc[0])
            if key[3] == "A":
                np.testing.assert_allclose(g.nav, source.nav)
            elif key[4] != "all":
                normal = paths[(*key[:4], "all")]
                before = g.index.str[:7] < key[4]
                np.testing.assert_allclose(g.nav[before], normal.nav[before])
    return paths


def ideal(paths):
    rows = []
    for key, g in paths.items():
        bp, period, offset, arm, month = key
        if arm not in ("A", "B", "C"):
            continue
        src = (bp, "whole", 0) if period == "fork" else key[:3]
        c, b = (paths[(*src, k, "all")] for k in ("C5", "B5"))
        if not c.index.equals(b.index) or not g.index.equals(c.index[-len(g) :]):
            raise ValueError("Unaligned controls")
        edges = {}
        for n in HORIZONS:
            # At the opening, prior is yesterday's close. No observation from today's return.
            v = c.prior / c.prior.shift(n) - b.prior / b.prior.shift(n)
            edges[n] = v.loc[g.index].tolist()
            np.testing.assert_allclose(g[f"edge{n}"], edges[n], atol=1e-12, rtol=0, equal_nan=True)
        last = 0.5
        weights = []
        for i, day in enumerate(g.index):
            last = target(
                "A" if day[:7] == month else arm, last, {n: None if pd.isna(v[i]) else v[i] for n, v in edges.items()}
            )
            weights.append(last)
        np.testing.assert_allclose(g.goal, weights, atol=1e-10, rtol=0)
        rc = (c.nav / c.prior - 1).loc[g.index]
        rb = (b.nav / b.prior - 1).loc[g.index]
        net = rc * g.goal + rb * (1 - g.goal)
        close = g.prior.iloc[0] * (1 + net).cumprod()
        lead = (rc - rb) * (g.goal - 0.5)
        rows.append(
            dict(
                **dict(zip(ID, key, strict=True)),
                ideal=close.iloc[-1],
                real=g.nav.iloc[-1],
                correlation=rc.corr(rb),
                tilted=int((lead.abs() > 1e-12).sum()),
                right=int((lead > 1e-12).sum()),
            )
        )
    df = pd.DataFrame(rows)
    baseline = df[df.arm == "A"].set_index(KEY)
    return df.join(baseline[["ideal", "real"]].add_suffix("_a"), on=KEY, validate="m:1").assign(
        ideal_delta=lambda x: x.ideal - x.ideal_a, real_delta=lambda x: x.real - x.real_a
    )


def evaluate(accounts):
    base = accounts[(accounts.arm == "A") & (accounts.month == "all")].set_index(KEY)
    comp = accounts.join(base[["initial", "end", "ret", "dd"]].add_suffix("_a"), on=KEY, validate="m:1")
    comp["gain"] = comp.end - comp.end_a
    comp.loc[~np.isclose(comp.initial, comp.initial_a, atol=1e-6, rtol=0), "gain"] = np.nan
    comp["return_points"] = 100 * (comp.ret - comp.ret_a)
    comp["dd_points"] = 100 * (comp.dd - comp.dd_a)
    stats = []
    for (bp, arm), r in comp[comp.arm.isin(["B", "C"])].groupby(["bp", "arm"]):
        normal = r[r.month == "all"]
        fork = normal[normal.period == "fork"].iloc[0]
        fresh = normal[normal.period == "fresh"].iloc[0]
        windows = normal[normal.period == "window"]
        months = r[r.month != "all"]
        if len(windows) != 15 or len(months) != 5:
            raise ValueError("Incomplete robustness grid")
        wins = int(windows.gain.gt(1e-8).sum())
        passed = (
            min(fork.gain, fresh.gain, months.gain.min()) > 1e-8
            and min(fork.dd_points, fresh.dd_points) >= -1 - 1e-8
            and wins >= 8
        )
        stats.append(
            {
                "arm": arm,
                "bp": bp,
                "fork": fork.gain,
                "dd_fork": fork.dd_points,
                "fresh": fresh.gain,
                "dd_fresh": fresh.dd_points,
                "wins": wins,
                "median": windows.gain.median(),
                "suspensions": int(months.gain.gt(1e-8).sum()),
                "min_gain": months.gain.min(),
                "passed": passed,
            }
        )
    result = pd.DataFrame(stats)
    result["eligible"] = result.groupby("arm").passed.transform("all")
    return comp, result


def attribution(orders, comparison):
    """Accounting contributions by opening day. Never feed these back into the rules."""
    closed = orders[(orders.period == "fork") & (orders.month == "all") & orders.pnl.notna()]
    fields = ["bp", "entry", "sleeve", "symbol"]
    table = closed.pivot(index=fields, columns="arm", values="pnl").fillna(0.0)
    for arm in ("B", "C"):
        table[f"{arm}_minus_A"] = table[arm] - table.A
    table.to_csv(DOC / "closed_lots.csv")
    cohorts = table.groupby(["bp", "entry"]).sum()
    cohorts.to_csv(DOC / "cohorts.csv")
    selected = comparison[(comparison.period == "fork") & (comparison.month == "all")]
    for bp, group in selected.groupby("bp"):
        gains = group.set_index("arm").gain
        out = cohorts.loc[bp].sum()
        for arm in ("B", "C"):
            print(
                bp,
                arm,
                "closed difference",
                round(out[f"{arm}_minus_A"], 2),
                "residual",
                round(gains[arm] - out[f"{arm}_minus_A"], 2),
            )


def main():
    if inputs() != json.loads((OUT / "inputs.json").read_bytes()):
        raise ValueError("Changed inputs")
    data = {name: gather(name) for name in FILES}
    paths = audit(**data)
    diagnostics = ideal(paths)
    comparison, summary = evaluate(data["accounts"])
    attribution(data["orders"], comparison)
    for name, df in (("comparisons", comparison), ("summary", summary), ("diagnostic", diagnostics)):
        df.to_csv(DOC / f"{name}.csv", index=False)
    draw(data["daily"], DOC / "e76.png")
    parent = json.loads((e75.DOC / "manifest.json").read_bytes())
    files = [
        *(Path(k) for k in parent["sha256"]),
        e75.DOC / "manifest.json",
        OUT / "inputs.json",
        *OUT.glob("*.csv"),
        *Path("scripts/research").glob("us_e76_*.py"),
        Path("tests/test_us_e76_combinaison.py"),
        *DOC.glob("*.md"),
        *DOC.glob("*.png"),
        *DOC.glob("*.csv"),
    ]
    counts = {name: len(df) for name, df in data.items()}
    counts["paths"] = len(paths)
    counts["eligible"] = summary.loc[summary.eligible, "arm"].unique().tolist()
    manifest = {
        "batch": parent["batch"],
        "checks": counts,
        "sha256": {f.as_posix(): cap.source.digest(f) for f in files},
    }
    (DOC / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(counts)


if __name__ == "__main__":
    main()
