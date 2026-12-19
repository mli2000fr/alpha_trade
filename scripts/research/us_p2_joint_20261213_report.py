"""Evaluate the three heads independently from the portfolio. No forward outcome is used by the replay."""

import numpy as np
import pandas as pd
from sklearn.metrics import brier_score_loss, roc_auc_score

from scripts.research.us_p2_joint_20261213_replay import HEADS, OUT, PLAN, load_market


def audit():
    m = load_market()
    signals = pd.read_parquet(OUT / "signals.parquet")
    dates = {d: j for j, (d, *_) in enumerate(m.days)}
    rows = []
    for t in signals.dropna(subset=["early"]).itertuples():
        j = dates[t.day]
        if j + 10 >= len(m.days):
            continue
        s = t.symbol
        entry = m.days[j][8][s]
        stop = round(entry * 0.95, 2)
        dividends = 0.0
        outcome = np.nan
        for age in range(11):
            _, _, _, _, data, _, _, _, _, actions = m.days[j + age]
            a = data[s][1]
            if age:
                dividends += sum(x.amount_per_share for x in actions if x.symbol == s)
            if age == 10:
                outcome = a[0, 0]
                break
            if not np.isfinite(a).all():
                break
            hit = np.flatnonzero(a[:, 1] <= stop)
            if hit.size:
                outcome = min(stop, a[hit[0], 0])
                break
        if not np.isfinite(outcome + entry + dividends) or entry <= 0:
            continue
        net = (outcome * (1 - 0.0008) + dividends - entry * 1.0008) / entry
        rows.append((t.day, s, net, age < 2, net > 0, net > 0.2))
    labels = pd.DataFrame(rows, columns=["day", "symbol", "net", "y_early", "y_win", "y_tail"])
    allrows = signals.merge(labels, on=["day", "symbol"], validate="1:1")
    allrows.to_parquet(OUT / "diagnostic.parquet", index=False)
    score = []
    for year, group in [("all", allrows), *allrows.groupby(allrows.date.dt.year)]:
        for h in HEADS:
            y = group["y_" + h]
            proba = group[h]
            concordant = total = 0
            for _, g in group.groupby("day"):
                pos = g.loc[g["y_" + h], h].to_numpy()
                neg = g.loc[~g["y_" + h], h].to_numpy()
                diff = pos[:, None] - neg
                concordant += float((diff > 0).sum() + 0.5 * (diff == 0).sum())
                total += diff.size
            score.append(
                {
                    "year": year,
                    "target": h,
                    "n": len(y),
                    "events": y.sum(),
                    "rate": y.mean(),
                    "prob": proba.mean(),
                    "auc": roc_auc_score(y, proba),
                    "auc_pairs": concordant / total,
                    "brier": brier_score_loss(y, proba),
                }
            )
    auc = pd.DataFrame(score)
    print(auc.head(3).round(4).to_string(index=False))
    auc.to_csv(OUT / "auc.csv", index=False)
    both = pd.read_parquet(OUT / "both/trades.parquet")
    base = pd.read_parquet(OUT / "baseline/trades.parquet")
    for f in (base, both):
        f["day"] = f.entry_date.dt.date
    joined = base.merge(
        both, on=["day", "symbol"], how="outer", indicator=True, validate="1:1", suffixes=("_base", "_both")
    )
    joined.to_csv(OUT / "paired-trades.csv", index=False)
    for yr, x in [("all", joined), *joined.groupby(pd.to_datetime(joined.day).dt.year)]:
        print(yr, x._merge.value_counts().to_dict())


def chart(combined=False):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.dates as md
    import matplotlib.pyplot as plt
    from matplotlib.ticker import FuncFormatter

    names = ["P1-A témoin", "P2 reclassement", "P2 montants", "P2 combiné"]
    colors = ["#173c76", "#c06c17", "#13816b", "#9745aa"]
    paths = PLAN["rules"]
    if combined:
        names = ["P1-A témoin", "P2 recalibré", "P2 brut"]
        paths = ["baseline", "both", "uncalibrated-order/both"]
    fig, (ax, dx) = plt.subplots(2, 1, figsize=(13, 7.6), height_ratios=[2.1, 1], sharex=True)
    fig.subplots_adjust(left=0.085, right=0.97, top=0.81, bottom=0.14, hspace=0.12)
    fig.text(
        0.085,
        0.935,
        (
            "P1-A et P2   /   Reclassement et taille des positions"
            if combined
            else "P2 sans recalibration   /   Capital et repli"
            if OUT.name == "uncalibrated-order"
            else "P2 avec recalibration   /   Capital et repli"
        ),
        size=19,
        weight="bold",
        color="#162943",
    )
    fig.text(
        0.085,
        0.892,
        "4 000 $ au départ    •    4 janvier 2021 – 1ᵉʳ octobre 2026    •    Frais de 0,08 % par côté    •    Sans GPT",
        size=11,
        color="#476079",
    )
    for i, rule in enumerate(paths):
        t = pd.read_parquet(OUT / rule / "daily.parquet")
        d = pd.to_datetime(t.date)
        equity = t.equity
        kw = {"color": colors[i], "lw": 1.8 if i in (0, 3) else 1.25, "zorder": 5 if i == 0 else i}
        ax.plot(d, equity, label=f"{names[i]}   {100 * (equity.iloc[-1] / 4000 - 1):+.1f} %".replace(".", ","), **kw)
        dx.plot(d, 100 * (equity / np.maximum(4000, equity.cummax()) - 1), **kw)
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1.005), ncol=4, frameon=False, borderaxespad=0, fontsize=10)
    ax.set_ylabel("Capital à la clôture ($)")
    dx.set_ylabel("Repli à la clôture (%)")
    for a in ax, dx:
        a.grid(color="#dfe6f0", linewidth=0.65)
        a.spines[:].set_visible(False)
        a.tick_params(length=0, pad=6, colors="#405572")
        a.margins(x=0.002)
    ax.yaxis.set_major_formatter(FuncFormatter(lambda x, _: f"{x:,.0f}".replace(",", " ")))
    dx.xaxis.set_major_locator(md.MonthLocator(bymonth=[1, 7]))
    dx.xaxis.set_major_formatter(md.DateFormatter("%m/%y"))
    fig.text(
        0.085,
        0.042,
        "Replis calculés aux clôtures. Le rapport donne aussi les drawdowns intraday. Données 5 min partielles, avec recours aux cours journaliers.",
        size=10,
        color="#476079",
    )
    fig.savefig(
        OUT / ("synthese.png" if combined else "comparaison.png"), dpi=130 if combined else 155, facecolor="white"
    )
    plt.close(fig)


if __name__ == "__main__":
    audit()
    chart()
