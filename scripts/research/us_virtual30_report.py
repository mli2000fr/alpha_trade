"""Audit settled trades and publish only local research files."""

import json
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.us_virtual30_replay import CAPITAL, MEMBERS
from scripts.research.us_virtual30_train import DOC, OUT

CASES = ["principal", "daily", "recent", "stress"]


def fr(value, digits=0):
    return f"{value:,.{digits}f}".replace(",", " ").replace(".", ",")


def rate(x):
    return fr(x * 100, 2) + " %"


def save(frame, name):
    frame.to_csv(DOC / name, encoding="utf-8-sig", decimal=",", sep=";", float_format="%.6f")


def audit(key):
    root = OUT / key
    nav = pd.read_csv(root / "nav.csv", index_col="date", parse_dates=True)
    orders = pd.read_parquet(root / "orders.parquet")
    assert set(nav) == set(orders["mode"]) == set(MEMBERS) and len(nav.columns) == 30
    assert np.isfinite(nav).all().all() and (nav > 0).all().all()
    assert nav.index.is_unique and nav.index.is_monotonic_increasing
    assert nav.index[-1] == pd.Timestamp("2026-12-30")
    assert np.array_equal(nav["E28-B29"], nav["P2-P4-MIXED"])
    assert (nav.loc["2026-11-02":].diff().fillna(0) == 0).all().all()
    assert orders[orders.reason == "OPEN"].day.max() <= "2026-10-19"
    assert orders.day.max() <= "2026-11-02" and not orders.symbol.isin(["SATS", "EXPI"]).any()
    assert orders.qty.gt(0).all() and orders.qty.mod(1).eq(0).all()
    signed = orders.qty.where(orders.side == "buy", -orders.qty)
    lots = orders.assign(delta=signed).groupby(["mode", "sleeve", "symbol"]).delta
    assert (lots.cumsum() >= 0).all() and (lots.sum() == 0).all()
    closed = orders.dropna(subset="pnl")
    net = closed.groupby("mode").pnl.sum()
    delta = nav.iloc[-1] - CAPITAL - net
    assert delta.abs().max() < 0.01, delta
    total = nav.iloc[-1] / CAPITAL
    days = (nav.index[-1] - nav.index[0]).days + 1
    annual = nav.groupby(nav.index.year).last()
    r = annual / annual.shift().fillna(CAPITAL) - 1
    peak = nav.cummax().clip(lower=CAPITAL)
    draw = nav / peak - 1
    fees = orders.price * orders.qty * (0.0018 if key == "stress" else 0.0008)
    result = pd.DataFrame(
        {
            "final": nav.iloc[-1],
            "gain": nav.iloc[-1] - CAPITAL,
            "performance": total - 1,
            "annualise": total ** (365.2425 / days) - 1,
            "repli_max": draw.min(),
            "creux": draw.idxmin().dt.strftime("%Y-%m-%d"),
            "operations": closed.groupby("mode").size(),
            "gagnantes": closed.pnl.gt(0).groupby(closed["mode"]).mean(),
            "frais": fees.groupby(orders["mode"]).sum(),
            "au_16_octobre": nav.loc["2026-10-16"],
        }
    )
    result = result.join(r.T).sort_values("final", ascending=False)
    result.index.name = "portefeuille"
    if key == "principal":
        save(nav[result.index], "valeurs_quotidiennes.csv")
        orders["frais_usd"] = fees
        orders["flux_usd"] = -signed * orders.price - fees
        orders.sort_values("day", kind="stable").to_csv(
            DOC / "ordres.csv", encoding="utf-8-sig", decimal=",", sep=";", float_format="%.6f", index=False
        )
    return nav, result


def report():
    DOC.mkdir(parents=True, exist_ok=True)
    runs = {k: audit(k) for k in CASES}
    nav, tab = runs["principal"]
    full = pd.concat([t for _, t in runs.values()], keys=CASES, names=["scenario", "portefeuille"])
    save(full, "scenarios.csv")
    comp = tab.copy()
    for k in CASES[1:]:
        comp[k] = runs[k][1].final
    save(comp, "classement.csv")
    headers = [
        "Portefeuille",
        "Final $",
        "Total",
        "Annualisé",
        "Repli max.",
        *map(str, range(2021, 2027)),
        "Achats",
        "Frais $",
    ]
    lines = ["| " + " | ".join(headers) + " |", "|:--|" + "--:|" * (len(headers) - 1)]
    for name, row in tab.iterrows():
        cells = [
            name,
            fr(row.final),
            rate(row.performance),
            rate(row.annualise),
            rate(row.repli_max),
            *(rate(row[y]) for y in range(2021, 2027)),
            fr(row.operations),
            fr(row.frais),
        ]
        lines.append("| " + " | ".join(cells) + " |")
    sensitivity = ["| Portefeuille | Principal | Journalier | Départ 2023 | Frais de 0,18 % |", "|:--|--:|--:|--:|--:|"]
    for name, row in comp.iterrows():
        sensitivity.append(
            "| " + name + " | " + " | ".join(fr(row[k]) for k in ["final", "daily", "recent", "stress"]) + " |"
        )
    marks = []
    for year in range(2021, 2026):
        obj = json.loads((OUT / str(year) / "checks.json").read_bytes())
        marks.append(f"| {year} | {obj['start'][:10]} | {obj['last'][:10]} | {fr(obj['n'])} | 31 |")
    info = json.loads((OUT / "principal/stats.json").read_bytes())
    ag = tab.index[0]
    best = tab.iloc[0]
    files = Path(__file__).parent
    template = (files / "us_virtual30_template.md").read_text(encoding="utf8")
    data = {
        "top": ag,
        "final": fr(best.final, 2),
        "return": rate(best.performance),
        "dd": rate(best.repli_max),
        "yr": rate(best[2026]),
        "gap": fr(best.final - tab.iloc[1].final, 2),
        "second": tab.index[1],
        "safe": tab.repli_max.idxmax(),
        "safe_dd": rate(tab.repli_max.max()),
        "safe_final": fr(tab.loc[tab.repli_max.idxmax(), "final"]),
        "table": "\n".join(lines),
        "sensitivity": "\n".join(sensitivity),
        "models": "\n".join(marks),
        "dates": len(nav),
        "transactions": fr(tab.operations.sum()),
        "intraday": fr(info["intraday"]),
        "daily": fr(info["daily"]),
        "excluded": info["excluded_returns"],
        "positive": int((tab[2026] > 0).sum()),
    }
    for key in CASES[1:]:
        data["winner_" + key] = runs[key][1].index[0]
        data["end_" + key] = fr(runs[key][1].iloc[0].final)
    (DOC / "README.md").write_text(template.format(**data), encoding="utf8")
    payload = {}
    for key, (n, t) in runs.items():
        payload[key] = {
            "days": n.index.strftime("%Y-%m-%d").tolist(),
            "nav": {name: n[name].round(2).tolist() for name in n},
            "rows": json.loads(t.reset_index().to_json(orient="records", double_precision=8)),
        }
    html = (files / "us_virtual30_template.html").read_text(encoding="utf8")
    (DOC / "comparaison.html").write_text(
        html.replace("__PAYLOAD__", json.dumps(payload, separators=(",", ":"), allow_nan=False)), encoding="utf8"
    )
    print(comp[["final", "performance", "annualise", "repli_max", 2026, "daily", "recent", "stress"]].round(4).head(11))
    print({k: v for k, v in data.items() if k not in ("models", "table", "sensitivity")})


if __name__ == "__main__":
    report()
