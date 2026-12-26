"""Calcul sans connexion, ordre, entraînement ni lecture des rendements futurs."""

import numpy as np
import pandas as pd

from .data import cutoff

VERSION = "long-us-v1"
TOP = 20
MIN_UNIVERSE = 50
THRESHOLD = 60
WEIGHTS = {"quality": 0.15, "rebound": 0.35, "risk": 0.35, "context": 0.15}


def latest(x, keys):
    return x.sort_values([*keys, "t", *[k for k in ("id", "run_id") if k in x]]).drop_duplicates(keys, keep="last")


def rank(x):
    return x.rank(pct=True) * 100


def price_features(prior, bars, events):
    rows = latest(bars[bars.d.isin(prior)], ["symbol", "d"])
    last = rows.groupby("symbol").d.max()
    broken = events.groupby("symbol").d.max()
    panels = []
    for age in (1, 2, 3):
        d = prior[-age]
        window = prior[len(prior) - age - 10 : len(prior) - age + 1]
        data = rows[rows.symbol.isin(last[last == d].index) & rows.d.isin(window)]
        close = data.pivot(index="symbol", columns="d", values="c").reindex(columns=window)
        volume = data.pivot(index="symbol", columns="d", values="v").reindex(columns=window)
        ok = (close > 0).all(axis=1) & (volume > 0).all(axis=1) & ~broken.reindex(close.index).ge(window[0])
        ret = close.where(close > 0).pct_change(axis=1, fill_method=None)
        panel = pd.DataFrame(
            {
                "close": close[d],
                "turnover": (close * volume).iloc[:, 1:].mean(axis=1),
                "ret5": close[d] / close.iloc[:, -6] - 1,
                "vol10": ret.std(axis=1),
                "price_day": d,
                "age": age,
            }
        )
        panels.append(panel[ok & panel.close.ge(5) & panel.turnover.ge(5e6)])
    return pd.concat(panels).sort_index()


def fundamentals(day, fund):
    # Comparaison annuelle à formulaire et période fiscale comparables.
    gap = (fund.d - fund.period_end).dt.days
    f = latest(fund[gap.between(0, 120) & (fund.d < day)], ["symbol", "form", "period_end"])
    now = f.sort_values(["period_end", "t"]).drop_duplicates("symbol", keep="last")
    now = now[(day - now.d).dt.days.le(150) & (day - now.period_end).dt.days.le(200)]
    prev = now[["symbol", "form", "period_end"]].merge(f, on=["symbol", "form"], suffixes=("_new", ""))
    prev = prev[(prev.period_end_new - prev.period_end).dt.days.between(350, 380)]
    old_margin = prev.sort_values("period_end").drop_duplicates("symbol", keep="last").set_index("symbol").margin
    out = now.set_index("symbol")[["period_end", "roe", "growth", "margin"]].copy()
    out["margin_yoy"] = out.margin - old_margin
    # Des échelles absolues évitent de classer trois entreprises comme un univers entier.
    metrics = out[["roe", "growth", "margin", "margin_yoy"]].div([0.25, 0.25, 0.20, 0.05]).clip(-1, 1) * 50 + 50
    out["quality"] = metrics.mean(axis=1).where(metrics.count(axis=1) >= 2)
    return out


