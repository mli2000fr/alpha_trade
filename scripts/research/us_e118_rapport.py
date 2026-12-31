"""E118. Audit drawdowns, market declines and year sensitivity."""

import hashlib
import json
import os
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.us_e117_hasard import GROUPS, N, ref
from scripts.research.us_e117_rapport import tail
from scripts.research.us_e118_protection import CONTROL, DOC, FIXED, OUT, SRC, A, decisions, schedules, sim

PRIMARY = "mesurables"
BASES = [A, CONTROL, FIXED]


def save(frame, name):
    frame.to_csv(DOC / f"{name}.csv", sep=";", decimal=",", index=False, float_format="%.8f", encoding="utf-8-sig")


def drawdown(nav, initial=sim.CAPITAL):
    peak = nav.cummax()
    if initial is not None:
        peak = peak.clip(lower=initial)
    return nav / peak - 1


def episodes(spy, threshold=0.05):
    """Treat a new equal high as a recovery and track only the first minimum."""
    assert spy.index.is_unique and spy.index.is_monotonic_increasing and spy.gt(0).all()
    top = bottom = spy.index[0]
    rows = []
    for day in spy.index[1:]:
        if spy.at[day] >= spy.at[top]:
            if spy.at[bottom] <= spy.at[top] * (1 - threshold):
                rows.append((top, bottom, day))
            top = bottom = day
        elif spy.at[day] < spy.at[bottom]:
            bottom = day
    if spy.at[bottom] <= spy.at[top] * (1 - threshold):
        rows.append((top, bottom, pd.NaT))
    return rows


def controls(frame, group=PRIMARY):
    return frame.loc[:, frame.columns.str.startswith(group + "_")]


def compare(m):
    rows = []
    for group in GROUPS:
        x = m[m.index.str.startswith(group + "_")]
        assert len(x) == N and x.repli_max.nunique() > 1
        protected = x.repli_max.ge(m.at[A, "repli_max"])
        higher = x.final.ge(m.at[A, "final"])
        rows.append(
            {
                "groupe": group,
                "n": len(x),
                "repli_p05": x.repli_max.quantile(0.05),
                "repli_median": x.repli_max.median(),
                "repli_p95": x.repli_max.quantile(0.95),
                "repli_aussi_favorable": protected.sum(),
                "queue_repli": tail(x.repli_max, m.at[A, "repli_max"]),
                "solde_median": x.final.median(),
                "solde_au_moins_A": higher.sum(),
                "queue_solde": tail(x.final, m.at[A, "final"]),
                "double": (protected & higher).sum(),
                "exposition_mediane": x.exposition.median(),
            }
        )
    return pd.DataFrame(rows)


def market(nav, spy):
    rows = []
    for start, end, recovery in episodes(spy):
        interval = nav.loc[start:end]
        perf = interval.iloc[-1] / interval.iloc[0] - 1
        loss = drawdown(interval, initial=None).min()
        row = {
            "sommet": start,
            "creux": end,
            "retour": recovery,
            "seances": len(interval) - 1,
            "SPY": spy.at[end] / spy.at[start] - 1,
        }
        for label, metric in (("rendement", perf), ("repli", loss)):
            sample = metric[metric.index.str.startswith(PRIMARY + "_")]
            for k in BASES:
                row[f"{label}_{k}"] = metric[k]
            row[f"{label}_median"] = sample.median()
            row[f"{label}_queue"] = tail(sample, metric[A])
        rows.append(row)
    return pd.DataFrame(rows)


