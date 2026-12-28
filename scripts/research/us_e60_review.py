"""Audit E60 with independent portfolios, matched baskets and paired dates."""

import json
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter

from scripts.research.us_e60_regimes import DATA, DOC, FEE, MODES, OUT, PANEL, prev


def baskets():
    raw = json.loads((OUT / "plans.json").read_bytes())
    # Only use known-at-selection lists. Score complete, matched cohorts ex post.
    decisions = []
    for stamp, regime, plans in zip(raw["dates"], raw["regimes"], raw["plans"], strict=True):
        today = plans[regime]
        for mode in MODES:
            decisions.extend((stamp, regime, mode, s) for s in today[mode])
    names = pd.DataFrame(decisions, columns=["date", "regime", "mode", "symbol"])
    names.date = pd.to_datetime(names.date)
    labels = pd.read_parquet(PANEL, columns=["date", "symbol", "net", "available", "long_probability"])
    x = names.merge(labels, on=prev.KEY, how="left", validate="m:1")
    g = x.groupby(["date", "mode"]).net
    matched = g.mean().where(g.count() == g.size()).unstack()
    results = []
    for mode in MODES[1:]:
        pair = matched[["usual", mode]].dropna()
        gap = pair[mode] - pair.usual
        lo, hi = prev.contrast(pair.reindex(pd.to_datetime(raw["dates"])))
        results.append(
            {
                "mode": mode,
                "dates": len(pair),
                "usual": pair.usual.mean(),
                "other": pair[mode].mean(),
                "gap": gap.mean(),
                "lo": lo,
                "hi": hi,
            }
        )
    pd.DataFrame(results).to_csv(DOC / "baskets.csv", index=False)
    orders = pd.read_csv(OUT / "orders.csv")
    buys = orders[orders.reason.eq("OPEN") & orders.bp.eq(8) & orders["mode"].isin(MODES)].copy()
    nav = pd.read_csv(DOC / "equity.csv")
    buys["date"] = pd.to_datetime(buys.day.map(dict(zip(nav.date.iloc[1:], nav.date.iloc[:-1], strict=True))))
    purchases = buys.merge(x, on=["date", "mode", "symbol"], how="left", validate="1:1")
    if purchases.regime.isna().any():
        raise ValueError("Unplanned execution")
    old = x[x["mode"].eq("usual")].set_index(prev.KEY).index
    purchases["new"] = ~purchases.set_index(prev.KEY).index.isin(old)
    purchases["weak"] = purchases.long_probability.le(0.5)
    purchases["missing"] = purchases.long_probability.isna()
    purchases.groupby(["mode", "regime"]).agg(
        buys=("day", "size"), outside=("new", "sum"), weak=("weak", "sum"), missing=("missing", "sum")
    ).to_csv(DOC / "buys.csv")


