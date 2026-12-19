"""Aggregate completed experiments and compare pairs of daily paths."""

import numpy as np
import pandas as pd

from scripts.research.us_p2_joint_20261213_report import OUT, chart


def block_diagnostic(a, b, block=20):
    # Circular block bootstrap of fixed pairs, not a resimulation of trading decisions.
    delta = np.diff(np.log(np.r_[4000.0, b])) - np.diff(np.log(np.r_[4000.0, a]))
    rng = np.random.default_rng(20261214)
    n = len(delta)
    stats = []
    for _ in range(50):
        starts = rng.integers(0, n, (200, (n + block - 1) // block, 1))
        idx = ((starts + np.arange(block)) % n).reshape(200, -1)[:, :n]
        stats.extend(np.expm1(delta[idx].sum(1) * 252 / n) * 100.0)
    return {
        "block": block,
        "estimate": np.expm1(delta.mean() * 252) * 100,
        "low": np.percentile(stats, 2.5),
        "high": np.percentile(stats, 97.5),
    }


def main():
    report = []
    checks = []
    base = pd.read_parquet(OUT / "baseline/daily.parquet").set_index("date").equity
    assert len(base) == 1443 and base.index.is_unique and base.index.is_monotonic_increasing
    ref = pd.read_csv(OUT / "results.csv").query("initial==4000 and fee_bp==8 and rule=='baseline'").iloc[0]
    for label, folder in [("calibrated", OUT), ("raw", OUT / "uncalibrated-order")]:
        df = pd.read_csv(folder / "results.csv")
        panel = pd.read_csv(folder / "sensitivity.csv")
        assert len(df) == 40 and len(panel) == 588
        assert not panel.duplicated(["rule", "initial", "fee_bp"]).any()
        x = pd.read_csv(folder / "tie-sensitivity.csv")
        assert len(x) == 24
        print(
            label,
            "ties: better return, better DD, both",
            (x.return_pct > ref.return_pct).sum(),
            (x.dd_pct > ref.dd_pct).sum(),
            ((x.return_pct > ref.return_pct) & (x.dd_pct > ref.dd_pct)).sum(),
        )
        signals = pd.read_parquet(folder / "signals.parquet")
        r = signals.groupby("date")[["early", "win", "tail"]].rank()
        composite = r.win + r["tail"] - r.early
        assert signals.groupby("date").score.rank().eq(composite.fillna(0.0).groupby(signals.date).rank()).all()
        for row in df.query("initial==4000 and fee_bp==8").itertuples():
            d = folder / row.rule
            equity = pd.read_parquet(d / "daily.parquet").set_index("date").equity
            assert base.index.equals(equity.index) and abs(equity.iloc[-1] - row.final) < 1.0e-6
            if row.rule == "baseline":
                pd.testing.assert_series_equal(equity, base)
                if label == "raw":
                    continue
            if row.rule == "both":
                for block in (20, 60):
                    checks.append(dict(method=label, **block_diagnostic(base, equity, block)))
            tr = pd.read_parquet(d / "trades.parquet")
            assert len(tr) == row.n and (tr.pnl > 0).sum() == row.winners
            report.append(
                dict(
                    method=label if row.rule != "baseline" else "P1-A",
                    **row._asdict(),
                    net_closed=tr.pnl.sum(),
                    top10_pnl=tr.pnl.nlargest(10).sum(),
                )
            )
    result = pd.DataFrame(report).drop(columns=["Index", "case", "profile"])
    result.to_csv(OUT / "comparison.csv", index=False)
    print(
        result[["method", "rule", "final", "return_pct", "dd_pct", "win_pct", "early", "big", "exposure_pct"]]
        .round(2)
        .to_string(index=False)
    )
    diagnostic = pd.DataFrame(checks)
    print(diagnostic.round(2).to_string(index=False))
    diagnostic.to_csv(OUT / "paired-blocks.csv", index=False)
    chart(combined=True)


if __name__ == "__main__":
    main()
