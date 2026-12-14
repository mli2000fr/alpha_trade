"""P4. Frozen P1-A and P2 pilots. Independent shadow cohorts, no broker or SQL."""

import json
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd

from scripts.research import us_p2_joint_20261213_replay as runner

OUT = Path("artifacts/research/us_p4_signal_decay/20261214-v1")
BASE = runner.OUT / "uncalibrated-order"
HASHES = {
    "original": "8dfb1cab625456664c754e1d05721e3b49986f0a2ea8b12584fd6bc863c1f18f",
    "ranked": "6e8460117c9cac028e3a5f0e70b62e835ad7ac9256326c85c82eb4392f7321fc",
    "signals": "bacf87aef77dae747650225a50833dc20b4072bda18837406fb0c4b9067a735e",
    "diagnostic": "8bf00e0f8e9c66f6a02b2203a50c7c7c37b07519aea0b64cace9abe9296ffbab",
    "results": "94a8fc02710540c306dda2ed270eb8a6d408b7b38d754f21fa0531cf4b713dec",
}
PLAN = {
    "profiles": ["P1A", "P2"],
    "primary": "joint",
    "sizes": [4000, 2000, 6000, 8000, 10000],
    "bps": [8, 18],
    "interval": ["2021-01-04", "2026-10-01"],
    "target": "improve intraday DD, retain >=90% of net gains at 4000, both fees, >=4/5 sizes",
    "action": "half new mirror weights only, restore immediately on clearance; frozen pilot, no refills",
    "cohorts": "all B candidates; equal days, no signal on empty days, calendar aligned. Signal for entry t uses data through t-1.",
    "early": "2-session SL rate (20 vs preceding 126, +5 pp), lag 2",
    "loss": "last 20 completed daily mean net SL5/open11 outcomes below zero, lag 11, fixed 8 bp per side",
    "joint": "early AND loss",
    "rank": "60-session mean top half minus bottom half by B (P1A) or P2 score (P2) below 0, lag 11, omit ties at median",
    "stock": "same symbol last seen in B within five sessions, B score lower AND Oracle rank worse",
    "fixed90": "constant 90% sizing control",
    "qualification": "at least half of days populated per window and full calendar elapsed, otherwise no reduction",
    "inputs": HASHES,
}
RULES = ("base", "joint", "early", "loss", "rank", "stock", "fixed90")


def read(name):
    p = BASE / (name + (".csv" if name == "results" else ".parquet"))
    assert runner.p1.digest(p) == HASHES[name]
    return pd.read_csv(p) if name == "results" else pd.read_parquet(p)


def cohorts(m):
    # Evaluate every signal, including rejected purchases. Early labels never
    # require the 11th open, nor the existence of tape beyond the second day.
    f = read("signals")
    idx = {d[0]: j for j, d in enumerate(m.days)}
    f["session"] = f.day.map(idx)
    keys = ["day", "symbol"]
    assert not f.duplicated(keys).any() and len(f) == 10492
    out = []
    for r in f.itertuples():
        t, s = r.session, r.symbol
        assert t == 0 or r.date.date() == m.days[t - 1][0]
        entry = m.days[t][8][s]
        stop = round(entry * 0.95, 2)
        assert np.isfinite(entry) and entry > 0
        early = net = np.nan
        dividends = 0.0
        for age in range(min(11, len(m.days) - t)):
            row = m.days[t + age]
            a = row[4][s][1]
            if age:
                dividends += sum(x.amount_per_share for x in row[9] if x.symbol == s)
            if age == 10:
                price = a[0, 0]
            else:
                if not np.isfinite(a).all():
                    break
                hits = np.flatnonzero(a[:, 1] <= stop)
                if not hits.size:
                    if age == 1:
                        early = 0.0
                    continue
                price = min(stop, a[hits[0], 0])
                if age < 2:
                    early = 1.0
            net = (price * (1 - 0.0008) + dividends - entry * 1.0008) / entry
            break
        out.append((early if t + 1 < len(m.days) else np.nan, net if t + 10 < len(m.days) else np.nan))
    f[["stop2", "ret"]] = out
    check = f.merge(read("diagnostic")[keys + ["net", "y_early"]], on=keys, validate="1:1")
    assert len(check) == 10348
    np.testing.assert_allclose(check.ret, check.net, atol=1.0e-12, rtol=0)
    np.testing.assert_array_equal(check.stop2, check.y_early)
    return f.sort_values(["session", "symbol"]).reset_index(drop=True)


