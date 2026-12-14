"""Paired perturbation of exact ties. No policy selection from the seeds."""

from concurrent.futures import ProcessPoolExecutor

import pandas as pd

from scripts.research import us_p2_joint_20261213_replay as runner


def worker(job):
    folder, seeds = job
    m = runner.load_market()
    sig = pd.read_parquet(folder / "signals.parquet")
    rows = []
    assert runner.st.FEE == 0.0008
    for seed in seeds:
        g = runner.pilot(m, sig, True, tie_seed=seed)
        targets = runner.guide(m, g, True)
        v, *_ = runner.st.simulate(m, "T3", 4000, "mirror5", targets)
        if seed is None:
            df = pd.read_csv(folder / "results.csv")
            ref = df.query("rule=='both' and initial==4000 and fee_bp==8").iloc[0]
            assert abs(v["final"] - ref.final) < 1.0e-6
        else:
            rows.append(dict(v, seed=seed))
    return rows


if __name__ == "__main__":
    with ProcessPoolExecutor(max_workers=4) as pool:
        for folder in [runner.OUT, runner.OUT / "uncalibrated-order"]:
            jobs = [(folder, [None, *range(i, 24, 4)]) for i in range(4)]
            x = pd.DataFrame([row for part in pool.map(worker, jobs) for row in part]).sort_values("seed")
            assert len(x) == 24
            x.to_csv(folder / "tie-sensitivity.csv", index=False)
            print(folder, x[["return_pct", "dd_pct", "win_pct"]].describe().round(2).to_string(), flush=True)