def omit(nav):
    # Exclude returns, not levels, to avoid a spurious jump across the removed period.
    ratios = nav / nav.shift().fillna(sim.CAPITAL)
    rows = []
    for y in nav.index.year.unique():
        reduced = sim.CAPITAL * ratios.loc[nav.index.year != y].cumprod()
        row = {"sans": y}
        dd = drawdown(reduced).min()
        for label, metric in (("repli", dd), ("solde", reduced.iloc[-1])):
            for k in BASES:
                row[f"{label}_{k}"] = metric[k]
            sample = metric[metric.index.str.startswith(PRIMARY + "_")]
            row[f"{label}_median"] = sample.median()
            row[f"{label}_queue"] = tail(sample, metric[A])
        muted = nav[f"neutralise_{y}"]
        np.testing.assert_allclose(muted.loc[nav.index.year < y], nav[A].loc[nav.index.year < y], rtol=0, atol=1e-7)
        row["repli_neutralise"] = drawdown(muted).min()
        row["solde_neutralise"] = muted.iloc[-1]
        rows.append(row)
    return pd.DataFrame(rows)


def audit():
    d = decisions()
    masks = pd.read_parquet(OUT / "reductions.parquet")
    pd.testing.assert_frame_equal(masks, schedules(d))
    nav = pd.read_parquet(OUT / "courbes.parquet")
    m = pd.read_csv(OUT / "bilan.csv", index_col="compte")
    old = pd.read_csv(SRC / "courbes.csv", index_col="date", parse_dates=True)
    assert m.index.equals(nav.columns) and nav.columns.equals(masks.columns)
    assert nav.index.is_unique and nav.index.is_monotonic_increasing and nav.gt(0).all().all()
    assert nav.loc["2026-11-02":].diff().fillna(0).eq(0).all().all()
    pd.testing.assert_frame_equal(nav[[CONTROL, A]], old[[CONTROL, A]], atol=1e-7, rtol=0)
    np.testing.assert_allclose(nav.iloc[-1], m.final, rtol=0, atol=1e-7)
    np.testing.assert_allclose(drawdown(nav).min(), m.repli_max, rtol=0, atol=1e-9)
    nav[FIXED] = old[FIXED]
    original = pd.read_csv(SRC / "bilan.csv", index_col="portefeuille")
    np.testing.assert_allclose(drawdown(nav[FIXED]).min(), original.at[FIXED, "repli_max"], atol=1e-9)
    spy = pd.read_parquet(sim.OUT / "close.parquet", columns=["SPY"]).SPY.reindex(nav.loc[: ref.LAST].index)
    assert spy.index.equals(
        pd.DatetimeIndex(pd.read_parquet(SRC / "decisions.parquet", columns=["date"]).date.unique())
    )
    save(d.reset_index(), "decisions")
    save(m.reset_index(), "comptes")
    save(original.loc[BASES].reset_index(), "references")
    daily = nav[BASES].join(spy)
    daily = daily.join(drawdown(nav[BASES]).add_prefix("repli_"))
    for name, data in (("repli", drawdown(controls(nav))), ("solde", controls(nav))):
        q = data.quantile([0.05, 0.5, 0.95], axis=1).T
        q.columns = [name + "_p05", name + "_mediane", name + "_p95"]
        daily = daily.join(q)
    save(daily.reset_index(), "courbes")
    return m, nav, spy


