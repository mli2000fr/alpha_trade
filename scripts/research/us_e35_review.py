"""E35. Keep ex-post evaluation separate from all replay inputs."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.ticker import PercentFormatter

from scripts.research.us_e35_alertes import ARMS, DOC, LOW, OUT, PEAK, digest, inputs, labels, seal


def summarize(x, arm):
    gate = x[arm]
    valid = x.net10.notna()
    loss = x.net10.lt(0)
    flagged, rest = valid & gate, valid & ~gate
    return dict(arm=arm, sessions=len(x), alerts=gate.sum(), tradable=(gate & x.proposals.gt(0)).sum(),
                evaluated=flagged.sum(), losses=(loss & gate).sum(), false_alerts=(flagged & ~loss).sum(),
                risk=loss[flagged].mean(), outside=loss[rest].mean(), recall=gate[loss].mean(),
                net=x.net10[flagged].mean(), net_outside=x.net10[rest].mean(),
                account=x.account20[gate].mean(), account_outside=x.account20[~gate].mean(),
                proposals=x.proposals[gate].sum())


def bootstrap(x, nav, block, draws=5000):
    # Sample the original calendar, retaining holes and paired daily returns.
    n = len(x)
    rng = np.random.default_rng(35035 + block)
    idx = rng.integers(0, n, size=(draws, (n+block-1)//block, 1))
    idx = ((idx + np.arange(block)) % n).reshape(draws, -1)[:, :n].astype(np.int32)
    y = x.net10.lt(0).astype(float).where(x.net10.notna())

    def avg(v):
        arr = v.to_numpy()[idx]
        count = np.isfinite(arr).sum(axis=1)
        return np.nansum(arr, axis=1)/np.where(count > 0, count, np.nan)

    def report(metric, point, values):
        low, high = np.nanquantile(values, [.025, .975])
        return dict(metric=metric, block=block, estimate=point, low=low, high=high,
                    valid=np.isfinite(values).sum())
    a, b = y.where(x.E35), y.where(~x.E35)
    yield report("risk", a.mean()-b.mean(), avg(a)-avg(b))
    for bp in (8, 18):
        returns = nav[[f"E26_E35_{bp}", f"E26_reference_{bp}"]].pct_change(fill_method=None).iloc[1:]
        gap = (returns.iloc[:, 0]-returns.iloc[:, 1])*10000
        yield report(f"daily_bp_{bp}", gap.mean(), avg(gap))


def early(gate, peak):
    i = gate.index.get_loc(peak)
    return gate.iloc[max(0, i-10):i]


def drawdowns(nav, gate):
    peak, trough = 0, 0
    for i in range(1, len(nav)):
        recovered = nav.iloc[i] >= nav.iloc[peak]
        if nav.iloc[i] < nav.iloc[trough]:
            trough = i
        if not recovered and i < len(nav)-1:
            continue
        dd = nav.iloc[trough]/nav.iloc[peak]-1
        if dd <= -.10 + 1e-12:
            d = nav.index[peak]
            before = early(gate, d)
            flags = gate.iloc[peak:trough+1]
            first = flags[flags].index.min()
            yield dict(peak=d, trough=nav.index[trough], dd=dd,
                       recovery=nav.index[i] if recovered else pd.NaT,
                       prior_sessions=len(before), prior_alerts=before.sum(),
                       first=first, lag=nav.index.get_loc(first)-peak if pd.notna(first) else None,
                       already_lost=nav.at[first]/nav.at[d]-1 if pd.notna(first) else None)
        peak = trough = i


def episodes(x):
    for _, g in x[x.E35].groupby(x.E35.ne(x.E35.shift()).cumsum()):
        row = g.iloc[0]
        yield dict(start=g.index[0], end=g.index[-1], sessions=len(g), proposals=g.proposals.sum(),
                   first_net=row.net10, first_account=row.account20, first_known=row.known)


def criteria(x, intervals, runs, rotations):
    checks = {"early": bool(early(x.E35, PEAK).any()),
              "risk": bool(intervals.set_index(["metric", "block"]).loc[("risk", 40), "low"] > 0)}
    control = []
    for bp in (8, 18):
        table = runs[(runs.parent == "E26") & (runs.bp == bp)].set_index("arm")
        r, b = table.loc["E35"], table.loc["reference"]
        sample = rotations[rotations.bp == bp]
        q95 = sample.end.quantile(.95)
        control.append(dict(bp=bp, median=sample.end.median(), q95=q95, lower=(sample.end < r.end).sum(),
                            n=len(sample), median_proposals=sample.proposals.median()))
        for key, value in dict(capital=r.end > b.end, risk_reduction=r.intraday_dd > b.intraday_dd,
                               stress=r.stress > b.stress, placebo=r.end > q95).items():
            checks[f"{key}_{bp}"] = bool(value)
    return checks, pd.DataFrame(control)


def plot(x, nav):
    ink, gray, teal, red = "#102f46", "#53677a", "#04796a", "#bf472f"
    v = x.loc["2024-11":"2025-04"]
    dates = v.index
    t = np.arange(len(v))
    fig, axes = plt.subplots(3, 1, figsize=(11, 6.7), sharex=True, height_ratios=[2.6, 1.25, 1.2])
    fig.subplots_adjust(left=.095, right=.965, top=.81, bottom=.155, hspace=.36)
    fig.text(.04,.925,"E35    /    La première alerte arrive après la perte de 10 %", fontsize=18,
             color=ink, weight="bold")
    fig.text(.04,.87,"Portefeuille E26 simulé   •   Novembre 2024 à avril 2025   •   Frais de 0,08 % par côté",
             color=gray, fontsize=11)
    for ax in axes:
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0, labelcolor=gray, pad=6)
        ax.set_axisbelow(True)
        ax.grid(axis="y", color="#e5edf1")
        ax.set_xlim(-1, len(t))
        for i in t[v.E35]:
            ax.axvspan(i-.5, i+.5, color="#fadaaf", alpha=.7, lw=0)
    ax, votes, buys = axes
    dd = (nav/nav.cummax()-1).loc[dates]
    ax.plot(t, dd, lw=2.1, color=ink)
    ax.set_ylim(-.218,.014)
    ax.yaxis.set_major_formatter(PercentFormatter(1, decimals=0))
    ax.set_title("Recul depuis le dernier sommet en clôture", loc="left", fontsize=10, color=ink)
    for date, label, offset in [("2024-11-27","27 nov.   Sommet",(9,-12)),
                                ("2025-02-28","28 fév.   Première alerte",(-35,44)),
                                ("2025-04-04","4 avr.   Creux",(-117,2))]:
        j = dates.get_loc(date)
        ax.scatter(j, dd.iloc[j], color=red, zorder=3)
        ax.annotate(label,(j, dd.iloc[j]), xytext=offset, textcoords="offset points", color=red,
                    fontsize=9, weight="bold", arrowprops=dict(arrowstyle="-",color=red))
    votes.bar(t,v.votes, color=np.where(v.votes >= 3,red,"#8aa5b7"),width=.78)
    votes.set_yticks([0,2,4])
    votes.set_title("Indicateurs dégradés sur quatre    /    Alerte si trois ou plus à deux reprises en trois séances",
                    loc="left", fontsize=10, color=ink)
    buys.bar(t,v.proposals,color=np.where(v.E35,red,teal),width=.78)
    buys.set_title("Achats proposés par le pilote    /    En rouge, les montants à réduire",loc="left",
                   fontsize=10,color=ink)
    buys.set_yticks(range(0, int(v.proposals.max())+1, 2))
    buys.set_xticks(t[~dates.to_period("M").duplicated()], ["Nov. 2024","Déc.","Janv. 2025","Févr.","Mars","Avril"])
    fig.text(.04,.049,"Bandes orangées = alerte active à la clôture. Les montants ne changent qu’à l’ouverture suivante.",
             color=gray, fontsize=10)
    fig.savefig(DOC / "e35.png", dpi=140)
    plt.close(fig)


def review():
    seal()
    ref, a, pool, daily = inputs()
    nav = pd.read_csv(OUT / "equity.csv", index_col=0, parse_dates=True)
    runs = pd.read_csv(DOC / "portfolios.csv")
    rotations = pd.read_csv(DOC / "rotations.csv")
    pd.testing.assert_frame_equal(a, pd.read_csv(DOC / "signals.csv", index_col=0, parse_dates=True))
    outcomes = daily.join(labels(daily.basket, ref.E26_100000_8))
    pd.testing.assert_frame_equal(outcomes, pd.read_csv(DOC / "outcomes.csv", index_col=0,
                                                       parse_dates=["date", "known"]))
    x = a.join(outcomes)
    assert len(x) == 1190 and len(pool) == 860 and nav.index.equals(ref.index)
    assert rotations.groupby("bp")["shift"].nunique().tolist() == [199, 199]
    for r in runs.itertuples():
        curve = nav[f"{r.parent}_{r.arm}_{r.bp}"]
        np.testing.assert_allclose([r.initial, r.end, r.stress, r.close_dd], [
            curve.iloc[0], curve.iloc[-1], curve.at[pd.Timestamp(LOW)]/curve.at[pd.Timestamp(PEAK)]-1,
            (curve/curve.cummax()-1).min()])
        if r.arm == "reference":
            np.testing.assert_allclose(curve, ref[f"{r.parent}_100000_{r.bp}"], atol=1e-6, rtol=0)
        else:
            assert r.proposals == x.proposals[x[r.arm]].sum()
    rates = pd.DataFrame([summarize(x, name) for name in ARMS])
    rates.to_csv(DOC / "detection.csv", index=False)
    periods = []
    for period, group in [(x.index.year, "year"), (x.index.to_period("M"), "month")]:
        for label, sub in x.groupby(period):
            ok = sub.wins.notna()
            periods.append(dict(summarize(sub, "E35"), period=group, label=label,
                                signals=sub.k[ok].sum(), wins=sub.wins.sum(), basket=sub.basket.mean()))
    pd.DataFrame(periods).to_csv(DOC / "periods.csv", index=False)
    pd.DataFrame(episodes(x)).to_csv(DOC / "episodes.csv", index=False)
    pd.DataFrame(drawdowns(nav.E26_reference_8, a.E35)).to_csv(DOC / "drawdowns.csv", index=False)
    intervals = pd.DataFrame(row for b in (20, 40, 60) for row in bootstrap(x, nav, b))
    intervals.to_csv(DOC / "intervals.csv", index=False)
    checks, controls = criteria(x, intervals, runs, rotations)
    controls.to_csv(DOC / "controls.csv", index=False)
    plot(x, nav.E26_reference_8)
    files = [*sorted(Path("scripts/research").glob("us_e35_*.py")), DOC / "protocole.md", DOC / "diagnostic.md",
             *sorted(OUT.glob("*.*")), *sorted(DOC.glob("*.csv")), DOC / "e35.png"]
    result = dict(eligible=all(checks.values()), criteria=checks, sessions=len(a), proposals=len(pool),
                  hashes={p.as_posix():digest(p) for p in files})
    (DOC / "manifest.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(checks)


if __name__ == "__main__":
    review()
