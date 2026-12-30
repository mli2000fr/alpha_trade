"""Audit E24 predictions and realised trades, independent of the decision criteria."""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import lightgbm as lgb
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.ticker import PercentFormatter, StrMethodFormatter
from sklearn.metrics import roc_auc_score

from scripts.research.us_e19_review import periods
from scripts.research.us_e21_gagnants import KEY, LEVELS
from scripts.research.us_e22_review import reconcile
from scripts.research.us_e24_horizons import (
    ARMS,
    DOC,
    FEATURES,
    OUT,
    TARGETS,
    YEARS,
    combine,
    digest,
    panel,
    prev,
    seal,
    split,
)

DEST = DOC / "diagnostic"
START = "2024-11-27"
END = "2025-04-08"


def check():
    seal()
    for path, value in json.loads((DOC / "manifest.json").read_bytes())["hashes"].items():
        if digest(Path(path)) != value:
            raise ValueError(path)
    scored = pd.read_parquet(OUT / "candidates.parquet")
    selected = pd.read_parquet(OUT / "scores.parquet")
    v = panel()
    for year in YEARS:
        train, test = split(v, year)
        assert v.known[train].max() < pd.Timestamp(year, 1, 1)
        z = scored.loc[scored.date.dt.year.eq(year)].reset_index(drop=True)
        pd.testing.assert_frame_equal(v.loc[test, KEY].reset_index(drop=True), z[KEY])
        np.testing.assert_allclose(z.prior_rebound, v.rebound[train].mean())
        for label, cols in FEATURES.items():
            a = v.loc[test, cols].to_numpy(dtype=np.float32)
            for target in TARGETS:
                model = lgb.Booster(model_file=str(OUT / f"{year}_{label}_{target}.txt"))
                pred = np.where(z.valid, model.predict(a, num_threads=4), np.nan)
                np.testing.assert_allclose(z[label + "_" + target], pred, rtol=0, atol=1e-10)
    pd.testing.assert_frame_equal(combine(scored), scored)
    pd.testing.assert_frame_equal(combine(scored.loc[scored.selected]).reset_index(drop=True), selected)
    return scored, selected


def metrics(full, selected):
    data = []
    ranks = []
    for scope, frame in [("oracle", full), ("selected", selected)]:
        usable = frame[frame.valid].copy()
        q = usable.dropna(subset=["known", "net"]).copy()
        q["win"] = q.net.gt(0).astype(float)
        for period, dates in periods(pd.DatetimeIndex(sorted(frame.date.unique()))):
            z = q[q.date.isin(dates)]
            for target in [*TARGETS, "win"]:
                sample = z.dropna(subset=[target])
                y = sample[target]
                for label in ["individual", "now", "path", "e24"]:
                    direct = label in ("now", "path") and target != "win"
                    if direct:
                        pred = sample[label + "_" + target]
                    else:
                        pred = sample[{"now": "today", "path": "direction"}.get(label, label)]
                        if target == "stop3":
                            pred = 1 - pred
                    binary = target != "adjusted"
                    data.append(
                        {
                            "scope": scope,
                            "period": period,
                            "target": target,
                            "score": label,
                            "n": len(y),
                            "observed": y.mean(),
                            "prediction": pred.mean() if direct else np.nan,
                            "auc": roc_auc_score(y, pred) if binary and y.nunique() == 2 else np.nan,
                            "brier": ((pred - y) ** 2).mean() if direct and binary else np.nan,
                            "spearman": y.corr(pred, method="spearman") if not binary else np.nan,
                        }
                    )
        for score in ARMS[1:]:
            g = usable.groupby("date")[score]
            size = g.transform("size")
            rank = g.rank(method="average", ascending=False)
            k = np.ceil(size * 0.2)
            tails = {}
            for name, mask in [("first", rank.le(k)), ("last", rank.gt(size - k))]:
                z = usable[mask & size.ge(2) & usable.net.notna() & usable.known.notna()].copy()
                z["win"] = z.net.gt(0)
                tails[name] = z.groupby("date")[
                    ["win", "net", "stop3", "large", "up3", "up7", "up15", "adjusted"]
                ].mean()
            common = tails["first"].index.intersection(tails["last"].index)
            for name, values in tails.items():
                ranks.append(
                    {
                        "scope": scope,
                        "score": score,
                        "group": name,
                        "days": len(common),
                        **values.loc[common].mean().to_dict(),
                    }
                )
    pd.DataFrame(ranks).to_csv(DEST / "ranks.csv", index=False)
    pd.DataFrame(data).to_csv(DEST / "metrics.csv", index=False)


