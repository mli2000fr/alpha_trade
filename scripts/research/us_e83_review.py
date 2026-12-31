"""Audit all six E83 accounts and apply the original protocol to the four candidates."""

import json
from pathlib import Path

import numpy as np
import pandas as pd
from matplotlib.figure import Figure
from matplotlib.ticker import FuncFormatter

from scripts.research.us_e83_replay import DOC, REF, SOLO, digest, engine

KEY = ["arm", "period", "bp", "offset"]


def read(name):
    return pd.read_csv(DOC / f"{name}.csv", float_precision="round_trip")


def checks(accounts):
    d = read("daily")
    o = read("orders")
    p = read("plans")
    if len(accounts) != 252 or accounts.duplicated(KEY).any() or d.duplicated([*KEY, "date"]).any():
        raise ValueError("Coverage")
    if not ((d.signal < d.date).all() and (o.qty % 1 == 0).all() and (o.qty > 0).all()):
        raise ValueError("Execution")
    if (
        p.duplicated([*KEY, "entry", "leg", "symbol"]).any()
        or (p.groupby([*KEY, "entry", "leg"], dropna=False).size() > 5).any()
    ):
        raise ValueError("Duplicate or excess targets")
    primary = accounts[~accounts.period.isin(["reference", "ongoing"])].set_index(KEY).sort_index()
    total = d.groupby(KEY)
    np.testing.assert_allclose(total.prior.first(), 100000)
    np.testing.assert_allclose(total.nav.last(), primary.end)
    np.testing.assert_allclose(total.size(), primary.sessions)
    np.testing.assert_allclose(total.buys.sum(), o[o.reason == "OPEN"].groupby(KEY).size())
    costs = (o.qty * o.price * o.bp / 10000).groupby([o[k] for k in KEY]).sum()
    np.testing.assert_allclose(costs, primary.fees, atol=1e-6, rtol=0)
    for row in accounts[accounts.excluded.notna()].itertuples():
        symbols = o[(o.arm == row.arm) & (o.bp == row.bp) & (o.period == row.period)].symbol
        if set(row.excluded.split()) & set(symbols):
            raise ValueError("Withdrawal")
    sleeves = read("sleeves")
    aligned = sleeves.merge(d, on=[*KEY, "signal"], validate="one_to_one")
    if len(aligned) != len(d[d.arm == "A"]):
        raise ValueError("Sleeve coverage")
    np.testing.assert_allclose(aligned[list(SOLO)].sum(axis=1), aligned.nav, atol=1e-6, rtol=0)
    diag = read("diagnostic")
    if len(diag) != 544 or diag.duplicated([*KEY, "assignment"]).any():
        raise ValueError("Incomplete diagnostic")
    return d


def compare(accounts):
    result = []
    for bp in engine.FEES:
        f = accounts[accounts.bp == bp]
        window = f[f.period == "window"].pivot(index="offset", columns="arm", values="end")
        if tuple(window.index) != engine.STARTS or window.isna().any().any():
            raise ValueError("Unpaired windows")
        end = f[f.period != "window"].pivot(index="arm", columns="period", values="end")
        dd = f[f.period != "window"].pivot(index="arm", columns="period", values="dd")
        for a in "ABCD":
            for ref in REF:
                diff = window[a] - window[ref]
                gains = (end.loc[a] - end.loc[ref])[["continuous", "fresh", "omit_common"]]
                risk = (dd.loc[ref] - dd.loc[a])[["continuous", "fresh"]]
                wins = int((diff > 0).sum())
                result.append(
                    {
                        "bp": bp,
                        "arm": a,
                        "reference": ref,
                        "wins": wins,
                        "median_gap": diff.median(),
                        "full_gap": gains.continuous,
                        "fresh_gap": gains.fresh,
                        "common_gap": gains.omit_common,
                        "extra_dd_full": risk.continuous,
                        "extra_dd_fresh": risk.fresh,
                        "passed": wins >= 8 and min(gains) > 0 and max(risk) <= 0.01,
                    }
                )
    return pd.DataFrame(result)


