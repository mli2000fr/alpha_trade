"""Audit existing portfolio archives. No model fitting, order submission or ledger writes."""

import hashlib
import itertools
import json
import re
from pathlib import Path
from statistics import NormalDist

import numpy as np
import pandas as pd

ROOT = Path("doc/backtesting")
DOC = ROOT / "us_e110_robustesse_20261230"
FOCUS = ["E87-B", "E96-C", "E98-B", "E105-B"]
COMPARE = [("E96-C", "E87-B"), ("E98-B", "E96-C"), ("E105-B", "E98-B"), ("E109-A", "E105-B")]
OFFSETS = [20, 78, 118, 158]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def inventory():
    index = Path("doc/ml/experiences_done.md").read_text(encoding="utf-8")
    headings = {
        int(n): title for n, title in re.findall(r"^## .*?\d{4}-\d\d-\d\d .{1,2} E(\d+)\b(.*)$", index, flags=re.M)
    }
    for n in range(1, 110):
        paths = sorted(ROOT.glob(f"us_e{n}_*"))
        eligible = [p for p in paths if n >= 85 and (p / "daily.csv").exists()]
        if len(eligible) > 1:
            raise ValueError(n)
        yield {
            "id": n,
            "title": headings.get(n, ""),
            "folders": " ".join(p.name for p in paths),
            "panel": eligible[0].name if eligible else "",
        }


def checked(folder, name, hashes):
    path = folder / f"{name}.csv"
    check = json.loads((folder / "manifest.json").read_bytes())["sha256"]
    key = path.as_posix()
    if digest(path) != check[key]:
        raise ValueError(key)
    hashes[key] = check[key]
    return pd.read_csv(path, float_precision="round_trip")


def archives(items, hashes):
    panels = []
    sums = []
    for item in items:
        if not item["panel"]:
            continue
        folder = ROOT / item["panel"]
        daily = checked(folder, "daily", hashes)
        orders = checked(folder, "orders", hashes)
        # E86-C20 was published for only three launches.
        for df in (daily, orders):
            df["strategy"] = "E" + str(item["id"]) + "-" + df.arm
        d = daily[daily.arm != "C20"]
        keys = ["bp", "strategy", "offset"]
        if not (d.groupby(["bp", "strategy"]).offset.nunique() == 139).all() or set(d.bp) != {8, 18}:
            raise ValueError(folder)
        d = d[d.offset.isin(OFFSETS)].sort_values([*keys, "date"])
        if d.duplicated([*keys, "date"]).any() or not (d.signal < d.date).all() or not (d.nav > 0).all():
            raise ValueError("Invalid daily records")
        np.testing.assert_allclose(d.groupby(keys).nav.shift().fillna(100000), d.prior, rtol=0, atol=1e-7)
        panels.append(d[["bp", "strategy", "offset", "date", "prior", "nav"]])
        sold = orders.query("offset==20 and arm!='C20'").dropna(subset=["pnl"])
        for (bp, name), g in sold.groupby(["bp", "strategy"]):
            profit = g.groupby(["entry", "symbol"]).pnl.sum()
            pos = profit[profit > 0]
            sums.append(
                {
                    "bp": bp,
                    "strategy": name,
                    "realized": profit.sum(),
                    "winners": len(pos),
                    "top3": pos.nlargest(3).sum(),
                    "share_positive": pos.nlargest(3).sum() / pos.sum(),
                }
            )
    all_days = pd.concat(panels, ignore_index=True)
    return all_days, pd.DataFrame(sums)


def matrices(df, bp):
    frames = {}
    for offset in OFFSETS:
        rows = df[(df.bp == bp) & (df.offset == offset)]
        columns = rows.strategy.unique()
        nav = rows.pivot(index="date", columns="strategy", values="nav")[columns]
        if nav.isna().any().any() or len(nav) != (178 if offset == 20 else 40):
            raise ValueError("Incomplete panel")
        if offset != 20:
            pd.testing.assert_index_equal(nav.index, frames[20].index[offset - 20 : offset + 20])
            pd.testing.assert_index_equal(nav.columns, frames[20].columns)
        frames[offset] = nav
    return frames


def returns(nav):
    return nav / nav.shift(1, fill_value=100000) - 1


