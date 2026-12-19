"""Post-hoc specificity checks. Random controls use counts from the full year, never deployable."""

import numpy as np
import pandas as pd

from scripts.research.us_p4_signal_decay_20261214 import OUT, read, runner


def run():
    m = runner.load_market()
    f = pd.read_parquet(OUT / "cohorts.parquet")
    src = pd.read_parquet(runner.st.replay.DATA / "signals-B.parquet").rename(columns={"trade_date": "date"})
    z = f.merge(
        src[["date", "symbol", "model_sha256", "long_model_sha256", "long_probability", "oracle_rank"]],
        on=["date", "symbol"],
        validate="1:1",
        suffixes=("", "_src"),
    )
    assert len(z) == len(f)
    z = z.sort_values(["session", "symbol"])
    has = z.B.notna()
    assert has.sum() == 10448 and z.loc[has, "B"].eq(z.loc[has, "long_probability"]).all()
    assert z.loc[has, "oracle_rank"].eq(z.loc[has, "oracle_rank_src"]).all()
    prev = z.groupby("symbol").shift(1)
    z["repeat5"] = (z.session - prev.session).between(1, 5)
    z["same_weights"] = z.long_model_sha256.eq(prev.long_model_sha256) & z.model_sha256.eq(prev.model_sha256)
    z["valid"] = z.repeat5 & z.B.notna() & prev.B.notna()
    z["matched"] = z.stock & z.same_weights
    z["win"] = z.ret.gt(0).where(z.ret.notna()).astype(float)
    ref = pd.read_csv(OUT / "results.csv").query("initial==4000 and fee_bp==8")
    rng = np.random.default_rng(20261214)
    rows = []
    for profile in ["P1A", "P2"]:
        g = read("original" if profile == "P1A" else "ranked")
        t = g[["symbol", "session"]].merge(z, on=["symbol", "session"], validate="1:1")
        assert len(t) == len(g)
        t["year"] = pd.to_datetime(t.day).dt.year
        t.to_parquet(OUT / (profile + "-targets.parquet"), index=False)
        valid = t[t.valid]
        print(profile, "targets", len(t), "incomparable", int((t.stock & ~t.same_weights).sum()), flush=True)
        print(
            valid.groupby("stock").agg(
                net=("ret", "mean"), win=("win", "mean"), sl=("stop2", "mean"), n=("ret", "count")
            )
        )
        targets = runner.guide(m, g, profile == "P2")

        def replay(mask, rule, num, *, t=t, targets=targets, profile=profile):
            half = set(zip(t.loc[mask, "session"], t.loc[mask, "symbol"], strict=True))
            guide = [
                {s: wt * (0.5 if (j, s) in half else 1.0) for s, wt in basket.items()}
                for j, basket in enumerate(targets)
            ]
            v = runner.st.simulate(m, "T3", 4000, "mirror5", guide)[0]
            rows.append(
                {
                    "profile": profile,
                    "rule": rule,
                    "num": num,
                    "ret": v["return_pct"],
                    "dd": v["dd_pct"],
                    "exposure": v["exposure_pct"],
                    "halved": len(half),
                }
            )

        replay(t.matched, "matched", 0)
        replay(t.stock, "stock", 0)
        assert (
            abs(rows[-1]["ret"] - ref.loc[(ref.profile == profile) & ref.rule.eq("stock"), "return_pct"].iloc[0])
            < 1.0e-6
        )
        groups = [(a.index.to_numpy(), int(a.stock.sum())) for _, a in valid.groupby("year")]
        assert sum(count for _, count in groups) == t.stock.sum()
        for i in range(300):
            mask = np.zeros(len(t), dtype=bool)
            for ids, num in groups:
                mask[rng.choice(ids, num, replace=False)] = True
            replay(mask, "random", i)
            if (i + 1) % 100 == 0:
                print(profile, i + 1, flush=True)
                pd.DataFrame(rows).to_csv(OUT / "placebos.csv", index=False)
    for profile, u in pd.DataFrame(rows).groupby("profile"):
        actual = u[u.rule == "stock"].iloc[0]
        r = u[u.rule == "random"]
        print(profile, u[u.rule != "random"].round(3).to_string(index=False), r.median(numeric_only=True))
        print(
            "at least as high return, better DD, both",
            sum(r.ret >= actual.ret),
            sum(r.dd >= actual.dd),
            sum((r.ret >= actual.ret) & (r.dd >= actual.dd)),
        )


if __name__ == "__main__":
    run()