def chart(accounts, daily):
    fig = Figure(figsize=(11, 7.6), dpi=140, facecolor="white")
    top, bot = fig.subplots(2, 1, gridspec_kw={"height_ratios": [1.65, 1]})
    fig.subplots_adjust(left=0.09, right=0.965, top=0.88, bottom=0.115, hspace=0.46)
    fig.text(0.09, 0.94, "E83   |   Cinq pilotes, un capital de 100 000 $", weight="bold", size=18, color="#122d43")
    top.set_title(
        "Capital en milliers de dollars   ·   Frais de 0,08 % à chaque achat et vente", loc="left", size=11, pad=10
    )
    dates = daily[(daily.period == "continuous") & (daily.bp == 8)].pivot(index="date", columns="arm", values="nav")
    for a, c, name in [
        ("E82-B", "#667585", "E82-B  Moyenne"),
        ("A", "#287eb4", "A  Séparés"),
        ("B", "#9164af", "B  Égalité"),
        ("C", "#db7d0f", "C  Rendement"),
        ("D", "#007b6e", "D  Trajectoire"),
    ]:
        top.plot(
            dates[a].values / 1000, color=c, label=name, lw=2.2 if a == "D" else 1.35, ls="--" if a == "E82-B" else "-"
        )
    months = pd.to_datetime(dates.index).month
    top.set_xticks(
        np.where(np.diff(months, prepend=0) != 0)[0],
        ["janv.", "févr.", "mars", "avr.", "mai", "juin", "juil.", "août", "sept.", "oct."],
    )
    top.set_xlim(0, len(dates) - 1)
    top.legend(ncol=3, fontsize=9, frameon=False, loc="upper left")
    top.margins(y=0.08)
    w = accounts[(accounts.period == "window") & (accounts.bp == 8)].pivot(index="start", columns="arm", values="end")
    diff = (w.D - w["E82-B"]) / 1000
    bot.set_title(
        f"Écart de D face à E82-B en milliers de dollars   ·   {(diff > 0).sum()} fenêtres gagnées sur 15",
        loc="left",
        size=11,
        pad=10,
    )
    bot.bar(range(len(w)), diff, color=["#007b6e" if v > 0 else "#c35136" for v in diff])
    bot.axhline(0, color="#35485e", lw=0.8)
    bot.set_xticks(range(len(w)), pd.to_datetime(w.index).strftime("%d/%m"), size=8)
    bot.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:+.0f}" if v else "0"))
    bot.set_xlabel("Date de départ en 2026   ·   40 séances par fenêtre, avec chevauchement", size=10, labelpad=9)
    for ax in [top, bot]:
        ax.set_axisbelow(True)
        ax.grid(axis="y", color="#dee5ec")
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0, pad=6, colors="#384b5c")
    fig.savefig(DOC / "e83.png")


def main():
    report = json.loads((DOC / "replay.json").read_bytes())
    for path, sha in report["sha256"].items():
        if digest(Path(path)) != sha:
            raise ValueError(path)
    accounts = read("accounts")
    daily = checks(accounts)
    comparison = compare(accounts)
    comparison.to_csv(DOC / "comparisons.csv", index=False)
    chart(accounts, daily)
    passed = comparison.groupby("arm").passed.all()
    report["eligible"] = passed[passed].index.tolist()
    report["portfolios"] = len(accounts[~accounts.period.isin(["reference", "ongoing"])])
    for path in [DOC / n for n in ("replay.json", "diagnostic.csv", "comparisons.csv", "e83.png")] + [
        Path("scripts/research/us_e83_diagnostic.py"),
        Path("scripts/research/us_e83_review.py"),
        Path("tests/test_us_e83_pilotes.py"),
    ]:
        report["sha256"][path.as_posix()] = digest(path)
    (DOC / "manifest.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print("Portfolios", report["portfolios"], "eligible", report["eligible"])


if __name__ == "__main__":
    main()
