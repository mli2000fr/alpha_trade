"""Descriptive dating audit. Run after the E15 replay."""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import lightgbm as lgb
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.ticker import PercentFormatter

from scripts.research.us_e15_fiabilite import DIR, DOC, KEY, MODELS, OUT, TARGETS, digest, old, prev, seal

DEST = DOC / "diagnostic"
START = "2024-11-27"
END = "2025-04-08"


def check():
    seal()
    manifest = json.loads((DOC / "manifest.json").read_bytes())
    for name, value in manifest["hashes"].items():
        if digest(Path(name)) != value:
            raise ValueError(f"Different file {name}")
    v = pd.read_parquet(OUT / "candidates.parquet")
    scores = pd.read_parquet(OUT / "scores.parquet")
    for year in old.YEARS:
        _, test = prev.split(v, year)
        qualified = test[test.valid]
        result = scores[scores.valid & scores.date.dt.year.eq(year)]
        assert qualified.set_index(KEY).index.equals(result.set_index(KEY).index)
        for arm, cols in {**MODELS, "e14": prev.MODELS["e14"]}.items():
            for t in ["win"] if arm == "e14" else TARGETS:
                model = lgb.Booster(model_file=str(OUT / f"{year}_{arm}_{t}.txt"))
                pred = model.predict(qualified[cols].to_numpy(dtype=np.float32), num_threads=4)
                np.testing.assert_allclose(pred, result[arm + "_" + t], rtol=0, atol=1e-10)
    # In the portfolio, "version" denotes the multiplier of that experimental arm.
    # Retrieve the original model fingerprint independently for the rollover audit.
    merged = scores.merge(
        v[[*KEY, "version"]].rename(columns={"version": "model_hash"}), on=KEY, how="left", validate="1:1"
    )
    assert merged.model_hash.str.fullmatch("[0-9a-f]{64}").all()
    return merged


def decline(curves):
    periods = []
    for name, c in curves.items():
        low = c.loc["2025-01":"2025-04"].idxmin()
        for scope, peak in [
            ("historical", c.loc[:low].idxmax()),
            ("local", c.loc["2024-11":"2024-12"].idxmax()),
            ("common", pd.Timestamp(START)),
        ]:
            end = pd.Timestamp(END) if scope == "common" else low
            recovered = c.loc[end:].ge(c[peak])
            periods.append(
                {
                    "series": name,
                    "scope": scope,
                    "peak": peak,
                    "high": c[peak],
                    "trough": end,
                    "low": c[end],
                    "change": c[end] / c[peak] - 1,
                    "recovery": recovered[recovered].index.min(),
                }
            )
    pd.DataFrame(periods).to_csv(DEST / "decline.csv", index=False)


def monthly(curves, d, s, u):
    frame = curves.resample("ME").last().pct_change().loc["2024-08":"2025-06"]
    rows = []
    for day, ret in frame.iterrows():
        month = day.strftime("%Y-%m")
        signals = s[s.date.dt.strftime("%Y-%m") == month]
        orders = u[u.date.dt.strftime("%Y-%m") == month]
        x = d.loc[month]
        assert len(signals) == x.k.sum() and signals.win.sum() == x.wins.sum() and signals.win.notna().all()
        np.testing.assert_allclose(signals.groupby("date").net.mean(), x.basket, atol=1e-10)
        rows.append(
            {
                "month": month,
                **ret.to_dict(),
                "n": len(signals),
                "wins": signals.win.sum(),
                "rate": signals.win.mean(),
                **x[["basket", "oracle", "vs_oracle", "spread", "mature_basket", "mature_spread"]].mean().to_dict(),
                **signals[
                    [
                        "long_probability",
                        "e15_win",
                        "e15_net",
                        "market_outside",
                        "stock_outside",
                        "ticker_bias60",
                        "ticker_gain60",
                        "version_n60",
                        "ticker_n60",
                    ]
                ]
                .mean()
                .to_dict(),
                "min_forecast": signals.e15_net.min(),
                "picks_scaled": signals.e15.lt(1).sum(),
                "buys": len(orders),
                "buys_scaled": orders.e15.lt(1).sum(),
                "min_buy_forecast": orders.e15_net.min(),
                "buys_scaled_lost": (orders.e15.lt(1) & orders.realized.lt(0)).sum(),
            }
        )
    result = pd.DataFrame(rows).set_index("month")
    result.to_csv(DEST / "months.csv")
    return result