def detect(day, prior, sources, *, decision_cutoff=cutoff):
    if len(prior) != 13 or not prior.is_monotonic_increasing or not prior.is_unique or prior[-1] >= day:
        raise ValueError("13 séances antérieures ordonnées requises")
    x = {}
    for name, df in sources.items():
        valid = df.t.notna() & (df.t < decision_cutoff(day))
        if "status" in df:
            valid &= df.status.isin(["COMPLETED", "COMPLETED_WITH_WARNINGS"])
        x[name] = df[valid].replace([np.inf, -np.inf], np.nan).copy()
    b = price_features(prior, x["bars"], x["events"])
    borrow = latest(x["borrow"], ["symbol"]).set_index("symbol")
    b = b[b.index.isin(borrow[borrow.tradable.eq(1)].index)].copy()
    sec = x["sector"]
    sec = latest(sec[sec.d < day], ["symbol", "d"]).drop_duplicates("symbol", keep="last")
    b["sector"] = (
        sec.set_index("symbol")
        .sector.reindex(b.index)
        .astype("string")
        .replace({"Consumer Cyclical": "Consumer Discretionary", "Consumer Defensive": "Consumer Staples", "": None})
    )
    sectors = b.groupby("sector").ret5
    b["sector5"] = sectors.transform("mean").where(sectors.transform("size") >= 10)
    breadth = float(b.ret5.gt(0).mean()) if len(b) else None
    macro = x["macro"]
    macro = latest(macro[(macro.d < day) & macro.val.notna()], ["d"])
    move = None
    if len(macro) >= 6 and (day - macro.d.iloc[-1]).days <= 7:
        move = float(100 * (macro.val.iloc[-1] - macro.val.iloc[-6]))
    iv = x["iv"]
    deadlines = dict(zip(prior[-3:], map(decision_cutoff, [*prior[-2:], day]), strict=True))
    iv = latest(iv[iv.t < iv.d.map(deadlines)], ["symbol", "d"])
    iv["level"] = ((iv.ci + iv.pi) / 2).where((iv.ci > 0) & (iv.pi > 0))
    series = iv.pivot(index="symbol", columns="d", values="level").reindex(index=b.index, columns=prior[-3:])
    b["iv3"] = series.mean(axis=1, skipna=False)
    b["iv_last"] = series.iloc[:, -1]
    b["iv_change"] = series.iloc[:, -1] - series.iloc[:, 0]
    op = latest(x["opening"], ["symbol"]).set_index("symbol").reindex(b.index)
    b["hour"] = (op.z / op.a - 1).where(op.n.eq(op.nu) & op.n.between(45, 60) & (op.a > 0) & (op.z > 0))
    f = b.dropna(subset=["iv3"]).join(fundamentals(day, x["fund"])).copy()
    report = {
        "version": VERSION,
        "session": str(day.date()),
        "cutoff_utc": decision_cutoff(day).isoformat() + "Z",
        "prices": int(x["bars"].symbol.nunique()),
        "liquid": len(b),
        "eligible": len(f),
        "coverage_iv": {str(d.date()): int(series[d].notna().sum()) for d in series},
        "breadth": breadth,
        "rate_change_bp": move,
        "quality": int(f.quality.count()),
        "opening": int(f.hour.count()),
        "sectors": int(f.sector5.count()),
        "runs": {k: sorted(v.run_id.unique().tolist()) for k, v in x.items() if "run_id" in v},
        "warnings": {
            k: int(v.loc[v.status.eq("COMPLETED_WITH_WARNINGS"), "run_id"].nunique())
            for k, v in x.items()
            if "status" in v
        },
    }
    # Deux témoins recalculés sur le même univers, avant tout seuil du détecteur.
    f["iv_score"] = rank(-f.iv3)
    dip = rank(-f.ret5)
    f["dip_iv"] = (f.iv_score + dip) / 2
    f["rebound"] = 0.65 * dip + 0.20 * rank(f.sector5 - f.ret5).fillna(50) + 0.15 * rank(-f.hour).fillna(50)
    f["risk"] = 0.80 * f.iv_score + 0.20 * rank(-f.vol10)
    rate_score = 50 if move is None else float(np.clip(50 - 2 * move, 0, 100))
    f["context"] = 0.50 * rank(f.sector5).fillna(50) + 0.25 * 100 * (breadth or 0) + 0.25 * rate_score
    f["score"] = sum(f[key].fillna(50) * weight for key, weight in WEIGHTS.items())
    f["quality_missing"] = f.quality.isna()
    f["sector_missing"] = f.sector5.isna()
    f["hour_missing"] = f.hour.isna()
    f["rate_missing"] = move is None
    f = f.sort_index()
    for col in ("iv_score", "dip_iv", "score"):
        f[col + "_rank"] = f[col].rank(ascending=False, method="first").astype(int)
    f["selected"] = f.score.ge(THRESHOLD) & f.score_rank.le(TOP)
    if len(f) < MIN_UNIVERSE:
        report["status"] = "ABSTENTION_COUVERTURE"
        f = f.iloc[:0]
    elif not f.selected.any():
        report["status"] = "ABSTENTION_SCORE"
    else:
        report["status"] = "OBSERVATION"
    report["selected"] = int(f.selected.sum())
    return f.sort_values("score_rank"), report
