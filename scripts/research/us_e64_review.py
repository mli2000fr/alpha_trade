"""E64. Paired comparisons, concentration controls, changes to actual purchases and heat maps."""

import json
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm

from scripts.research import us_e61_review as core
from scripts.research import us_e62_replay as engine
from scripts.research import us_e63_review as audit
from scripts.research.us_e64_selection import ARMS, CONTROLS, DOC, OUT, RULES, WINDOWS, digest, prior

LABELS = [
    "B   Bonus et pénalité",
    "C   Bonus seul",
    "D   Pénalité seule",
    "E   Hausse régulière",
    "F   Accélération",
    "G   Retournement",
]


def comparisons(runs, omissions, control):
    """Score paired outcomes for each rule against one unchanged control."""
    spans = {
        "offset": (["continuous", "offset"], 25),
        "winter_spring": (["winter_spring"], 75),
        "summer": (["summer"], 45),
    }
    metrics = pd.DataFrame(index=pd.Index(ARMS, name="arm"))
    checks = pd.DataFrame(index=metrics.index)
    for period, (names, count) in spans.items():
        end = runs[runs.period.isin(names) & runs.bp.eq(8)].pivot(index=["start", "last"], columns="arm", values="end")
        if end.shape != (count, len(ARMS)) or end.isna().any().any():
            raise ValueError("Unpaired launches")
        gap = end.sub(end[control], axis=0)
        metrics[period] = gap.gt(0).sum()
        metrics["median_" + period] = gap.median()
        metrics["profits_" + period] = end.gt(100000).sum()
        checks[period] = metrics[period].gt(count / 2)
    for bp in (8, 18):
        for period in ("continuous", "reference", "fresh"):
            table = runs[runs.period.eq(period) & runs.bp.eq(bp)].set_index("arm")
            key = period + str(bp)
            metrics[key] = table.end
            checks[key] = table.end.gt(table.at[control, "end"])
            if period == "continuous":
                metrics["dd" + str(bp)] = table.dd
                checks["risk" + str(bp)] = table.dd.ge(table.at[control, "dd"])
        om = omissions[omissions.bp.eq(bp)]
        own = om[om.arm.eq(om.origin)].set_index("arm")
        matched = om[om.arm.eq(control)].set_index("origin")
        pd.testing.assert_series_equal(own.excluded.sort_index(), matched.excluded.sort_index(), check_names=False)
        metrics["omission_gap" + str(bp)] = own.end - matched.end
        checks["omission" + str(bp)] = metrics["omission_gap" + str(bp)].gt(0)
    checks["eligible"] = checks.all(axis=1)
    metrics["eligible"] = checks.eligible
    metrics["control"] = control
    checks = checks.drop(index=control)
    return metrics.reset_index(), checks.to_dict(orient="index")


def impact(x, slates):
    keys = ["signal", "symbol"]
    rows = []
    for arm in ARMS:
        a = slates[slates.arm.eq(arm)].rename(columns={"trade_date": "signal"})
        t = x[x.arm.eq(arm)]
        old = x[x.arm.eq("A")]
        removed = old[~old.set_index(keys).index.isin(a.set_index(keys).index)]
        added = t[t.new]
        rows.append(
            {
                "arm": arm,
                "changes": a.new.sum(),
                "changed_days": a[a.new].signal.nunique(),
                "buys": len(t),
                "closed": t.pnl.count(),
                "large": t.large.sum(),
                "positive": t.positive.sum(),
                "daily": t.daily.sum(),
                "partial": t.method.str.startswith("PARTIAL").sum(),
                "common": t.same_buy.sum(),
                "added": len(added),
                "added_closed": added.pnl.count(),
                "added_pnl": added.pnl.sum(),
                "removed": len(removed),
                "removed_closed": removed.pnl.count(),
                "removed_pnl": removed.pnl.sum(),
            }
        )
    return pd.DataFrame(rows)