def sharpe(x):
    return x.mean(axis=0) / x.std(axis=0, ddof=1)


def unique(nav):
    keys = {}
    aliases = {}
    for col in nav:
        k = np.rint(nav[col].to_numpy() * 100).astype("int64").tobytes()
        aliases[col] = keys.setdefault(k, col)
    return nav[list(keys.values())], aliases


def cscv(x, blocks):
    width = len(x) // blocks
    full = np.arange(width * blocks).reshape(blocks, width)
    rows = []
    for fit in itertools.combinations(range(blocks), blocks // 2):
        test = sorted(set(range(blocks)) - set(fit))
        train_sr = sharpe(x[full[list(fit)].ravel()]).round(12)
        test_sr = sharpe(x[full[test].ravel()]).round(12)
        winners = np.flatnonzero(train_sr == train_sr.max())
        rank = pd.Series(test_sr).rank(method="average").to_numpy()[winners] / (len(test_sr) + 1)
        rows.append(
            {
                "blocks": blocks,
                "width": width,
                "train": "-".join(map(str, fit)),
                "ties": len(winners),
                "under": np.mean(rank < 0.5),
                "equal": np.mean(rank == 0.5),
                "pbo": np.mean(rank <= 0.5),
                "rank": rank.mean(),
                "train_sr": train_sr.max() * np.sqrt(252),
                "test_sr": test_sr[winners].mean() * np.sqrt(252),
            }
        )
    return pd.DataFrame(rows)


def deflated(r, dispersion, trials):
    """Daily Sharpe and raw standardized central moments, including Pearson kurtosis."""
    norm = NormalDist()
    gamma = np.euler_gamma
    benchmark = dispersion * (
        (1 - gamma) * norm.inv_cdf(1 - 1 / trials) + gamma * norm.inv_cdf(1 - 1 / (trials * np.e))
    )
    sr = sharpe(r)
    z = (r - r.mean()) / r.std(ddof=0)
    se = np.sqrt((1 - (z**3).mean() * sr + ((z**4).mean() - 1) * sr**2 / 4) / (len(r) - 1))
    return norm.cdf(float((sr - benchmark) / se))


def walk(frames):
    history = returns(frames[20])
    result = []
    for offset in OFFSETS[1:]:
        n = offset - 20
        training = sharpe(history.iloc[:n]).round(12)
        winner = training.idxmax()
        test = frames[offset]
        out = sharpe(returns(test)).round(12)
        for k in history:
            result.append(
                {
                    "n": n,
                    "start": test.index[0],
                    "end": test.index[-1],
                    "strategy": k,
                    "chosen": k == winner,
                    "tied": int((training == training.max()).sum()),
                    "train_sr": training[k] * np.sqrt(252),
                    "test_sr": out[k] * np.sqrt(252),
                    "percentile": out.rank()[k] / (len(out) + 1),
                    "gain": test[k].iloc[-1] - 100000,
                    "median_gain": test.iloc[-1].median() - 100000,
                }
            )
    return pd.DataFrame(result)


def regimes(dates):
    from threadpoolctl import threadpool_limits

    from scripts.research.us_e84_replay import inputs

    with threadpool_limits(limits=1):
        m, _ = inputs()
    p = m.prices
    loc = p.dates.get_indexer(pd.to_datetime(dates))
    col = p.cols["SPY"]
    if min(loc) < 21 or not np.all(np.diff(loc) == 1):
        raise ValueError("Calendar mismatch")
    change = np.array([p.close[j - 1, col] / p.close[j - 21, col] * np.prod(p.split[j - 20 : j, col]) - 1 for j in loc])
    if not np.isfinite(change).all():
        raise ValueError("SPY")
    return pd.DataFrame(
        {
            "date": dates,
            "spy20": change,
            "regime": np.select([change > 0.02, change < -0.02], ["up", "down"], default="flat"),
        }
    )


def contrasts(r, weather):
    rows = []
    rng = np.random.default_rng(110)
    starts = rng.integers(len(r), size=(5000, (len(r) + 9) // 10))
    idx = ((starts[:, :, None] + np.arange(10)) % len(r)).reshape(5000, -1)[:, : len(r)]
    for name, base in COMPARE:
        d = 10000 * (r[name] - r[base]).to_numpy()
        lo, hi = np.quantile(d[idx].mean(axis=1), [0.025, 0.975])
        for state in ("all", "up", "down", "flat"):
            mask = np.ones(len(r), dtype=bool) if state == "all" else weather.regime.to_numpy() == state
            rows.append(
                {
                    "strategy": name,
                    "ref": base,
                    "regime": state,
                    "days": mask.sum(),
                    "gap_bp": d[mask].mean(),
                    "lower": lo if state == "all" else np.nan,
                    "upper": hi if state == "all" else np.nan,
                }
            )
    return pd.DataFrame(rows)


def prospective():
    from common.virtual_portfolios import settings
    from ihm.services.pilot_performance import load_e28, load_virtual_history

    cfg = settings()
    books = {k: load_virtual_history(k, cfg.capital) for k in (*cfg.enabled, *cfg.followups)}
    if cfg.e28_enabled:
        books.update(load_e28(capital=cfg.capital)[0])
    rows = []
    for name, (f, latest) in books.items():
        warm = (latest or {}).get("preparation", 0)
        rows.append(
            {
                "strategy": name,
                "closes": len(f),
                "remaining": warm,
                "observed_returns": 0 if warm else max(0, len(f) - 1),
            }
        )
    return pd.DataFrame(rows)


def audit(frames, concentration):
    nav = frames[20]
    panel, aliases = unique(nav)
    r = returns(nav)
    x = returns(panel)
    sr = sharpe(x)
    rows = []
    for name in nav:
        delta = nav[name].diff()
        delta.iloc[0] = nav[name].iloc[0] - 100000
        top = delta.nlargest(3).sum()
        rows.append(
            {
                "strategy": name,
                "representative": aliases[name],
                "end": nav[name].iloc[-1],
                "dd_close": (nav[name] / nav[name].cummax().clip(lower=100000) - 1).min(),
                "top3_days": top,
                "net_ex_top_days": nav[name].iloc[-1] - 100000 - top,
                "sr": sharpe(r[name]) * np.sqrt(252),
                "dsr10": deflated(r[name], sr.std(), 10),
                "dsr_all": deflated(r[name], sr.std(), len(sr)),
            }
        )
    summary = pd.DataFrame(rows).merge(
        concentration.drop(columns="bp"), on="strategy", validate="one_to_one", how="left"
    )
    if summary.realized.isna().any():
        raise ValueError("Missing orders")
    corr = x.corr().to_numpy()[np.triu_indices(len(sr), k=1)]
    stats = {"labels": len(nav.columns), "unique": len(sr), "median_corr": float(np.median(corr)), "best": sr.idxmax()}
    return summary, stats, pd.concat([cscv(x.to_numpy(), n) for n in [8, 6]])


def main():
    hashes = {}
    items = list(inventory())
    panel, profits = archives(items, hashes)
    data = {"inventory": pd.DataFrame(items), "prospective": prospective()}
    report = {}
    for bp in (8, 18):
        frames = matrices(panel, bp)
        if bp == 8:
            data["spy"] = regimes(frames[20].index)
        pd.testing.assert_index_equal(pd.Index(data["spy"].date), frames[20].index)
        scores, stats, splits = audit(frames, profits[profits.bp == bp])
        print(bp, stats)
        report[bp] = stats
        for key, df in {
            "scores": scores,
            "splits": splits,
            "walk": walk(frames),
            "contrasts": contrasts(returns(frames[20]), data["spy"]),
        }.items():
            data[key] = pd.concat([data.get(key), df.assign(bp=bp)], ignore_index=True)
    for name, frame in data.items():
        path = DOC / f"{name}.csv"
        frame.to_csv(path, index=False)
        hashes[path.as_posix()] = digest(path)
    for path in [Path("scripts/research/us_e110_audit.py"), DOC / "protocole.md"]:
        hashes[path.as_posix()] = digest(path)
    (DOC / "manifest.json").write_text(json.dumps({"stats": report, "sha256": hashes}, indent=2), encoding="utf-8")
    print(data["splits"].groupby(["bp", "blocks"]).mean(numeric_only=True).round(3))
    print(data["walk"].query("chosen").round(3).to_string(index=False))


if __name__ == "__main__":
    main()
