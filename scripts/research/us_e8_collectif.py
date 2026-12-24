"""E8 offline signal study. All dates in this file are decision dates."""

import json
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import minimize
from scipy.special import expit

from scripts.research.us_e1_inputs import OUT as E1
from scripts.research.us_e1_inputs import data, digest
from scripts.research.us_e7_calibration import audit
from scripts.research.us_e7_report import SEED, bootstrap, periods

DOC = Path("doc/backtesting/us_e8_collectif_20261223")
OUT = data.RESEARCH / "us_e8_collectif/20261223-v1"
BASE = ["breadth", "dispersion", "volatility"]
RISK = BASE + [s + "_change" for s in BASE]
FEATURES = [
    "oracle_rank",
    "long_probability",
    "long_auc",
    "ret5",
    "ret20",
    "vol20",
    "drawdown20",
    "volume_surprise",
    "gap_down20",
]
ARMS = ["b29", "ridge", "pair"]


def seal():
    OUT.mkdir(parents=True, exist_ok=True)
    paths = [
        DOC / "protocole.md",
        audit.PANEL,
        audit.ARCHIVE / "rankings.parquet",
        E1 / "verified.json",
        E1 / "equity.csv",
        data.SPLITS,
        data.P2_SIGNALS,
        data.CACHE / "cache.json",
        data.EV / "RERANK.parquet",
        Path("backtesting/winner_pilot_hashes.json"),
        Path("backtesting/winner_mixed.py"),
        Path("common/p4_signal_decay.py"),
        Path("common/mixed_protection.py"),
        Path("service/q051_paper/virtual_p2.py"),
        Path("risk_management/concentration.py"),
        *Path("backtesting").glob("winner_pilot*.py"),
    ]
    paths += [data.DATA / f"{k}.parquet" for k in ("open", "low", "close", "volume", "signals-B")]
    paths += [
        Path("scripts/research") / (k + ".py")
        for k in (
            "us_e8_collectif",
            "us_e8_portfolio",
            "us_e7_report",
            "us_e7_calibration",
            "us_b29_local_audit",
            "us_e1_b29",
            "us_e1_inputs",
            "us_e2_capacity",
        )
    ]
    hashes = {p.resolve().relative_to(audit.ROOT).as_posix(): digest(p) for p in paths}
    path = OUT / "protocol.json"
    if path.exists():
        if json.loads(path.read_bytes())["hashes"] != hashes:
            raise ValueError("E8 inputs changed")
    else:
        with path.open("x", encoding="utf-8") as file:
            json.dump({"utc": datetime.now(UTC).isoformat(), "hashes": hashes}, file, indent=2)


def above_average(close, split):
    # Forward adjustment only: each date incorporates splits through that date.
    adjusted = close * split.cumprod()
    avg = adjusted.rolling(50, min_periods=50).mean()
    return adjusted.gt(avg).astype(float).where(avg.gt(0))


def inputs():
    x = audit.load_panel()
    extra = pd.read_parquet(audit.PANEL, columns=["date", "symbol", "available", *FEATURES[3:]])
    x = x.merge(extra, on=["date", "symbol"], validate="one_to_one")
    daily = {k: pd.read_parquet(data.DATA / f"{k}.parquet") for k in ("open", "low", "close")}
    prices = data.Prices(daily)
    close = daily["close"]
    above = above_average(close, pd.DataFrame(prices.split, index=close.index, columns=close.columns))
    i, j = close.index.get_indexer(x.date), close.columns.get_indexer(x.symbol)
    valid = (i >= 0) & (j >= 0)
    x["above"] = np.where(valid, above.to_numpy()[i, j], np.nan)
    q = x.net.notna()
    if not valid[q].all() or not np.array_equal(close.index[i[q] + 11], x.loc[q, "available"].to_numpy()):
        raise ValueError("Unexpected maturity")
    x["net18"] = (1 + x.net) * (1 + 0.0008) / (1 - 0.0008) * (1 - 0.0018) / (1 + 0.0018) - 1
    g = x.groupby("date")
    market = g.agg(
        breadth=("above", "mean"),
        dispersion=("ret5", "std"),
        volatility=("vol20", "median"),
        win=("long", "mean"),
        net=("net", "mean"),
        available=("available", "max"),
        outcomes=("net", "count"),
    )
    if not market.index.equals(close.loc[market.index.min() : market.index.max()].index):
        raise ValueError("Missing signal session")
    market["coverage"] = g[["above", "ret5", "vol20"]].count().min(axis=1)
    market.loc[market.coverage.lt(162), BASE] = np.nan
    market.loc[market.outcomes.lt(162), ["win", "net"]] = np.nan
    market[[s + "_change" for s in BASE]] = market[BASE].diff(5)
    market["usable"] = market[RISK].notna().all(axis=1)
    pop = x[x.long_probability.notna()].sort_values(
        ["date", "long_probability", "oracle_rank", "symbol"], ascending=[True, False, True, True]
    )
    expected = (pop.groupby("date").cumcount() < 10) & pop.long_probability.gt(0.5) & pop.long_auc.ge(0.5)
    if not expected.equals(pop.selected) or expected.sum() != 10492:
        raise ValueError("B29 differs from archive")
    pop = pop[pop.long_auc.ge(0.5)].sort_values(["date", "symbol"]).reset_index(drop=True)
    return market.loc["2021":], pop[pop.date.ge("2021-01-01")].reset_index(drop=True)


