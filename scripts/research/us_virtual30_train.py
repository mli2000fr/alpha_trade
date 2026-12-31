"""Rebuild historical E80/E83 pilots using matured labels only, outside serving."""

import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

OUT = Path("artifacts/research/us_virtual30_2021_2026")
DOC = Path("doc/backtesting/us_virtual30_2021_2026")
ROOTS = {p.parent.name[-6:]: p for p in Path("artifacts/models").glob("*202612*/oracle_path")}
PANEL = OUT / "panel"


def chunk(i):
    dest = PANEL / f"{i:04d}.parquet"
    if dest.exists():
        return
    from common.daily_bar_sources import select_daily_bars
    from modelFactory.oracle.security_continuity import load_security_discontinuities
    from modelFactory.oracle_path import directional
    from scripts.research import us_e80_panel as p

    benchmark = pd.read_parquet(OUT / "spy.parquet")
    cal = pd.DatetimeIndex(benchmark.date)
    cfg = directional.Settings(horizon_sessions=10)
    breaks = load_security_discontinuities()
    splits = pd.read_csv(p.SPLITS, parse_dates=["event_ex_date"]).groupby("symbol").event_ex_date.unique().to_dict()
    parts = []
    raw = []
    for r in ["bc4fd1", "7c13c0", "2320eb"]:
        frame = pd.read_parquet(ROOTS[r] / f"chunks/{i:04d}/bars.parquet")
        names = json.loads((ROOTS[r] / f"chunks/{i:04d}/done.json").read_bytes())["symbols"]
        assert set(frame.symbol.unique()) <= set(names)
        raw.append(frame)
    bars = pd.concat(raw).drop_duplicates(["symbol", "date", "data_source"], keep="last")
    for s, g in bars.groupby("symbol", observed=True):
        if s in ("SATS", "EXPI") or len(g) < 252:
            continue
        g = select_daily_bars(g.copy()).sort_values("date")
        f = directional.panels(g, benchmark, cal, feature_mode="compact_volatility")
        if f.empty:
            continue
        events = breaks.get(s, ())
        y = directional.labels(g, cal, cfg, events, include_net=True)
        for ex in splits.get(s, ()):
            y.loc[(y.date < ex) & (y.available >= ex), ["net", "long"]] = np.nan
        x = f.set_index("date").reindex(cal).join(y.set_index("date")[["available", "long", "net"]])
        for ev in events:
            x.loc[(cal > ev.last_predecessor_date) & (cal < ev.first_successor_date + pd.offsets.BDay(252)), :] = np.nan
        parts.append(p.personal(x).dropna(subset=["symbol"]).rename_axis("date").reset_index())
    result = pd.concat(parts, ignore_index=True)
    result[p.BASE + p.LOCAL] = result[p.BASE + p.LOCAL].astype("float32")
    result.to_parquet(dest.with_suffix(".tmp"), index=False)
    dest.with_suffix(".tmp").replace(dest)


def assemble():
    PANEL.mkdir(parents=True, exist_ok=True)
    spy = pd.concat(
        [pd.read_parquet(ROOTS[r] / "directional/benchmark.parquet") for r in ("bc4fd1", "7c13c0", "2320eb")]
    )
    spy.drop_duplicates("date", keep="last").sort_values("date").to_parquet(OUT / "spy.parquet", index=False)
    with ProcessPoolExecutor(max_workers=7) as pool:
        for i, _ in enumerate(pool.map(chunk, range(72))):
            if i % 5 == 0:
                print("panel", i, flush=True)


def train(year):
    import lightgbm as lgb

    from scripts.research.us_e80_panel import BASE, LOCAL

    target = OUT / str(year)
    target.mkdir(exist_ok=True)
    if (target / "checks.json").exists():
        return
    cutoff = pd.Timestamp(f"{year}-01-01")
    start = pd.Timestamp(f"{year - 6}-01-01")
    tr = pd.read_parquet(PANEL, filters=[("available", "<", cutoff), ("date", ">=", start)]).dropna(subset=["long"])
    assert (
        tr.available.max() < cutoff and (tr.date < tr.available).all() and not tr.duplicated(["symbol", "date"]).any()
    )
    print("training", year, len(tr), tr.available.max(), flush=True)
    universe = sorted(json.loads((ROOTS["f84316"] / "protocol.json").read_bytes())["universe"])

    def fit(name, frame, cols):
        file = target / (name + ".txt")
        if file.exists():
            return
        model = lgb.LGBMClassifier(
            n_estimators=100,
            learning_rate=0.05,
            num_leaves=15,
            min_child_samples=500,
            reg_lambda=10,
            deterministic=True,
            force_col_wise=True,
            random_state=80,
            n_jobs=4,
            verbosity=-1,
        )
        model.fit(frame[cols], frame.long)
        model.booster_.save_model(str(file.with_suffix(".tmp")))
        file.with_suffix(".tmp").replace(file)

    fit("C", tr, BASE + LOCAL)
    groups = {}
    for seed in range(81, 86):
        name = f"R{seed}"
        groups[name] = dict(
            zip(
                universe,
                np.random.default_rng(seed).permutation(np.arange(len(universe)) % 6 + 1).tolist(),
                strict=True,
            )
        )
        g = tr.symbol.map(groups[name])
        assert g.notna().all()
        for j in range(1, 7):
            fit(f"{name}_{j}", tr[g == j], BASE)
        print(year, name, flush=True)
    (target / "groups.json").write_text(json.dumps(groups))
    (target / "checks.json").write_text(
        json.dumps({"year": year, "n": len(tr), "start": str(tr.date.min()), "last": str(tr.available.max())})
    )


if __name__ == "__main__":
    assemble()
    with ProcessPoolExecutor(max_workers=2) as pool:
        list(pool.map(train, range(2021, 2026)))
