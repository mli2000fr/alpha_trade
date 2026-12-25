"""E23: verify trades, replay frozen predictions, compare stop rankings."""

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
from scripts.research.us_e22_review import reconcile
from scripts.research.us_e23_perdants import DATA, DOC, OUT, TARGETS, digest, flags, panel, prev, seal, split

DEST = DOC / "diagnostic"


def verify():
    seal()
    for path, value in json.loads((DOC / "manifest.json").read_bytes())["hashes"].items():
        if digest(Path(path)) != value:
            raise ValueError(path)
    preds = pd.read_parquet(OUT / "predictions.parquet")
    frames = [pd.read_parquet(prev.data.DATA / f"{name}.parquet") for name in DATA]
    v = prev.inputs()
    for h in (2, 3):
        m, x = panel(v, frames, h)
        for year in range(2022, 2027):
            train, test = split(m, year, h)
            assert m.available[train].max() < pd.Timestamp(year, 1, 1)
            z = preds[preds.entry.dt.year.eq(year) & preds.h.eq(h)].reset_index(drop=True)
            keys = ["entry", "decision", "symbol"]
            pd.testing.assert_frame_equal(m.loc[test, keys].reset_index(drop=True), z[keys])
            for label, cols in [("path", list(x)), ("price", ["move"])]:
                if label == "price" and h == 2:
                    continue
                a = x.loc[test, cols].to_numpy(dtype=np.float32)
                for target in TARGETS:
                    model = lgb.Booster(model_file=str(OUT / f"{year}_{h}_{label}_{target}.txt"))
                    col = target + "_hat" if label == "path" else "price_" + target
                    np.testing.assert_allclose(z[col], model.predict(a, num_threads=4), rtol=0, atol=1e-10)
            pd.testing.assert_frame_equal(flags(z.copy(), h), z, check_dtype=False)
    return preds


def metrics(pairs, preds, nav):
    base = pairs.query("arm=='reference' and bp==8").copy()
    base["entry"] = pd.to_datetime(base.entry)
    base["exit"] = pd.to_datetime(base.exit)
    base["stop"] = base.reason.str.startswith("STOP")
    stats = []
    for h in (2, 3):
        z = base.merge(preds[preds.h.eq(h)], how="left", on=["symbol", "entry"], validate="1:1")
        z["day_h"] = nav.index[nav.index.get_indexer(z.entry) + h - 1]
        assert z.decision.isna().where(z.decision.isna(), z.decision.eq(z.day_h)).all()
        early = z.exit.le(z.day_h)
        assert z.loc[early, "stop"].all()
        q = z[~early & z.decision.notna()].copy()
        q.to_csv(DEST / f"survivors{h}.csv", index=False)
        for label, score in [("path", "stop_hat"), ("price", "price_stop")]:
            if score not in q or not q[score].notna().all():
                continue
            for scope, v in [("all", q), ("flat", q[q.move.le(0)])]:
                stats.append(
                    {
                        "h": h,
                        "model": label,
                        "scope": scope,
                        "already_stopped": early.sum(),
                        "missing": len(z) - early.sum() - len(q),
                        "n": len(v),
                        "stops": v.stop.sum(),
                        "actual": v.stop.mean(),
                        "predicted": v[score].mean(),
                        "auc": roc_auc_score(v.stop, v[score]),
                        "brier": ((v.stop - v[score]) ** 2).mean(),
                    }
                )
    pd.DataFrame(stats).to_csv(DEST / "metrics.csv", index=False)


def accessibility(orders):
    stops = orders[
        orders["mode"].eq("account")
        & orders.arm.eq("reference")
        & orders.bp.eq(8)
        & orders.entry.ge("2022-01-04")
        & orders.reason.str.startswith("STOP")
    ]
    rows = []
    for h in (1, 2, 3):
        early = stops.holding_days.lt(h)
        gap = stops.holding_days.eq(h) & stops.minute.eq(0)
        rows.append(
            {
                "h": h,
                "stops": len(stops),
                "already_stopped": int(early.sum()),
                "next_open_gap": int(gap.sum()),
                "remaining": int((~early & ~gap).sum()),
            }
        )
    pd.DataFrame(rows).to_csv(DEST / "timing.csv", index=False)


def explain(pairs):
    rows = []
    for (arm, bp), z in pairs.groupby(["arm", "bp"]):
        q = z[z.changed]
        loss = q.pnl.clip(upper=0) - q.pnl_base.clip(upper=0)
        profit = q.pnl.clip(lower=0) - q.pnl_base.clip(lower=0)
        assert np.isclose(loss.sum() + profit.sum(), q.delta.sum())
        rows.append(
            {
                "arm": arm,
                "bp": bp,
                "changed": len(q),
                "would_stop": q.reason_base.str.startswith("STOP").sum(),
                "base_winners": q.pnl_base.gt(0).sum(),
                "better": (q.delta > 0).sum(),
                "worse": (q.delta < 0).sum(),
                "avoided_losses": loss.clip(lower=0).sum(),
                "extra_losses": -loss.clip(upper=0).sum(),
                "extra_gains": profit.clip(lower=0).sum(),
                "missed_gains": -profit.clip(upper=0).sum(),
                "lost15": (q.net_base.ge(0.15) & q.net.lt(0.15)).sum(),
                "new15": (q.net_base.lt(0.15) & q.net.ge(0.15)).sum(),
                "delta25": q.loc[q.net_base.ge(0.25), "delta"].sum(),
                "delta": q.delta.sum(),
            }
        )
    pd.DataFrame(rows).to_csv(DEST / "attribution.csv", index=False)
    changed = pairs[pairs.changed].copy()
    changed.to_csv(DEST / "changes.csv", index=False)
    # Descriptive only. B29's terminal return is never a feature of an exit.
    changed["b29"] = pd.cut(
        changed.net_base,
        [-np.inf, 0, 0.15, 0.25, np.inf],
        right=False,
        labels=["loss", "0-15", "15-25", "25+"],
    )
    changed.groupby(["arm", "bp", "b29"], observed=True).delta.agg(["size", "sum"]).to_csv(DEST / "outcomes.csv")