def positions(v):
    equity = pd.read_csv(OUT / "equity.csv", index_col=0, parse_dates=[0])
    orders = pd.read_csv(OUT / "orders.csv", parse_dates=["day", "entry"])
    buys = orders.loc[orders.reason.eq("OPEN"), ["day", "arm", "bp", "symbol", "qty", "price"]].rename(
        columns={"day": "entry"}
    )
    closed = orders.loc[
        orders.pnl.notna(),
        ["arm", "bp", "symbol", "reason", "day", "entry", "holding_days", "pnl", "initial_qty", "entry_price"],
    ]
    buys = buys.merge(closed, on=["arm", "bp", "symbol", "entry"], how="left", validate="1:1")
    buys["date"] = buys.entry.map(equity.index.to_series().shift(1))
    buys = buys.merge(v, on=KEY, how="left", validate="m:1")
    if buys.valid.isna().any():
        raise ValueError("Unmatched entry")
    buys["realized"] = buys.pnl / (buys.qty * buys.price)
    portfolio = pd.read_csv(DOC / "portfolios.csv").set_index(["arm", "bp"])
    rows = []
    for (arm, bp), b in buys.groupby(["arm", "bp"]):
        nav = equity[f"{arm}_{bp}"]
        stats = portfolio.loc[(arm, bp)]
        assert (
            len(b) == stats.buys
            and b.realized.notna().sum() == stats.closed
            and b.realized.ge(0.15).sum() == stats.large
            and (b.holding_days.lt(3) & b.reason.str.startswith("STOP", na=False)).sum() == stats.early
        )
        for period, idx in periods(nav.index[nav.index > v.date.min()]):
            start = idx[0] if period in ("decline", "rebound", "cycle") else nav.index[nav.index.get_loc(idx[0]) - 1]
            z = b[b.entry.gt(start) & b.entry.le(idx[-1])]
            large = z.realized.ge(0.15)
            rows.append(
                {
                    "period": period,
                    "arm": arm,
                    "bp": bp,
                    "return": nav[idx[-1]] / nav[start] - 1,
                    "buys": len(z),
                    "closed": z.realized.notna().sum(),
                    "early": (z.holding_days.lt(3) & z.reason.str.startswith("STOP", na=False)).sum(),
                    "stops": z.reason.str.startswith("STOP", na=False).sum(),
                    **{f"realized{n}": int(z.realized.ge(n / 100).sum()) for n in LEVELS},
                    "pnl_large": z.pnl[large].sum(),
                    "pnl_other": z.pnl[~large].sum(),
                    "winner_symbols": z.loc[large, "symbol"].nunique(),
                    "pnl_top10": z.pnl.nlargest(10).sum(),
                }
            )
    pd.DataFrame(rows).to_csv(DEST / "windows.csv", index=False)
    return equity, buys


def changes(v, buys):
    net = v.set_index(KEY).net.to_dict()
    direct = pd.read_csv(OUT / "direct.csv", parse_dates=["date"], keep_default_na=False)
    for col in ("added", "removed"):
        direct[col + "_net"] = [
            np.mean([net[(t, s)] for s in symbols.split()]) if symbols else np.nan
            for t, symbols in zip(direct.date, direct[col], strict=True)
        ]
    direct.to_csv(DEST / "direct.csv", index=False)
    actual = buys.groupby(["bp", "date", "arm"]).symbol.agg(set).to_dict()
    rows = []
    for bp in (8, 18):
        for arm in ARMS[1:]:
            obs = direct[(direct.bp == bp) & (direct.arm == arm)]
            paired = obs.dropna(subset=["added_net", "removed_net"])
            added = removed = days_changed = 0
            for t in v.date.drop_duplicates():
                base = actual.get((bp, t, "reference"), set())
                other = actual.get((bp, t, arm), set())
                added += len(other - base)
                removed += len(base - other)
                days_changed += int(base != other)
            rows.append(
                {
                    "arm": arm,
                    "bp": bp,
                    "direct_days": len(obs),
                    "paired": len(paired),
                    "added_net": paired.added_net.mean(),
                    "removed_net": paired.removed_net.mean(),
                    "path_days": days_changed,
                    "path_added": added,
                    "path_removed": removed,
                }
            )
    pd.DataFrame(rows).to_csv(DEST / "changes.csv", index=False)


