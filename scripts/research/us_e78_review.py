"""E78. Ranking, reliability, causal alerts and date-block uncertainty."""

import json
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.us_e78_chart import draw
from scripts.research.us_e78_panel import DOC, MODELS, OUT, history, inputs, old

HORIZONS = (5, 10, 20, 40, 60)


def contrast(a, b=None, block=40, repeats=2000):
    """Circular resampling of the same session indices including missing dates."""
    a = np.asarray(a, dtype=float)
    b = np.zeros_like(a) if b is None else np.asarray(b, dtype=float)
    if a.shape != b.shape:
        raise ValueError("Unpaired dates")
    if not np.isfinite(a).any() or not np.isfinite(b).any():
        return np.nan, np.nan, np.nan
    rng = np.random.default_rng(78029)
    n = len(a)
    starts = rng.integers(n, size=(repeats, (n + block - 1) // block))

    def sample(x):
        z = np.resize(x, n + block)

        def totals(v):
            c = np.r_[0, np.cumsum(v)]
            ends = np.minimum(block, n - block * np.arange(starts.shape[1]))
            return (c[starts + ends] - c[starts]).sum(axis=1)

        with np.errstate(invalid="ignore", divide="ignore"):
            return totals(np.nan_to_num(z)) / totals(np.isfinite(z))

    v = sample(a) - sample(b)
    return (np.nanmean(a) - np.nanmean(b), *np.nanquantile(v, [0.025, 0.975]))


def ranks(x):
    g = x.groupby("date")
    size = g.size()
    pos = g.cumcount()

    def complete(mask, col="net", n=10):
        part = x[mask].groupby("date")[col]
        return part.mean().where(part.count() == n).reindex(size.index)

    lead = pos.lt(10)
    bottom = g.cumcount(ascending=False).lt(10)
    sel = x[x.selected].groupby("date")
    z = pd.DataFrame(index=size.index)
    z["n"] = size
    z["top"] = complete(lead)
    z["bottom"] = complete(bottom)
    z["next"] = complete(pos.between(10, 19))
    z["spread"] = z.top - z.bottom
    z["raw_spread"] = complete(lead, "raw_net") - complete(bottom, "raw_net")
    z["near"] = z.top - z["next"]
    z["win_gap"] = complete(lead, "y") - complete(bottom, "y")
    z["selected"] = sel.size().reindex(size.index, fill_value=0)
    z["basket"] = sel.net.mean().where(sel.net.count() == sel.size())
    z["success"] = sel.y.mean().where(sel.y.count() == sel.size())
    z["score"] = sel.raw.mean().where(sel.y.count() == sel.size())
    z["bias"] = z.score - z.success
    y = x[x.net.notna()]
    u = y.groupby("date")[["raw", "net"]].rank()
    v = u - u.groupby(y.date).transform("mean")
    den = (v.pow(2).groupby(y.date).sum().prod(axis=1)) ** 0.5
    z["rho"] = (v.raw * v.net).groupby(y.date).sum().div(den.where(den > 0)).where(g.net.count() >= 0.9 * size)
    return z


def monitor(z):
    z = z.copy()
    z["last_signal"] = z.index.to_series().shift(11)
    for k in ("spread", "basket", "bias"):
        for n in HORIZONS:
            z[f"{k}{n}"] = z[k].shift(11).rolling(n, min_periods=n * 4 // 5).mean()
    trend = z[[f"spread{n}" for n in HORIZONS]]
    z["ready"] = trend.notna().all(axis=1)
    z["negative"] = trend.lt(0).sum(axis=1)
    z["alarm"] = (z.ready & z.negative.ge(3)).rolling(3).sum().eq(3)
    z["start"] = z.alarm & ~z.alarm.shift(fill_value=False)
    z["future"] = z.spread.rolling(10).mean().shift(-9)
    return z


def detect(z, tag):
    eligible = z.ready & z.future.notna()
    rows = []
    for n in (*HORIZONS, "alarm"):
        on = z.alarm if n == "alarm" else z[f"spread{n}"].lt(0)
        first = on & ~on.shift(fill_value=False)
        now = eligible & on
        later = eligible & first
        a = z.future.where(now)
        b = z.future.where(eligible & ~on)
        delta, lo, hi = contrast(a, b)
        rows.append(
            {
                "batch": tag,
                "rule": n,
                "total": int(eligible.sum()),
                "base": z.future[eligible].lt(0).mean(),
                "days": int(now.sum()),
                "hits": a.dropna().lt(0).mean(),
                "episodes": int(later.sum()),
                "inverted": int(z.future[later].lt(0).sum()),
                "precision": z.future[later].lt(0).mean(),
                "future_on": a.mean(),
                "future_off": b.mean(),
                "delta": delta,
                "lo": lo,
                "hi": hi,
                "passed": bool(n == "alarm" and later.sum() >= 10 and hi < 0),
            }
        )
    return rows


def summary(z, tag):
    rows = []
    for year, part in [("all", z), *z.groupby(z.index.year)]:
        diff, lo, hi = contrast(part.spread)
        near, nlo, nhi = contrast(part.near)
        rows.append(
            {
                "batch": tag,
                "year": year,
                "n": part.spread.count(),
                "top": part.top.mean(),
                "bottom": part.bottom.mean(),
                "spread": diff,
                "lo": lo,
                "hi": hi,
                "near": near,
                "near_lo": nlo,
                "near_hi": nhi,
                "rho": part.rho.mean(),
                "win_gap": part.win_gap.mean(),
                "raw_spread": part.raw_spread.mean(),
                "inversion": part.spread.dropna().lt(0).mean(),
                "basket": part.basket.mean(),
            }
        )
    return rows


def probabilities(x, tag, scope, dates):
    z = x[x.y.notna()].copy()
    z["error"] = (z.raw - z.y) ** 2
    for name in MODELS:
        z[name + "_err"] = (z[name] - z.y) ** 2
    err = [k + "_err" for k in MODELS]
    versions = (
        z.groupby(["symbol", "version"])
        .agg(n=("raw", "size"), score=("raw", "mean"), wins=("y", "mean"), **{k: (k, "mean") for k in err})
        .reset_index()
    )
    versions["enough"] = versions.n.ge(20)
    versions["batch"] = tag
    versions["scope"] = scope
    bins = (
        z.groupby("bin")
        .agg(
            n=("y", "size"),
            score=("raw", "mean"),
            observed=("y", "mean"),
            brier=("error", "mean"),
            corrected=("band", "mean"),
        )
        .reset_index()
    )
    bins["batch"] = tag
    bins["scope"] = scope
    totals = []
    scores = []
    for year, part in [("all", z), *z.groupby(z.date.dt.year)]:
        calendar = dates if year == "all" else dates[dates.year == year]
        daily = part.groupby("date")[err].mean().reindex(calendar)
        raw = x[x.raw_net.notna()] if year == "all" else x[x.raw_net.notna() & x.date.dt.year.eq(year)]
        totals.append(
            {
                "batch": tag,
                "scope": scope,
                "year": year,
                "n": len(part),
                "dates": part.date.nunique(),
                "score": part.raw.mean(),
                "observed": part.y.mean(),
                "bias": (part.raw - part.y).mean(),
                "net": part.net.mean(),
                "brier": part.error.mean(),
                "gain": 0.25 - part.error.mean(),
                "raw_n": len(raw),
                "raw_observed": raw.raw_net.gt(0).mean(),
                "raw_net": raw.raw_net.mean(),
                "median_self": part.self_n.median(),
                "median_peers": part.peer_n.median(),
                "cold": part.self_n.eq(0).mean(),
            }
        )
        for name in MODELS:
            gain = daily.raw_err - daily[name + "_err"]
            versus = daily.self_err - daily[name + "_err"]
            band = daily.band_err - daily[name + "_err"]
            lo, hi, slo, shi, blo, bhi = [np.nan] * 6
            if year == "all":
                _, lo, hi = contrast(gain)
                _, slo, shi = contrast(versus)
                _, blo, bhi = contrast(band)
            scores.append(
                {
                    "batch": tag,
                    "scope": scope,
                    "year": year,
                    "method": name,
                    "score": part[name].mean(),
                    "brier": daily[name + "_err"].mean(),
                    "gain": gain.mean(),
                    "lo": lo,
                    "hi": hi,
                    "vs_self": versus.mean(),
                    "self_lo": slo,
                    "self_hi": shi,
                    "vs_band": band.mean(),
                    "band_lo": blo,
                    "band_hi": bhi,
                }
            )
    return totals, scores, bins, versions


def verify(x, tag):
    if x.duplicated(["date", "symbol"]).any() or not x[list(MODELS)].apply(lambda col: col.between(0, 1).all()).all():
        raise ValueError("Invalid probabilities")
    by_day = x.set_index("t", drop=False).sort_index()
    for r in x.sample(120, random_state=78).itertuples():
        known = by_day.loc[r.t - 70 : r.t - 11]
        known = known[known.y.notna()]
        if not known.available.le(r.date).all():
            raise ValueError("Future observation")
        own = known[(known.symbol == r.symbol) & (known.version == r.version)]
        others = known[(known.symbol != r.symbol) & (known.bin == r.bin)]
        peers = others[others.tier == r.tier] if r.tier >= 0 else others
        if [len(own), len(others), len(peers)] != [r.self_n, r.band_n, r.peer_n]:
            raise ValueError(f"{tag}: peer counts")

        def update(s, prior=0):
            return ((s.y - s.raw).sum() + 20 * prior) / (20 + len(s))

        estimates = [update(own), update(others), update(peers), update(own, update(peers))]
        np.testing.assert_allclose(
            [r.self, r.band, r.peers, r.combined], np.clip(r.raw + np.array(estimates), 0, 1), rtol=0, atol=1e-10
        )


def reference_rate(x):
    """Same population, no score after inclusion. Exclude all versions of this ticker."""
    data = x.assign(universe=1, raw=0.0)
    n, y = history(data, ["universe"])
    own, hits = history(data, ["symbol"])
    return (y - hits + 10) / (n - own + 20)


def extra(x, tag, scope, dates):
    # Post-hoc diagnostic. Include the warm-up in the available history only.
    z = x.assign(rate=reference_rate(x))
    z = z[z.date.isin(dates) & z.y.notna()].copy()
    methods = ("raw", "self", "band", "peers", "combined", "rate", "pool_rate")
    err = z[list(methods)].sub(z.y, axis=0).pow(2)
    daily = err.groupby(z.date).mean().reindex(dates)
    by_version = err.groupby([z.symbol, z.version]).mean()
    by_version = by_version[z.groupby(["symbol", "version"]).size().ge(20)]
    rows = []
    for k in methods:
        diff, lo, hi = contrast(daily.rate - daily[k])
        retained = z[k].gt(0.5)
        rows.append(
            {
                "batch": tag,
                "scope": scope,
                "method": k,
                "n": len(z),
                "active_dates": z.date.nunique(),
                "above": int(retained.sum()),
                "empty": int(retained.groupby(z.date).sum().eq(0).sum()),
                "brier": daily[k].mean(),
                "gain_vs_rate": diff,
                "lo": lo,
                "hi": hi,
                "versions": len(by_version),
                "beats_self": int((by_version[k] < by_version["self"] - 1e-12).sum()),
                "beats_raw": int((by_version[k] < by_version.raw - 1e-12).sum()),
            }
        )
    return rows


def main():
    if inputs() != json.loads((OUT / "inputs.json").read_bytes()):
        raise ValueError("Input drift")
    tables = {
        k: [] for k in ("calibration", "methods", "ranges", "versions", "ranking", "daily", "detection", "excluded")
    }
    checks = []
    payoff = []
    tails = []
    for tag in ("B29", "E49"):
        x = pd.read_parquet(OUT / f"{tag}.parquet")
        verify(x, tag)
        daily = ranks(x)
        if tag == "B29":
            old_values = pd.read_csv(old.COHORTS, parse_dates=["date"], index_col="date")
            np.testing.assert_allclose(daily.raw_spread, old_values.loc[daily.index, "spread"], atol=1e-12, rtol=0)
        z = monitor(daily).loc["2022":].copy()
        z["batch"] = tag
        tables["ranking"].extend(summary(z, tag))
        tables["detection"].extend(detect(z, tag))
        tables["daily"].append(z.reset_index())
        x["pool_rate"] = reference_rate(x)
        full = x
        x = x[x.date.isin(z.index)]
        selected = x[x.selected & x.net.notna()]
        win = selected.net[selected.y.eq(1)].mean()
        loss = selected.net[selected.y.eq(0)].mean()
        best = selected.nlargest(10, "net")
        tails.append(best[["date", "available", "symbol", "net", "raw", "band"]].assign(batch=tag))
        payoff.append(
            {
                "batch": tag,
                "n": len(selected),
                "names": selected.symbol.nunique(),
                "win": win,
                "loss": loss,
                "break_even": -loss / (win - loss),
                "net": selected.net.mean(),
                "without_ten": selected.drop(index=best.index).net.mean(),
                "share": best.net.sum() / selected.net.sum(),
            }
        )
        tables["excluded"].append(
            x.loc[x.excluded, ["date", "available", "symbol", "selected", "raw_net"]].assign(batch=tag)
        )
        for scope in ["pool", "selected", "slates"] if tag == "E49" else ["pool", "selected"]:
            checks.extend(extra(full if scope == "pool" else full[full[scope]], tag, scope, z.index))
            sub = x if scope == "pool" else x[x[scope]]
            totals, methods, bins, versions = probabilities(sub, tag, scope, z.index)
            tables["calibration"].extend(totals)
            tables["methods"].extend(methods)
            tables["ranges"].append(bins)
            tables["versions"].append(versions)
    pd.DataFrame(checks).to_csv(DOC / "extra.csv", index=False)
    pd.DataFrame(payoff).to_csv(DOC / "payoff.csv", index=False)
    pd.concat(tails).to_csv(DOC / "best_ten.csv", index=False)
    results = {}
    for name, rows in tables.items():
        frame = pd.concat(rows, ignore_index=True) if isinstance(rows[0], pd.DataFrame) else pd.DataFrame(rows)
        frame.to_csv(DOC / f"{name}.csv", index=False)
        results[name] = frame
    days = results["daily"]
    days[days.start].to_csv(DOC / "alerts.csv", index=False)
    months = days.groupby(["batch", days.date.dt.strftime("%Y-%m")]).agg(
        n=("spread", "count"),
        basket=("basket", "mean"),
        win=("success", "mean"),
        bias=("bias", "mean"),
        top=("top", "mean"),
        bottom=("bottom", "mean"),
        spread=("spread", "mean"),
        near=("near", "mean"),
        known20=("spread20", "mean"),
        alarms=("alarm", "sum"),
        starts=("start", "sum"),
    )
    months.to_csv(DOC / "months.csv")
    draw(results, DOC)
    files = [
        *map(Path, inputs()),
        OUT / "inputs.json",
        *OUT.glob("*.parquet"),
        *Path("scripts/research").glob("us_e78_*.py"),
        Path("tests/test_us_e78_fiabilite.py"),
        *DOC.glob("*.md"),
        *DOC.glob("*.png"),
        *DOC.glob("*.csv"),
    ]
    counts = {name: len(df) for name, df in results.items()}
    manifest = {"checks": counts, "sha256": {f.as_posix(): old.digest(f) for f in files}}
    (DOC / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(counts)


if __name__ == "__main__":
    main()