def chart(nav, events):
    os.environ.setdefault("MPLCONFIGDIR", str((sim.OUT / "mpl").resolve()))
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.dates as md
    import matplotlib.pyplot as plt
    from matplotlib.ticker import FuncFormatter

    navy, gray, green, rust, blue = "#162f47", "#485e73", "#007568", "#b04921", "#53619f"
    fig, (a, b) = plt.subplots(2, 1, figsize=(12, 7.6), gridspec_kw={"height_ratios": [1.45, 1]})
    fig.subplots_adjust(left=0.085, right=0.963, bottom=0.15, top=0.81, hspace=0.52)
    fig.text(
        0.028,
        0.924,
        "E118   /   Les baisses du portefeuille et celles du marché",
        color=navy,
        fontsize=18,
        weight="bold",
    )
    for x, label, col in [
        (0.085, "E116-A", green),
        (0.22, "E74-B5", rust),
        (0.36, "Budget fixe à 78 %", blue),
        (0.585, "Médiane des 999 tirages", gray),
    ]:
        fig.text(x, 0.868, label, color=col, weight="bold", fontsize=11)
    dd = drawdown(nav) * 100
    a.plot(controls(dd).median(axis=1), color=gray, lw=1.15, ls="--")
    a.fill_between(
        dd.index, controls(dd).quantile(0.05, axis=1), controls(dd).quantile(0.95, axis=1), color="#dae4ed", alpha=0.72
    )
    for k, color in [(CONTROL, rust), (FIXED, blue), (A, green)]:
        a.plot(dd[k], color=color, lw=1.9 if k == A else 1.15)
    a.xaxis.set_major_locator(md.YearLocator())
    a.xaxis.set_major_formatter(md.DateFormatter("%Y"))
    a.set_xlim(pd.Timestamp("2021-01-01"), dd.index[-1])
    a.set_ylim(-27, 1)
    a.set_title("Baisse depuis le dernier sommet du compte", loc="left", weight="bold", color=navy, fontsize=11, pad=10)
    a.axvspan(ref.LAST, dd.index[-1], color="#fff1d2")
    x = np.arange(len(events))
    for j, (k, color) in enumerate([(A, green), (CONTROL, rust), (FIXED, blue), ("median", gray)]):
        b.bar(x + (j - 1.5) * 0.18, 100 * events["repli_" + k], width=0.16, color=color)
    b.set_title(
        "Baisse maximale pendant chaque recul du SPY de 5 % ou plus",
        loc="left",
        weight="bold",
        color=navy,
        fontsize=11,
        pad=10,
    )
    b.set_xticks(x, [f"{r.creux:%m/%Y}\nSPY {r.SPY * 100:.1f} %".replace(".", ",") for r in events.itertuples()])
    b.set_xlim(-0.55, len(x) - 0.45)
    for axis in (a, b):
        axis.yaxis.set_major_formatter(FuncFormatter(lambda y, pos: f"{y:.0f} %"))
        axis.grid(axis="y", color="#dce4ec")
        axis.set_axisbelow(True)
        axis.tick_params(length=0, pad=7, labelcolor=gray)
        axis.spines[:].set_visible(False)
    fig.text(
        0.085,
        0.035,
        "En haut, la zone bleue couvre les 90 % centraux des tirages. En bas, chaque période est repérée par le mois du creux du SPY.",
        fontsize=10,
        color=gray,
    )
    fig.savefig(DOC / "comparaison.png", dpi=135)
    plt.close(fig)


def main():
    m, nav, spy = audit()
    result = compare(m)
    events = market(nav, spy)
    sensitivity = omit(nav)
    save(result, "comparaison")
    save(events, "replis_spy")
    save(sensitivity, "stabilite")
    chart(nav, events)
    files = [
        *DOC.glob("*.csv"),
        DOC / "protocole.md",
        DOC / "comparaison.png",
        *Path("scripts/research").glob("us_e118*.py"),
        Path("tests/test_us_e118_protection.py"),
        Path("backtesting/winner_pilot_book.py"),
        Path("scripts/research/us_virtual30_replay.py"),
        Path("scripts/research/us_e117_hasard.py"),
        Path("scripts/research/us_e117_rapport.py"),
        *[SRC / n for n in ("decisions.parquet", "courbes.csv", "bilan.csv")],
        sim.OUT / "close.parquet",
        *[OUT / n for n in ("reductions.parquet", "courbes.parquet", "bilan.csv")],
    ]
    (DOC / "manifest.json").write_text(
        json.dumps({f.as_posix(): hashlib.sha256(f.read_bytes()).hexdigest() for f in files}, indent=2),
        encoding="utf-8",
    )
    print(result.to_string(index=False))
    print(len(events), "SPY episodes,", len(sensitivity), "annual omissions")


if __name__ == "__main__":
    main()
