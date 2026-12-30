"""Audit E22 receipts and describe how the change in exits affects B29."""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.ticker import PercentFormatter, StrMethodFormatter

from scripts.research.us_e19_review import periods
from scripts.research.us_e22_sorties import DOC, OUT, START, digest, prev, seal

DEST = DOC / "diagnostic"


def reconcile(orders):
    """Independently total fees and signed cash flows, including trims and dividends."""
    checked = 0
    for (_, _, bp), group in orders.groupby(["mode", "arm", "bp"]):
        held = {}
        for o in group.itertuples():
            if o.reason == "OPEN":
                assert o.symbol not in held
                held[o.symbol] = (o.day, 0, 0.0)
            if o.symbol not in held:
                assert o.reason != "E22_HALF" and (pd.isna(o.entry) or o.entry < START)
                continue
            start, n, cash = held[o.symbol]
            sign = 1 if o.side == "buy" else -1
            n += o.qty * sign
            cash -= o.qty * o.price * (sign + bp / 10000)
            if pd.notna(o.pnl):
                assert start == o.entry and n == 0 and abs(o.pnl - cash - o.dividend) < 1e-6
                held.pop(o.symbol)
                checked += 1
            else:
                assert n > 0
                if o.reason == "E22_HALF":
                    assert start == o.lot_start and start < o.day
                held[o.symbol] = start, n, cash
    return checked


def explain(pairs):
    rows = []
    for (arm, bp), z in pairs.groupby(["arm", "bp"]):
        q = z[z.changed]
        loss = q.pnl.clip(upper=0) - q.pnl_base.clip(upper=0)
        profit = q.pnl.clip(lower=0) - q.pnl_base.clip(lower=0)
        assert np.isclose(loss.sum() + profit.sum(), q.delta.sum())
        rows.append(
            {
                "arm": arm,
                "bp": bp,
                "changed": len(q),
                "better": (q.delta > 0).sum(),
                "worse": (q.delta < 0).sum(),
                "avoided_losses": loss.clip(lower=0).sum(),
                "extra_losses": -loss.clip(upper=0).sum(),
                "extra_gains": profit.clip(lower=0).sum(),
                "missed_gains": -profit.clip(upper=0).sum(),
                "lost15": (q.net_base.ge(0.15) & q.net.lt(0.15)).sum(),
                "new15": (q.net_base.lt(0.15) & q.net.ge(0.15)).sum(),
                "delta25": q.loc[q.net_base.ge(0.25), "delta"].sum(),
                "delta": q.delta.sum(),
            }
        )
    pd.DataFrame(rows).to_csv(DEST / "attribution.csv", index=False)
    changed = pairs[pairs.changed].copy()
    changed.to_csv(DEST / "changes.csv", index=False)
    # Descriptive only. B29's terminal return is never a feature of an exit.
    changed["b29"] = pd.cut(
        changed.net_base,
        [-np.inf, 0, 0.15, 0.25, np.inf],
        right=False,
        labels=["loss", "0-15", "15-25", "25+"],
    )
    changed.groupby(["arm", "bp", "b29"], observed=True).delta.agg(["size", "sum"]).to_csv(DEST / "outcomes.csv")


def touches(orders, nav):
    base = orders.query("mode=='fixed' and arm=='reference' and bp==8 and reason=='OPEN'")[["day", "symbol"]].copy()
    base["date"] = pd.to_datetime(base.day).map(nav.index.to_series().shift(1))
    v = pd.read_parquet(prev.OUT / "scores.parquet")
    q = base.merge(
        v[["date", "symbol", "valid", "touch15", "gain15"]], on=["date", "symbol"], validate="1:1", how="left"
    )
    assert q.valid.notna().all()
    halves = orders.query("mode=='fixed' and arm=='half15' and bp==8 and reason=='E22_HALF'")[
        ["lot_start", "symbol", "day", "price", "qty"]
    ]
    q = q.merge(
        halves.rename(columns={"lot_start": "day", "day": "sale"}), on=["day", "symbol"], how="left", validate="1:1"
    )
    q.to_csv(DEST / "touch15.csv", index=False)