def observations(s, u, d):
    for col in ("basket", "spread", "vs_oracle"):
        np.testing.assert_allclose(d[col].shift(11).rolling(20, min_periods=12).mean(), d["mature_" + col], atol=1e-10)
    s = s.copy()
    s["has_version"] = s.version_n60.gt(0)
    s["has_ticker"] = s.ticker_n60.gt(0)
    z = s.groupby("date").agg(
        n=("symbol", "size"),
        known_version=("has_version", "sum"),
        known_ticker=("has_ticker", "sum"),
        version_n=("version_n60", "mean"),
        ticker_n=("ticker_n60", "mean"),
        last_cal=("cal_end", "max"),
    )
    q = d[
        ["most_recent_signal", "basket", "vs_oracle", "spread", "mature_basket", "mature_vs_oracle", "mature_spread"]
    ].join(z)
    q["retrospective"] = d.basket.rolling(20, min_periods=12).mean()
    q.loc["2024-08":"2025-06"].to_csv(DEST / "daily.csv")
    rows = []
    for scope, frame in [("picks", s), ("buys", u)]:
        v = frame[frame.valid & frame.net.notna()]
        for period, w in [
            ("all", v),
            ("2024-12", v[v.date.dt.strftime("%Y-%m") == "2024-12"]),
            ("2025Q1", v[v.date.dt.to_period("Q") == "2025Q1"]),
        ]:
            for label, sample in [("all", w), ("around_75", w[w.long_probability.between(0.725, 0.775)])]:
                rows.append(
                    dict(
                        scope=scope,
                        period=period,
                        group=label,
                        n=len(sample),
                        symbols=sample.identity.nunique(),
                        sessions=sample.date.nunique(),
                        **sample[
                            [
                                "win",
                                "net",
                                "long_probability",
                                "e14_win",
                                "e15_win",
                                "e15_net",
                                "fit_rows",
                                "calibration_rows",
                            ]
                        ]
                        .mean()
                        .to_dict(),
                    )
                )
    pd.DataFrame(rows).to_csv(DEST / "calibration.csv", index=False)
    turnover = []
    for col in ("identity", "model_hash"):
        dec = set(s[s.date.dt.strftime("%Y-%m") == "2024-12"][col])
        jan = set(s[s.date.dt.strftime("%Y-%m") == "2025-01"][col])
        turnover.append({"key": col, "dec": len(dec), "jan": len(jan), "common": len(dec & jan)})
    pd.DataFrame(turnover).to_csv(DEST / "turnover.csv", index=False)


def plot(curves, monthly):
    fig, (ax, bx) = plt.subplots(2, 1, figsize=(11, 6.6), height_ratios=[1.55, 1], layout="constrained")
    colors = ["#174569", "#078377", "#985522"]
    for a in [ax, bx]:
        a.spines[:].set_visible(False)
        a.grid(axis="y", color="#e2e8ee")
        a.set_axisbelow(True)
        a.yaxis.set_major_formatter(PercentFormatter(1, 0))
        a.tick_params(length=0, pad=6)
    labels = ["Août 24", "Sept.", "Oct.", "Nov.", "Déc.", "Janv. 25", "Févr.", "Mars", "Avril", "Mai", "Juin"]
    for col, name, color in zip(curves, ["Portefeuille B29", "E15", "SPY (cours)"], colors, strict=True):
        x = curves[col].loc["2024-08":"2025-06"] / curves.at[START, col] - 1
        ax.plot(x.index, x, label=name, color=color, lw=2, ls="--" if col == "e15" else "-")
    ax.set_xticks(pd.date_range("2024-08-01", periods=11, freq="MS"), labels)
    ax.axhline(0, color="#697580", lw=0.8)
    ax.legend(loc="lower left", frameon=False)
    ax.set_title("Variation depuis la clôture du 27 novembre 2024", loc="left", weight="bold", pad=12)
    for date, name in [(START, "27 nov."), (END, "8 avril")]:
        ax.axvline(pd.Timestamp(date), color="#697580", ls=":", lw=1)
        ax.text(pd.Timestamp(date), 0.95, " " + name, transform=ax.get_xaxis_transform(), va="top")
    bars = bx.bar(
        labels,
        monthly.rate,
        color=["#b54a3d" if "2024-12" <= m <= "2025-03" else colors[0] for m in monthly.index],
        width=0.65,
    )
    bx.bar_label(bars, labels=[f"{v:.1%}".replace(".", ",") for v in monthly.rate], padding=4)
    bx.set_ylim(0, monthly.rate.max() * 1.23)
    bx.set_title("Signaux LONG gagnants par mois de décision", loc="left", weight="bold", pad=10)
    fig.text(
        0.01,
        -0.035,
        "B29 et E15 simulés avec 8 pb par côté. Résultat des signaux connu à J + 11. Un titre peut apparaître plusieurs jours.",
        color="#344553",
        fontsize=10,
    )
    fig.savefig(DEST / "periode.png", dpi=125, bbox_inches="tight")
    plt.close(fig)


def main():
    s = check()
    DEST.mkdir(exist_ok=True)
    u = pd.read_csv(OUT / "buys.csv", parse_dates=["date"])
    d = pd.read_csv(DIR[10] / "daily.csv", index_col=0, parse_dates=[0])
    curves = pd.read_csv(OUT / "equity.csv", index_col=0, parse_dates=[0])[["reference_8", "e15_8"]]
    curves.columns = ["b29", "e15"]
    curves["spy"] = pd.read_parquet(old.E9 / "benchmark.parquet").set_index("date").close
    assert not curves.isna().any().any()
    decline(curves)
    observations(s, u, d)
    months = monthly(curves, d, s, u)
    plot(curves, months)
    files = [*DEST.glob("*.csv"), DEST / "periode.png", Path(__file__), DOC / "manifest.json"]
    (DEST / "checks.json").write_text(
        json.dumps({p.resolve().relative_to(prev.audit.ROOT).as_posix(): digest(p) for p in files}, indent=2)
    )


if __name__ == "__main__":
    main()