def ridge(x, y, w, penalty):
    w = w / w.sum()
    return np.linalg.solve((x.T * w) @ x + penalty * np.eye(x.shape[1]), (x.T * w) @ y)


def predict_group(train, test):
    x = train[RISK]
    center = x.mean()
    width = x.std(ddof=0).replace(0, 1)
    z = ((x - center) / width).to_numpy()
    base = train.win.mean()
    beta = ridge(z, train.win.to_numpy() - base, np.ones(len(z)), 0.1)
    threshold = np.quantile(np.clip(base + z @ beta, 0, 1), 0.25)
    pred = (base + ((test[RISK] - center) / width) @ beta).clip(0, 1)
    result = test.assign(pred=pred, baseline=base, threshold=threshold, alert=pred.lt(threshold) & test.usable)
    return result, beta


def contrasts(x):
    ranks = x.groupby("date")[FEATURES].rank(method="average", pct=True).fillna(0.5)
    return (ranks - ranks.groupby(x.date).transform("mean")).to_numpy()


def sample_pairs(x, z):
    """Fixed sampling per session, no use of later years' membership."""
    rng = np.random.default_rng(SEED)
    features, targets, weights, known = [], [], [], []
    for _, g in x[x.net.notna()].groupby("date"):
        if len(g) < 2:
            continue
        i = rng.integers(len(g), size=512)
        j = (i + rng.integers(1, len(g), size=512)) % len(g)
        left, right = g.index.to_numpy()[i], g.index.to_numpy()[j]
        delta = g.net.to_numpy()[i] - g.net.to_numpy()[j]
        ok = delta != 0
        if ok.any():
            features.append(z[left[ok]] - z[right[ok]])
            targets.append(delta[ok] > 0)
            weights.append(np.full(ok.sum(), 1 / ok.sum()))
            known.append(np.full(ok.sum(), g.available.max().to_datetime64()))
    return tuple(np.concatenate(v) for v in (features, targets, weights, known))


def pair_fit(features, target, w):
    w = w / w.sum()

    def loss(beta):
        score = features @ beta
        error = np.logaddexp(0, score) - target * score
        return w @ error + 0.005 * (beta @ beta), features.T @ (w * (expit(score) - target)) + 0.01 * beta

    fit = minimize(
        loss, np.zeros(features.shape[1]), jac=True, method="L-BFGS-B", options={"ftol": 1e-12, "gtol": 1e-8}
    )
    if not fit.success:
        raise ValueError(fit.message)
    return fit.x


def pick(x, arm):
    order = x.sort_values(["date", arm, "oracle_rank", "symbol"], ascending=[True, False, True, True])
    g = order.groupby("date")
    chosen = g.cumcount().lt(g.selected.transform("sum"))
    return chosen.reindex(x.index)


def walk(market, x):
    z = contrasts(x)
    px, py, pw, known = sample_pairs(x, z)
    predictions, groups, folds = [], [], []
    for year in range(2022, 2027):
        boundary = pd.Timestamp(year, 1, 1)
        history = market[market.usable & market.win.notna() & market.available.lt(boundary)]
        group, coef = predict_group(history, market[market.index.year == year])
        groups.append(group)
        train = x[x.net.notna() & x.available.lt(boundary)]
        y = train.net - train.groupby("date").net.transform("mean")
        weights = 1 / train.groupby("date").net.transform("size")
        reg = ridge(z[train.index], y.to_numpy(), weights.to_numpy(), 0.01)
        ok = known < boundary.to_datetime64()
        pair = pair_fit(px[ok], py[ok], pw[ok])
        test = x[x.date.dt.year == year].copy()
        test["pick_b29"] = test.selected
        for arm, beta in [("ridge", reg), ("pair", pair)]:
            test[arm] = z[test.index] @ beta
            test["pick_" + arm] = pick(test, arm)
        predictions.append(test)
        folds.append(
            {
                "year": year,
                "train_rows": len(train),
                "train_days": len(history),
                "last_outcome": max(history.available.max(), train.available.max(), pd.Timestamp(known[ok].max())),
                "first_signal": group.index.min(),
                "pairs": int(ok.sum()),
                "threshold": group.threshold.iloc[0],
                **dict(zip(RISK, coef, strict=True)),
                **{"ridge_" + k: v for k, v in zip(FEATURES, reg, strict=True)},
                **{"pair_" + k: v for k, v in zip(FEATURES, pair, strict=True)},
            }
        )
    return pd.concat(groups), pd.concat(predictions), pd.DataFrame(folds)


