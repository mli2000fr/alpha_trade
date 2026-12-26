"""Audit E25 cohorts, closed trades, calendar returns, controls and reproducibility."""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.ticker import PercentFormatter, StrMethodFormatter
from sklearn.metrics import roc_auc_score

from modelFactory.oracle.security_continuity import DEFAULT_REGISTRY_PATH
from scripts.research.us_e19_review import periods
from scripts.research.us_e25_fondamentaux import MODELS, TARGETS
from scripts.research.us_e25_portfolio import DOC, FEES, FILTERS, OUT, bootstrap, h
from scripts.research.us_e25_sec import CACHE


def cohorts(scores, purchases):
    rows, quality = [], []
    for name, v in [
        ("oracle", scores),
        ("selected", scores[scores.selected]),
        ("bought8", purchases[purchases.bp.eq(8)]),
    ]:
        z = v[v.correction & v.valid & v.known.notna() & v.net.notna()]
        assert z[TARGETS].notna().all().all()
        for period, g in [("all", z), *z.groupby(z.date.dt.year)]:
            for group, x in g.groupby("group"):
                rows.append(
                    {
                        "sample": name,
                        "period": period,
                        "group": group,
                        "n": len(x),
                        "symbols": x.symbol.nunique(),
                        "dates": x.date.nunique(),
                        **x[[*TARGETS, "net"]].mean().to_dict(),
                    }
                )
            m = g[g.eligible]
            for model in MODELS:
                for t in TARGETS:
                    y = m[t]
                    pred = m[model + "_" + t]
                    quality.append(
                        {
                            "sample": name,
                            "period": period,
                            "model": model,
                            "target": t,
                            "n": len(y),
                            "rate": y.mean(),
                            "auc": roc_auc_score(y, pred) if y.nunique() == 2 else None,
                            "brier": ((y - pred) ** 2).mean(),
                        }
                    )
    pd.DataFrame(quality).to_csv(DOC / "predictions.csv", index=False)
    pd.DataFrame(rows).to_csv(DOC / "cohorts.csv", index=False)
    closed = []
    for bp, g in purchases.groupby("bp"):
        for period, x in [("all", g), *g.groupby(g.date.dt.year)]:
            for flag in FILTERS:
                a = x[x[flag]]
                y = a[a.pnl.notna()]
                closed.append(
                    {
                        "bp": bp,
                        "period": period,
                        "filter": flag,
                        "flagged": len(a),
                        "closed": len(y),
                        "early": (y.reason.str.startswith("STOP") & y.holding_days.lt(3)).sum(),
                        "large": y.pnl.ge(0.15 * y.qty * y.entry_price).sum(),
                        "wins": y.pnl.gt(0).sum(),
                        "losses": y.pnl.clip(upper=0).sum(),
                        "profits": y.pnl.clip(lower=0).sum(),
                        "net": y.pnl.sum(),
                    }
                )
    pd.DataFrame(closed).to_csv(DOC / "fixed.csv", index=False)


def graph(nav):
    fig, (ax, bx) = plt.subplots(2, 1, figsize=(10, 6.6), height_ratios=[1.8, 1], layout="constrained")
    colors = ["#264666", "#c05034", "#008272"]
    for key, label, color in zip(
        ["reference_8", "combined_8", "accounts_half_8"],
        ["B29", "Veto combiné", "Comptes seuls, mi-taille"],
        colors,
        strict=True,
    ):
        x = nav[key]
        ax.plot(x.index, x, label=label, color=color, lw=1.5)
        z = x.loc["2024-11-27":"2025-06-30"]
        bx.plot(z.index, z / z.iloc[0] - 1, color=color, lw=1.6)
    for a in [ax, bx]:
        a.spines[["top", "right", "left"]].set_visible(False)
        a.grid(axis="y", alpha=0.22)
        a.margins(x=0.01)
    ax.legend(loc="upper left", frameon=False)
    ax.yaxis.set_major_formatter(StrMethodFormatter("{x:,.0f} $"))
    ax.set_title("E25   •   Capital simulé aux clôtures, frais de 0,08 % par côté", loc="left", weight="bold")
    bx.set_title("Évolution depuis la clôture du 27 novembre 2024", loc="left", weight="bold")
    bx.yaxis.set_major_formatter(PercentFormatter(1, 0))
    bx.axvline(pd.Timestamp("2025-04-08"), ls=":", color="#748090")
    bx.axhline(0, color="#748090", lw=0.8)
    bx.set_xticks(
        pd.to_datetime(
            ["2024-12-02", "2025-01-02", "2025-02-03", "2025-03-03", "2025-04-08", "2025-05-01", "2025-06-02"]
        ),
        ["Déc. 24", "Janv. 25", "Févr.", "Mars", "8 avril", "Mai", "Juin"],
    )
    fig.savefig(DOC / "e25.png", dpi=135)
    plt.close(fig)