def windows(nav):
    rows = []
    for label, idx in periods(nav.index[1:]):
        start = idx[0] if label in ("decline", "rebound", "cycle") else nav.index[nav.index.get_loc(idx[0]) - 1]
        rows.append(
            {"period": label, "start": start, "end": idx[-1], **(nav.loc[idx[-1]] / nav.loc[start] - 1).to_dict()}
        )
    pd.DataFrame(rows).to_csv(DEST / "windows.csv", index=False)


def chart(nav):
    fig, (a, b, c) = plt.subplots(3, 1, figsize=(10.5, 9), height_ratios=[2.6, 1.65, 1.3], layout="constrained")
    colors = ["#193954", "#0b846c", "#ad6719", "#b44439"]
    for ax in (a, b, c):
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0, pad=6)
        ax.grid(axis="y", color="#e2e8ee")
        ax.set_axisbelow(True)
    for (arm, label), color in zip(
        [
            ("reference", "B29"),
            ("guard3", "Règle principale J3"),
            ("path3", "Trajectoire J3"),
            ("risk3", "Risque de stop J3"),
        ],
        colors,
        strict=True,
    ):
        series = nav[arm + "_8"]
        a.plot(series, color=color, label=label, lw=1.6)
        b.plot(series.loc["2024-11-27":"2025-06"] / series.loc["2024-11-27"] - 1, color=color, lw=1.8)
    a.legend(frameon=False, ncol=2, loc="upper left")
    a.set_title("Capital simulé en dollars depuis la fin de la période commune", loc="left", weight="bold")
    a.yaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
    a.set_xticks(pd.date_range("2022-01-01", periods=5, freq="YS"), ["2022", "2023", "2024", "2025", "2026"])
    b.set_title("Variation depuis la clôture du 27 novembre 2024", loc="left", weight="bold")
    b.set_xticks(
        pd.date_range("2024-12-01", periods=7, freq="MS"),
        ["Déc. 24", "Janv. 25", "Févr.", "Mars", "Avril", "Mai", "Juin"],
    )
    b.axvline(pd.Timestamp("2025-04-08"), color="#71808b", ls=":")
    b.yaxis.set_major_formatter(PercentFormatter(1, 0))
    p = pd.read_csv(DOC / "portfolios.csv").query("bp==8 and arm!='reference'").set_index("arm")
    values = p.loc[["flat2", "flat3", "weak3", "path3", "risk3", "guard2", "guard3", "price3"], "fixed_delta"]
    bars = c.bar(
        ["Stagne J2", "Stagne J3", "Sous SPY", "Trajectoire", "Risque J3", "Modèle J2", "Modèle J3", "Prix seul"],
        values,
        width=0.6,
        color=[colors[1] if v >= 0 else colors[3] for v in values],
    )
    c.set_title("Écart de bénéfice cumulé face à B29, à achats identiques, en dollars", loc="left", weight="bold")
    c.bar_label(bars, labels=[f"{v:+.0f}" for v in values], padding=4)
    c.set_ylim(min(values.min() * 1.25, -200), max(100, values.max() * 1.2))
    fig.text(
        0.01,
        -0.025,
        "Frais de 0,08 % par côté. Comptes autonomes en haut et au centre. Positions clôturées en bas. Fin le 1er octobre 2026.",
        color="#314456",
    )
    fig.savefig(DEST / "e23.png", dpi=118, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    preds = verify()
    DEST.mkdir(exist_ok=True)
    nav = pd.read_csv(OUT / "equity.csv", index_col=0, parse_dates=[0])
    orders = pd.read_csv(OUT / "orders.csv")
    checked = reconcile(orders)
    accessibility(orders)
    pairs = pd.read_csv(OUT / "matched.csv")
    sales = orders[orders.reason.eq("E23_EXIT")]
    assert sales.minute.eq(0).all() and sales.holding_days.isin([2, 3]).all()
    for o in sales.itertuples():
        assert nav.index.get_loc(o.day) - nav.index.get_loc(o.entry) == o.holding_days
    metrics(pairs, preds, nav)
    explain(pairs)
    windows(nav)
    chart(nav)
    files = [Path(__file__), DOC / "manifest.json", *DEST.glob("*.csv"), DEST / "e23.png"]
    hashes = {p.resolve().relative_to(prev.audit.ROOT).as_posix(): digest(p) for p in files}
    (DEST / "checks.json").write_text(json.dumps({"closed_checked": checked, "hashes": hashes}, indent=2))
    print("Reconciled", checked)