def chart():
    nav = pd.read_csv(DOC / "equity.csv", index_col="date", parse_dates=True)
    daily = pd.read_csv(DOC / "daily.csv", index_col="date", parse_dates=True).loc["2024-11":"2025-04"]
    fig, (a, b) = plt.subplots(2, 1, figsize=(11, 7.8), layout="constrained", height_ratios=[1, 1.35])
    fig.suptitle(
        "E60   /   Quand le classement LONG perd-il son avantage ?", fontsize=17, color="#132c43", weight="bold"
    )
    for ax in (a, b):
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0, pad=6, colors="#425469")
        ax.grid(axis="y", color="#e2e8ee", lw=0.8)
        ax.set_axisbelow(True)
        ax.margins(x=0.01)
    a.set_title(
        "Écart futur entre les dix premiers et les dix derniers scores LONG, sur dix sélections", loc="left", pad=10
    )
    a.axhline(0, color="#4a5865", lw=1, ls="--")
    a.plot(daily.index, daily.next10, lw=1, color="#9ba5b2")
    for status, title, color in [
        ("normal", "Normal", "#027568"),
        ("degraded", "Dégradé", "#d48818"),
        ("inverted", "Inversé", "#c3334b"),
    ]:
        v = daily[daily.regime.eq(status)]
        a.scatter(v.index, v.next10, s=24, color=color, label=title, zorder=3)
    a.set_xticks(
        daily.groupby(daily.index.to_period("M")).head(1).index,
        ["Nov. 2024", "Déc.", "Janv. 2025", "Févr.", "Mars", "Avr."],
    )
    a.yaxis.set_major_formatter(PercentFormatter(1, decimals=0))
    a.legend(
        title="Régime détecté à la clôture du signal",
        ncol=3,
        loc="upper center",
        bbox_to_anchor=(0.5, -0.10),
        frameon=False,
    )
    b.set_title(
        "Portefeuilles sur le groupe Oracle élargi   ·   Capital en milliers de dollars   ·   Frais de 0,08 % par côté",
        loc="left",
        pad=10,
    )
    for k, title, c in [
        ("usual", "LONG habituel", "#576275"),
        ("gradual", "Progressif", "#007c70"),
        ("oracle", "Retour à Oracle", "#d48818"),
        ("reverse", "Inversion", "#a93f5d"),
    ]:
        b.plot(nav.index, nav[k + "_8"] / 1000, label=title, color=c, lw=2.2 if k == "gradual" else 1.4)
    b.axhline(100, color="#4a5865", lw=1, ls="--")
    b.set_xticks(nav.groupby(nav.index.year).head(1).index, [str(y) for y in range(2022, 2027)])
    b.legend(ncol=4, loc="upper center", bbox_to_anchor=(0.5, -0.08), frameon=False)
    fig.savefig(DOC / "e60.png", dpi=122)
    plt.close(fig)


def review():
    baskets()
    chart()
    a = pd.read_csv(DOC / "accounts.csv")
    restricted = pd.read_csv(DOC / "restricted.csv").set_index(["arm", "bp"])
    detection = json.loads((DOC / "detection.json").read_bytes())
    base = a[(a.period == "full") & a.offset.eq(0)].set_index(["mode", "bp"])
    assert len(base) == 12 and len(a) == 129
    extra = pd.read_csv(DOC / "sensitivity.csv")
    checks = {}
    for mode in MODES[1:]:
        random = a[a["mode"].eq(mode) & a.offset.gt(0)]
        assert len(random) == 29
        count = int(random.end.lt(base.at[(mode, 8), "end"]).sum())
        checks[mode] = {"better_than_shifts": count, "detection": detection["passed"], "timing": count >= 28}
        for bp in FEE:
            x = base.loc[(mode, bp), :]
            y = base.loc[("usual", bp), :]
            checks[mode][f"daily_{bp}"] = bool(x.end > y.end and x.dd >= y.dd)
            checks[mode][f"restricted_{bp}"] = bool(
                restricted.at[(mode, bp), "end"] > restricted.at[("usual", bp), "end"]
            )
        checks[mode]["eligible"] = all(checks[mode].values())
    for k in ("usual", "gradual"):
        for bp in FEE:
            r = extra[extra["mode"].eq(k) & extra.start.eq(0) & extra.bp.eq(bp) & extra.excluded.isna()]
            np.testing.assert_allclose(r.end.item(), base.at[(k, bp), "end"], atol=1e-6, rtol=0)
    files = [
        *Path("scripts/research").glob("us_e60_*.py"),
        Path("tests/test_us_e60_regimes.py"),
        PANEL,
        prev.CANDIDATES,
        prev.COHORTS,
        prev.DOC / "equity.csv",
        Path("scripts/research/us_e59_confiance.py"),
        Path("backtesting/winner_pilot_book.py"),
        Path("backtesting/winner_mixed.py"),
        *(DATA / (v + ".parquet") for v in ("open", "low", "close")),
        DOC / "protocole.md",
        DOC / "complement.md",
        OUT / "plans.json",
        OUT / "orders.csv",
        *DOC.glob("*.csv"),
        DOC / "detection.json",
        DOC / "e60.png",
    ]
    (DOC / "manifest.json").write_text(
        json.dumps({"checks": checks, "sha256": {f.as_posix(): prev.digest(f) for f in files}}, indent=2),
        encoding="utf-8",
    )
    print(checks)


if __name__ == "__main__":
    review()