def review():
    scores = pd.read_parquet(OUT / "scores.parquet")
    purchases = pd.read_parquet(OUT / "purchases.parquet")
    reports = pd.read_parquet(OUT / "reports.parquet")
    portfolio = pd.read_csv(DOC / "portfolios.csv")
    fits = pd.read_csv(DOC / "fits.csv", parse_dates=["known"])
    assert len(fits) == 45 and fits.known.dt.year.lt(fits.year).all()
    assert not scores.duplicated(["symbol", "date"]).any()
    assert scores.loc[scores.eligible, "age"].between(1, 130).all()
    assert not scores.loc[~scores.eligible, FILTERS].any().any()
    assert not reports.dropna(subset=["sales"]).duplicated(["symbol", "accn"]).any()
    cohorts(scores, purchases)
    nav = pd.read_csv(OUT / "equity.csv", index_col=0, parse_dates=[0]).loc["2022-01-03":]
    graph(nav)
    rows = []
    for period, index in periods(nav.index[1:]):
        start = index[0] if period in ("decline", "cycle", "rebound") else nav.index[nav.index.get_loc(index[0]) - 1]
        rows.append(
            {"period": period, "base": start, "end": index[-1], **(nav.loc[index[-1]] / nav.loc[start] - 1).to_dict()}
        )
    pd.DataFrame(rows).to_csv(DOC / "periods.csv", index=False)
    ret = nav.pct_change().iloc[1:]
    diff = pd.DataFrame(
        {
            f"{name}_{bp}": ret[f"{name}_{bp}"] - ret[f"reference_{bp}"]
            for name in portfolio.arm.unique()
            if name != "reference"
            for bp in FEES
        }
    )
    bootstrap(diff, 20).to_csv(DOC / "exploratory.csv", index=False)
    tests = pd.read_csv(DOC / "bootstrap.csv")
    checks = {"positive_tests": bool(tests[tests.block.eq(20)].passed.all())}
    for bp, z in portfolio.groupby("bp"):
        p = z.set_index("arm")
        a = p.loc["combined"]
        b = p.loc["reference"]
        checks[str(bp)] = {
            "capital": bool(a.end > max(b.end, p.at["path", "end"])),
            "drawdown": bool(a.intraday_dd >= b.intraday_dd),
            "exposure": bool(abs(a.exposure - b.exposure) < 0.02),
            "large": bool(a.large >= 0.95 * b.large),
            "impact": bool(purchases.loc[purchases.bp.eq(bp), "combined"].sum() >= 50),
        }
    passed = checks["positive_tests"] and all(all(checks[str(bp)].values()) for bp in FEES)
    paths = [
        *sorted(Path("scripts/research").glob("us_e25_*.py")),
        Path("tests/test_us_e25_fondamentaux.py"),
        Path(DEFAULT_REGISTRY_PATH),
        CACHE / "company_tickers.json",
        h.DOC / "manifest.json",
        h.OUT / "candidates.parquet",
        h.OUT / "equity.csv",
        DOC / "protocole.md",
        DOC / "e25.png",
        *sorted(DOC.glob("*.csv")),
        *sorted(OUT.glob("*.*")),
    ]
    audit = {
        "passed": passed,
        "criteria": checks,
        "closed": int(portfolio.closed.sum()),
        "scores": len(scores),
        "eligible": int(scores.eligible.sum()),
        "hashes": {str(p): h.digest(p) for p in paths},
    }
    (DOC / "manifest.json").write_text(json.dumps(audit, indent=2), encoding="utf-8")


if __name__ == "__main__":
    review()