def retention(buys):
    results = []
    details = []
    for bp, group in buys.groupby("bp"):
        base = group[group.arm.eq("reference")].set_index(KEY)
        wins = base.index[base.realized.ge(0.15)]
        for arm, b in group.groupby("arm"):
            b = b.set_index(KEY)
            big = b.index[b.realized.ge(0.15)]
            if arm == "e24":
                ledger = base[["entry", "qty", "realized", "pnl"]].join(
                    b[["entry", "qty", "realized", "pnl"]], how="outer", lsuffix="_b29", rsuffix="_e24"
                )
                details.append(ledger.loc[wins.union(big)].assign(bp=bp))
            results.append(
                {
                    "bp": bp,
                    "arm": arm,
                    "b29_winners": len(wins),
                    "missed": len(wins.difference(b.index)),
                    "still_big": len(wins.intersection(big)),
                    "new_big": len(big.difference(base.index)),
                    "became_big": len(big.intersection(base.index).difference(wins)),
                }
            )
    pd.DataFrame(results).to_csv(DEST / "retention.csv", index=False)
    pd.concat(details).to_csv(DEST / "winners.csv")


def plot(equity):
    fig, (ax, bx, cx) = plt.subplots(3, 1, figsize=(10, 8.7), height_ratios=[2.5, 1.9, 1.35], layout="constrained")
    colors = ["#264667", "#9a6241", "#00836f", "#b74938"]
    labels = ["B29", "Rang LONG", "Modèle du jour", "E24 complet"]
    for a in (ax, bx, cx):
        a.spines[:].set_visible(False)
        a.tick_params(length=0, pad=5)
        a.grid(axis="y", color="#e2e8ee")
        a.set_axisbelow(True)
    for arm, name, color in zip(("reference", "individual", "today", "e24"), labels, colors, strict=True):
        nav = equity[f"{arm}_8"]
        ax.plot(nav.loc["2022":], color=color, label=name, lw=1.6)
        bx.plot(nav.loc[START:"2025-06"] / nav.at[START] - 1, color=color, lw=1.9)
    ax.legend(loc="upper left", frameon=False, ncol=2)
    ax.set_title("Capital simulé en dollars à partir de la première décision de 2022", loc="left", weight="bold")
    ax.yaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
    ax.set_xticks(pd.date_range("2022-01-01", periods=5, freq="YS"), ["2022", "2023", "2024", "2025", "2026"])
    bx.set_title("Variation depuis la clôture du 27 novembre 2024", loc="left", weight="bold")
    bx.set_xticks(
        pd.date_range("2024-12-01", periods=7, freq="MS"),
        ["Déc. 24", "Janv. 25", "Févr.", "Mars", "Avril", "Mai", "Juin"],
    )
    bx.axvline(pd.Timestamp(END), color="#748090", ls=":")
    bx.text(pd.Timestamp(END), 0.90, " 8 avril", transform=bx.get_xaxis_transform())
    bx.yaxis.set_major_formatter(PercentFormatter(1, 0))
    changes = pd.read_csv(DOC / "returns_Y.csv")
    gap = (changes.e24_8 - changes.reference_8) * 100
    bars = cx.bar(
        ["2022", "2023", "2024", "2025", "2026 partiel"],
        gap,
        width=0.58,
        color=[colors[2] if y > 0 else colors[3] for y in gap],
    )
    cx.axhline(0, color="#71808b", lw=0.8)
    cx.set_ylim(gap.min() - 8, gap.max() + 8)
    cx.bar_label(bars, labels=[f"{v:+.2f}".replace(".", ",") for v in gap], padding=3)
    cx.set_title("Écart de rendement annuel entre E24 et B29, en points", loc="left", weight="bold")
    fig.text(
        0.01,
        -0.025,
        "Capital initial de 4 000 USD en 2021. Frais de 0,08 % par côté. Fin de simulation le 1er octobre 2026.",
        fontsize=10,
        color="#314456",
    )
    fig.savefig(DEST / "e24.png", dpi=118, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    full, scores = check()
    DEST.mkdir(exist_ok=True)
    equity, buys = positions(scores)
    receipts = pd.read_csv(OUT / "orders.csv").assign(mode="account")
    checked = reconcile(receipts)
    metrics(full, scores)
    changes(scores, buys)
    retention(buys)
    plot(equity)
    files = [*DEST.glob("*.csv"), DEST / "e24.png", Path(__file__), DOC / "manifest.json"]
    (DEST / "checks.json").write_text(
        json.dumps(
            {
                "closed_checked": checked,
                "hashes": {p.resolve().relative_to(prev.audit.ROOT).as_posix(): digest(p) for p in files},
            },
            indent=2,
        )
    )
    print("Reconciled", checked)