def chart(table):
    fig, axes = core.plt.subplots(1, 2, figsize=(12, 5.6), gridspec_kw={"wspace": 0.14})
    fig.subplots_adjust(left=0.19, right=0.98, top=0.72, bottom=0.15)
    fig.suptitle("E64    /    Que change la trajectoire Oracle ?", y=0.97, fontsize=19, weight="bold", color="#163145")
    fig.text(
        0.5,
        0.862,
        "Du 5 janvier au 16 octobre 2026    ·    100 000 $ au départ    ·    0,08 % de frais par côté",
        ha="center",
        color="#35546a",
        fontsize=11,
    )
    cmap = LinearSegmentedColormap.from_list("relative", ["#9d3621", "#ffe7d8", "#f4f5f4", "#b5e3d8", "#00675b"])
    for ax, col, title in zip(
        axes, ["continuous8", "dd8"], ["Rendement du portefeuille", "Pire recul depuis un sommet"], strict=True
    ):
        x = np.array([[table.at[f"{rule}{h}", col] for h in WINDOWS] for rule in RULES])
        ref = table.at["A", col]
        if col == "continuous8":
            x = x / 100000 - 1
            ref = ref / 100000 - 1
        norm = TwoSlopeNorm(vmin=min(x.min(), ref - 0.001), vcenter=ref, vmax=max(x.max(), ref + 0.001))
        ax.imshow(x, cmap=cmap, norm=norm, aspect="auto")
        ax.set_title(
            f"{title}   ·   A {ref * 100:+.2f} %".replace(".", ","), fontsize=12, weight="bold", pad=12, color="#19384b"
        )
        ax.set_xticks(range(4), [f"{h} séances" for h in WINDOWS])
        ax.set_yticks(range(6), LABELS if ax is axes[0] else [""] * 6)
        ax.tick_params(length=0, pad=8, colors="#25475b")
        ax.spines[:].set_visible(False)
        for (i, j), v in np.ndenumerate(x):
            color = "white" if norm(v) < 0.13 or norm(v) > 0.88 else "#123246"
            ax.text(
                j,
                i,
                f"{100 * v:+.2f} %".replace(".", ","),
                ha="center",
                va="center",
                color=color,
                fontsize=10,
                weight="bold" if j == 1 else "normal",
            )
    fig.text(
        0.5,
        0.025,
        "Le vert indique une amélioration par rapport à A (E62-F), l’orange une dégradation. La durée principale figure en gras.",
        ha="center",
        fontsize=10,
        color="#35546a",
    )
    fig.savefig(DOC / "e64.png", dpi=130)
    core.plt.close(fig)


SIP_BARS = audit.SIP.with_name("sip-bars.parquet")


def verify_crossing(runs):
    log = pd.read_csv(DOC / "crossings.csv").set_index("arm")
    moves = log.loc[log.crossings.ne(0), "details"].to_dict()
    if moves != {"D20": "[('2026-05-05', 'STRL')]"} or log.crossings.sum() != 1:
        raise ValueError(f"Recheck held price movements: {moves}")
    event = "2026-05-05"
    before = "2026-05-04"

    def bars(path):
        x = pd.read_parquet(path, filters=[("symbol", "=", "STRL")])
        return x.set_index("date").loc[pd.to_datetime([before, event]), ["open", "high", "low", "close"]]

    np.testing.assert_allclose(bars(OUT / "bars.parquet"), bars(SIP_BARS), rtol=0, atol=0.001)
    with patch.multiple(engine, DOC=DOC, OUT=OUT), patch.object(engine.replay, "OUT", OUT):
        m, dates, _ = engine.market()
        days, changes = engine.replay.prepare(m, "D20", dates)
    if m.quality[event, "STRL"] != "FULL":
        raise ValueError("Missing intraday confirmation")
    details = []
    subset = runs[(runs.arm == "D20") & (runs.start <= before) & (runs["last"] >= event)]
    for row in subset.itertuples():
        span = engine.replay.reset(days[row.offset : dates.get_loc(pd.Timestamp(row.last))])
        with engine.audit_settlement(m, pilot := set()):
            guide = engine.replay.base.guides(span, changes)
        seq = [{s: w for s, (w, _) in g.items()} for g in guide]
        with engine.audit_settlement(m, account := set()):
            out, orders, _ = engine.replay.record(span, seq, row.arm, row.period, row.bp, row.offset)
        np.testing.assert_allclose(out["end"], row.end, rtol=0, atol=1e-6)
        if not (pilot or account):
            continue
        sales = [o for o in orders if o["symbol"] == "STRL" and o["day"] == event and "pnl" in o]
        if bool(account) != bool(sales):
            raise ValueError("Review STRL holdings")
        details.append(
            {
                "period": row.period,
                "start": row.start,
                "last": row.last,
                "bp": row.bp,
                "pilot": bool(pilot),
                "account": bool(account),
                **(sales[0] if sales else {}),
            }
        )
    if not details:
        raise ValueError("Cannot reproduce crossing")
    pd.DataFrame(details).to_csv(DOC / "crossing_detail.csv", index=False)