def mean_window(x, n):
    result = x.rolling(n, min_periods=n // 2).mean()
    result.iloc[: n - 1] = np.nan
    return result


def alarms(f, n):
    # The index is the session of intended PURCHASE, including dates with zero candidates.
    daily = f.groupby("session")[["stop2", "ret"]].mean().reindex(range(n))
    w = pd.DataFrame(index=daily.index)
    w["fast"] = mean_window(daily.stop2, 20).shift(2)
    w["past"] = mean_window(daily.stop2, 126).shift(22)
    w["mature"] = mean_window(daily.ret, 20).shift(11)
    w["early"] = w.fast.ge(w.past + 0.05)
    w["loss"] = w.mature.lt(0)
    w["joint"] = w.early & w.loss
    for name, col in [("P1A", "B"), ("P2", "score")]:
        med = f.groupby("session")[col].transform("median")

        def group(mask):
            return f.loc[mask].groupby("session").ret.mean().reindex(range(n))

        spread = group(f[col] > med) - group(f[col] < med)
        w[name + "_spread"] = mean_window(spread, 60).shift(11)
        w[name + "_rank"] = w[name + "_spread"].lt(0)
    prev = f.groupby("symbol")[["session", "B", "oracle_rank"]].shift(1)
    fade = (f.session - prev.session).between(1, 5) & f.B.lt(prev.B) & f.oracle_rank.gt(prev.oracle_rank)
    return w, fade


def study():
    OUT.mkdir(exist_ok=True, parents=True)
    plan = OUT / "plan.json"
    if plan.exists():
        assert json.loads(plan.read_text()) == PLAN
    else:
        plan.write_text(json.dumps(PLAN, indent=2))
    m = runner.load_market()
    days = pd.to_datetime([d[0] for d in m.days])
    f = cohorts(m)
    w, fade = alarms(f, len(days))
    w["date"] = days
    w.to_csv(OUT / "alerts.csv", index=False)
    f["stock"] = fade
    f.to_parquet(OUT / "cohorts.parquet", index=False)
    reference = read("results")
    summary = []
    curves = pd.DataFrame(index=days)
    annual = []
    for profile in PLAN["profiles"]:
        is_p2 = profile == "P2"
        g = read("ranked" if is_p2 else "original")
        targets = runner.guide(m, g, is_p2)
        assert all(days[t] == d for t, d in zip(g.session, g.day, strict=True))
        flags = w[["joint", "loss", "early", profile + "_rank"]].rename(columns={profile + "_rank": "rank"})
        mapped = g.merge(f[["session", "symbol", "stock"]], on=["session", "symbol"], validate="1:1")
        assert len(mapped) == len(g)
        for rule in RULES:
            if rule == "stock":
                affected = mapped.stock
            elif rule in flags:
                affected = mapped.session.map(flags[rule])
            else:
                affected = pd.Series(False, index=mapped.index)
            half = set(zip(mapped.loc[affected, "session"], mapped.loc[affected, "symbol"], strict=True))
            guide = [
                {s: wt * (0.9 if rule == "fixed90" else 0.5 if (j, s) in half else 1.0) for s, wt in basket.items()}
                for j, basket in enumerate(targets)
            ]
            for bp in PLAN["bps"]:
                with patch.object(runner.st, "FEE", bp / 10000):
                    for k in PLAN["sizes"]:
                        v, tr, bu, curve, daily, _ = runner.st.simulate(m, "T3", k, "mirror5", guide)
                        assert len(bu) + v["misses"] == len(g) and daily.held.max() <= 5
                        ref = reference.loc[
                            (reference.rule == ("both" if is_p2 else "baseline"))
                            & reference.initial.eq(k)
                            & reference.fee_bp.eq(bp)
                        ].iloc[0]
                        if rule == "base":
                            for c in ["final", "dd_pct", "n", "win_pct", "exposure_pct", "fees"]:
                                assert abs(v[c] - ref[c]) < 1.0e-6, (c, v[c], ref[c])
                        v.update(
                            profile=profile,
                            rule=rule,
                            fee_bp=bp,
                            halved=len(half),
                            delta_dd=v["dd_pct"] - ref.dd_pct,
                            delta_ret=v["return_pct"] - ref.return_pct,
                            pass_pair=(v["dd_pct"] > ref.dd_pct + 1.0e-8 and v["return_pct"] >= 0.9 * ref.return_pct),
                        )
                        summary.append(v)
                        if bp == 8 and k == 4000:
                            name = profile + "_" + rule
                            curves[name] = daily.equity.values
                            tr.to_parquet(OUT / (name + ".parquet"), index=False)
                            peak = curve.equity.cummax().clip(lower=k)
                            bottom = (curve.equity / peak).idxmin()
                            v["dd_bottom"] = str(curve.timestamp.iloc[bottom])
                            v["dd_peak"] = str(curve.timestamp.iloc[curve.equity.iloc[: bottom + 1].idxmax()])
                            last = k
                            for year, year_curve in curve.groupby(curve.timestamp.dt.year):
                                eq = year_curve.equity
                                annual.append(
                                    {
                                        "profile": profile,
                                        "rule": rule,
                                        "year": year,
                                        "ret": 100 * (eq.iloc[-1] / last - 1),
                                        "dd": 100 * (eq / eq.cummax().clip(lower=last) - 1).min(),
                                    }
                                )
                                last = eq.iloc[-1]
                            print(name, round(v["return_pct"], 2), round(v["dd_pct"], 2), len(half), flush=True)
            pd.DataFrame(summary).to_csv(OUT / "results.csv", index=False)
            curves.to_csv(OUT / "curves.csv", index_label="date")
            pd.DataFrame(annual).to_csv(OUT / "annual.csv", index=False)
    assert len(summary) == 140
    print("Verified 20 references, 120 variants", flush=True)


if __name__ == "__main__":
    study()