def summarize(market, x):
    k = x.groupby("date").selected.sum()
    choices = {arm: x[x["pick_" + arm]] for arm in ARMS}
    valid = k.gt(0)
    for pool in choices.values():
        if not pool.groupby("date").size().reindex(k.index, fill_value=0).equals(k):
            raise ValueError("Selection count changed")
        valid &= pool.groupby("date").net.count().reindex(k.index, fill_value=0).eq(k)
    full = valid & x.groupby("date").net.count().eq(x.groupby("date").size())
    if not market.index.equals(k.index):
        raise ValueError("Signal dates differ")
    net = pd.DataFrame({arm: v.groupby("date").net.mean() for arm, v in choices.items()}, index=k.index)
    diff = net[ARMS[1:]].sub(net.b29, axis=0).where(valid, axis=0)
    rows, risk = [], []
    for period, dates in periods(k.index):
        g = market.loc[dates]
        obs = g[g.pred.notna() & g.win.notna()]
        risk.append(
            {
                "period": period,
                "sessions": len(g),
                "missing": int((~g.usable).sum()),
                "alerts": int(g.alert.sum()),
                "qualified": len(obs),
                "alerts_measured": int(obs.alert.sum()),
                "mse": ((obs.pred - obs.win) ** 2).mean(),
                "base_mse": ((obs.baseline - obs.win) ** 2).mean(),
                **{
                    col + "_" + label: obs.loc[obs.alert.eq(flag), col].mean()
                    for col in ["win", "net"]
                    for label, flag in [("alert", True), ("normal", False)]
                },
            }
        )
        for scope, mask in [
            ("primary", valid),
            ("full", full),
            ("alert", valid & market.alert),
            ("normal", valid & ~market.alert),
        ]:
            idx = dates[mask.loc[dates]]
            if not len(idx):
                continue
            for arm, pool in choices.items():
                v = pool[pool.date.isin(idx)]
                rows.append(
                    {
                        "period": period,
                        "scope": scope,
                        "arm": arm,
                        "days": len(idx),
                        "picks": len(v),
                        "net": net.loc[idx, arm].mean(),
                        "delta": (net.loc[idx, arm] - net.loc[idx, "b29"]).mean(),
                        "net18": v.groupby("date").net18.mean().mean(),
                        "win": v.long.mean(),
                        "stops": v.category.le(1).sum(),
                        "large": v.net.ge(0.15).sum(),
                        "overlap": v.selected.sum(),
                    }
                )
    result = pd.DataFrame(rows)
    tests = pd.concat([bootstrap(diff, b) for b in (10, 20, 40)])
    main = result[result.scope.eq("primary")]
    annual = main[main.period.str.fullmatch("202[2-6]")]
    tests["years_up"] = tests.arm.map(annual.delta.gt(0).groupby(annual.arm).sum())
    total = main[main.period.eq("all")].set_index("arm").net18
    tests["delta18"] = tests.arm.map(total - total.b29)
    tests["admit"] = tests.block.eq(20) & tests.passed & tests.years_up.ge(3) & tests.delta18.gt(0)
    result.to_csv(DOC / "ranking.csv", index=False)
    tests.to_csv(DOC / "ranking_tests.csv", index=False)
    pd.DataFrame(risk).to_csv(DOC / "risk.csv", index=False)
    market.join(net.add_prefix("return_")).assign(k=k, comparable=valid, full=full).to_csv(OUT / "daily.csv")


def run():
    from threadpoolctl import threadpool_limits

    seal()
    with threadpool_limits(limits=1):
        market, x = inputs()
        pred, slates, folds = walk(market, x)
    folds.to_csv(DOC / "folds.csv", index=False)
    slates.to_parquet(OUT / "slates.parquet", index=False)
    summarize(pred, slates)


if __name__ == "__main__":
    run()
