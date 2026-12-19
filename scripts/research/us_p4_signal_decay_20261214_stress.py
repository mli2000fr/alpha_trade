"""Additional sizing robustness checks against the existing P1-A and P2 archive."""

from unittest.mock import patch

import pandas as pd

from scripts.research.us_p4_signal_decay_20261214 import BASE, OUT, read, runner


def run():
    m = runner.load_market()
    refs = pd.read_csv(BASE / "sensitivity.csv")
    direct = pd.read_csv(OUT / "results.csv")
    records = []
    for profile in ["P1A", "P2"]:
        p2 = profile == "P2"
        g = read("ranked" if p2 else "original")
        t = pd.read_parquet(OUT / (profile + "-targets.parquet"))
        subset = t[t.stock]
        half = set(zip(subset.session, subset.symbol, strict=True))
        guide = [
            {s: wt * (0.5 if (j, s) in half else 1.0) for s, wt in basket.items()}
            for j, basket in enumerate(runner.guide(m, g, p2))
        ]
        ref = refs[refs.rule.eq("both" if p2 else "baseline")]
        assert len(ref) == 147 and not ref.duplicated(["initial", "fee_bp"]).any()
        for row in ref.itertuples():
            k, bp = row.initial, row.fee_bp
            with patch.object(runner.st, "FEE", bp / 10000):
                info, tr, bu, curve, daily, _ = runner.st.simulate(m, "T3", k, "mirror5", guide)
            if k == 4000:
                info.update(runner.p1.stress.audit(m, bu, tr, daily, curve, k))
            for v in direct[(direct.profile == profile) & direct.fee_bp.eq(bp) & direct.initial.eq(k)].itertuples():
                if v.rule == "base":
                    assert abs(row.final - v.final) < 1.0e-6 and abs(row.dd_pct - v.dd_pct) < 1.0e-6
                if v.rule == "stock":
                    assert abs(info["final"] - v.final) < 1.0e-6 and abs(info["dd_pct"] - v.dd_pct) < 1.0e-6
            records.append(
                {
                    "profile": profile,
                    "initial": k,
                    "bp": bp,
                    "ret": info["return_pct"],
                    "dd": info["dd_pct"],
                    "delta_ret": info["return_pct"] - row.return_pct,
                    "delta_dd": info["dd_pct"] - row.dd_pct,
                    "retain90": info["return_pct"] >= 0.9 * row.return_pct,
                    "day_low": info.get("day_low"),
                    "day_low_ref": row.day_low,
                }
            )
        print(profile, len(records), flush=True)
    table = pd.DataFrame(records)
    table.to_csv(OUT / "robustness.csv", index=False)
    print(
        table.assign(better=table.delta_dd.gt(0) & table.delta_ret.gt(0), meets=table.retain90 & table.delta_dd.gt(0))
        .groupby(["profile", "bp"])
        .agg(dd=("delta_dd", "median"), net=("delta_ret", "median"), better=("better", "sum"), meets=("meets", "sum"))
        .round(2)
    )
    print(table[table.initial.eq(4000)].round(2).to_string(index=False))


if __name__ == "__main__":
    run()