def review():
    old = json.loads((prior.DOC / "manifest.json").read_bytes())["sha256"]
    parents = [Path(f) for f in old if f.endswith(".py")] + [
        prior.RANKS,
        audit.SIP,
        *(prior.DOC / (name + ".csv") for name in ("trajectories", "accounts", "selections", "equity")),
        *(prior.OUT / (arm + ".parquet") for arm in CONTROLS.values()),
    ]
    if any(digest(f) != old[f.as_posix()] for f in parents):
        raise ValueError("Upstream sources changed")
    slates = pd.read_csv(DOC / "selections.csv")
    omitted = pd.read_csv(DOC / "omissions.csv")
    with patch.multiple(core, DOC=DOC, OUT=OUT, ARMS=ARMS), patch.multiple(audit, DOC=DOC, OUT=OUT):
        runs = core.collect("runs")
        equity = core.collect("equity")
        trades = audit.trades(slates)
        reference_check = core.decision(runs, core.sensitivity(runs))
    if len(runs) != 150 * len(ARMS) or len(equity) != 198 * len(ARMS) or len(omitted) != 146:
        raise ValueError("Incomplete simulation grid")
    verify_crossing(runs)
    panels, checks = [], {}
    for control in CONTROLS:
        metrics, checks[control] = comparisons(runs, omitted, control)
        panels.append(metrics)
    if checks["A"] != reference_check:
        raise ValueError("Inconsistent robustness test")
    matched = pd.concat(panels, ignore_index=True)
    table = panels[0].set_index("arm")
    summary = table.join(impact(trades, slates).set_index("arm"))
    main = runs[runs.period.eq("continuous") & runs.bp.eq(8)].set_index("arm")
    np.testing.assert_array_equal(main.loc[list(ARMS), "buys"], summary.buys)
    summary["exposure"] = main.exposure
    summary["gap_same_horizon"] = [
        np.nan if a == "A" else table.at[a, "continuous8"] - table.at["B" + a[1:], "continuous8"] for a in ARMS
    ]
    for name, frame in (
        ("accounts", runs),
        ("equity", equity),
        ("trades", trades),
        ("comparisons", matched),
        ("summary", summary.reset_index()),
    ):
        frame.to_csv(DOC / (name + ".csv"), index=False)
    chart(table)
    files = [
        SIP_BARS,
        *parents,
        *Path("scripts/research").glob("us_e64_*.py"),
        Path("tests/test_us_e64_oracle.py"),
        prior.src.e49.ROOT / "protocol.json",
        DOC / "protocole.md",
        DOC / "e64.png",
        *DOC.glob("*.csv"),
        *OUT.glob("*.parquet"),
        OUT / "tape.npz",
        OUT / "quality.csv",
    ]
    result = {"batch": prior.src.e49.BATCH, "checks": checks, "sha256": {f.as_posix(): digest(f) for f in files}}
    (DOC / "manifest.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print({k: [arm for arm, data in v.items() if data["eligible"]] for k, v in checks.items()})


if __name__ == "__main__":
    review()