def windows(nav):
    rows = []
    for label, idx in periods(nav.index[1:]):
        start = idx[0] if label in ("decline", "rebound", "cycle") else nav.index[nav.index.get_loc(idx[0]) - 1]
        rows.append(
            {"period": label, "start": start, "end": idx[-1], **(nav.loc[idx[-1]] / nav.loc[start] - 1).to_dict()}
        )
    pd.DataFrame(rows).to_csv(DEST / "windows.csv", index=False)


def chart(nav):
    fig, (a, b, c) = plt.subplots(3, 1, figsize=(10.5, 9), height_ratios=[2.6, 1.65, 1.3], layout="constrained")
    colors = ["#193954", "#0b846c", "#ad6719", "#b44439"]
    for ax in (a, b, c):
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0, pad=6)
        ax.grid(axis="y", color="#e2e8ee")
        ax.set_axisbelow(True)
    for (arm, label), color in zip(
        [
            ("reference", "B29"),
            ("floor", "Stop au prix de revient"),
            ("half15", "Moitié après +15 %"),
            ("trail", "Stop suiveur"),
        ],
        colors,
        strict=True,
    ):
        series = nav[arm + "_8"]
        a.plot(series, color=color, label=label, lw=1.6)
        b.plot(series.loc["2024-11-27":"2025-06"] / series.loc["2024-11-27"] - 1, color=color, lw=1.8)
    a.legend(frameon=False, ncol=2, loc="upper left")
    a.set_title("Capital simulé en dollars depuis la fin de la période commune", loc="left", weight="bold")
    a.yaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
    a.set_xticks(pd.date_range("2022-01-01", periods=5, freq="YS"), ["2022", "2023", "2024", "2025", "2026"])
    b.set_title("Variation depuis la clôture du 27 novembre 2024", loc="left", weight="bold")
    b.set_xticks(
        pd.date_range("2024-12-01", periods=7, freq="MS"),
        ["Déc. 24", "Janv. 25", "Févr.", "Mars", "Avril", "Mai", "Juin"],
    )
    b.axvline(pd.Timestamp("2025-04-08"), color="#71808b", ls=":")
    b.yaxis.set_major_formatter(PercentFormatter(1, 0))
    p = pd.read_csv(DOC / "portfolios.csv").query("bp==8 and arm!='reference'").set_index("arm")
    values = p.loc[["half10", "half15", "floor", "trail", "fade", "combined"], "fixed_delta"]
    bars = c.bar(
        ["Moitié +10 %", "Moitié +15 %", "Prix de revient", "Suiveur", "Essoufflement", "Combinaison"],
        values,
        width=0.6,
        color=[colors[1] if v >= 0 else colors[3] for v in values],
    )
    c.set_title("Écart de bénéfice cumulé face à B29, à achats identiques, en dollars", loc="left", weight="bold")
    c.bar_label(bars, labels=[f"{v:+.0f}" for v in values], padding=4)
    c.set_ylim(min(values.min() * 1.25, -200), max(100, values.max() * 1.2))
    fig.text(
        0.01,
        -0.025,
        "Frais de 0,08 % par côté. Comptes autonomes en haut et au centre. Positions clôturées en bas. Fin le 1er octobre 2026.",
        color="#314456",
    )
    fig.savefig(DEST / "e22.png", dpi=118, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    seal()
    for path, value in json.loads((DOC / "manifest.json").read_bytes())["hashes"].items():
        if digest(Path(path)) != value:
            raise ValueError(path)
    DEST.mkdir(exist_ok=True)
    nav = pd.read_csv(OUT / "equity.csv", index_col=0, parse_dates=[0])
    orders = pd.read_csv(OUT / "orders.csv")
    checked = reconcile(orders)
    pairs = pd.read_csv(OUT / "matched.csv")
    explain(pairs)
    touches(orders, nav)
    windows(nav)
    chart(nav)
    files = [Path(__file__), DOC / "manifest.json", *DEST.glob("*.csv"), DEST / "e22.png"]
    hashes = {p.resolve().relative_to(prev.audit.ROOT).as_posix(): digest(p) for p in files}
    (DEST / "checks.json").write_text(json.dumps({"closed_checked": checked, "hashes": hashes}, indent=2))
    print("Reconciled", checked)
