"""Audit model and fill coverage, publish charts and the replay evidence."""

import hashlib
import json
import shutil
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from scripts.research.us_e50_inputs import DOC, OLD, OUT, PREVIOUS, REPORT, e49
from scripts.research.us_e51_replay import changes, purchases


def coverage(folder):
    quality = pd.read_csv(folder / "quality.csv").set_index(["entry", "symbol"]).method
    sessions = pd.read_csv(folder / "equity.csv").date
    orders = pd.read_csv(folder / "orders.csv")
    events = []
    for arm in orders.arm.unique():
        x = purchases(folder, arm)
        used = []
        for (start, s), row in x.iterrows():
            end = row.day if pd.notna(row.day) else sessions.iloc[-1]
            used.extend((day, s) for day in sessions[sessions.between(start, end)])
        v = quality.loc[used]
        events.append(
            {
                "arm": arm,
                "total": len(v),
                "full": v.eq("FULL").sum(),
                "partial": v.eq("PARTIAL").sum(),
                "daily": v.str.startswith("DAILY").sum(),
            }
        )
    return pd.DataFrame(events)


def figure(folder, items, title):
    values = pd.read_csv(folder / "equity.csv", index_col=0, parse_dates=True)
    fig, ax = plt.subplots(figsize=(11, 5.3), layout="constrained")
    ax.spines[:].set_visible(False)
    ax.grid(axis="y", color="#d6e0e6", lw=0.8)
    ax.tick_params(length=0, pad=7, labelcolor="#38485c")
    ax.axhline(100, color="#7c8f99", linewidth=1, linestyle="--")
    for col, name, color in items:
        s = values[col] / 1000
        ax.plot(s.index, s.values, label=f"{name}   {s.iloc[-1]:.1f}".replace(".", ","), lw=2.2, color=color)
    ax.set_xticks(
        pd.date_range("2026-01-01", "2026-06-01", freq="MS"), ["Janv.", "Févr.", "Mars", "Avr.", "Mai", "Juin"]
    )
    ax.set_title(title, loc="left", weight="bold", fontsize=16, pad=40, color="#17334b")
    ax.text(
        0,
        1.04,
        "Capital en milliers de dollars  ·  5 janvier au 17 juin 2026  ·  0,08 % par achat ou vente",
        transform=ax.transAxes,
        color="#425a70",
    )
    ax.legend(loc="upper left", frameon=False, ncol=2, fontsize=9)
    ax.set_ylim(top=max(values[c].max() / 1000 for c, _, _ in items) + 2)
    fig.savefig(folder / "courbes.png", dpi=150)
    plt.close(fig)


def seal(doc, folders):
    files = [f for f in doc.glob("*") if f.suffix in (".csv", ".png", ".json") and f.name != "manifest.json"]
    files.append(doc / "protocole.md")
    if doc == REPORT:
        files.extend(OLD / f for f in ("oracle.parquet", "ev.parquet", "p2.parquet"))
    for folder in folders:
        files.extend(
            folder / f
            for f in (
                "ranks.parquet",
                "scores.parquet",
                "bars.parquet",
                "actions.parquet",
                "tape.npz",
                "orders.csv",
                "quality.csv",
            )
        )
    files.extend(Path("scripts/research").glob("us_e5[01]_*.py"))
    hashes = {p.as_posix(): hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(files)}
    (doc / "manifest.json").write_text(json.dumps({"model": e49.BATCH, "hashes": hashes}, indent=2) + "\n")


def e50():
    for f in ("accounts", "monthly", "equity", "guides"):
        shutil.copyfile(OUT / (f + ".csv"), DOC / (f + ".csv"))
    coverage(OUT).to_csv(DOC / "coverage.csv", index=False)
    changes(purchases(OUT), purchases(OUT, "E37+E33")).to_csv(DOC / "purchases.csv")
    items = [
        ("B29_8", "B29", "#163550"),
        ("E26_8", "E26", "#967127"),
        ("E33_8", "E33", "#00887a"),
        ("E37_8", "E37", "#8171ba"),
        ("E37+E33_8", "E37 + E33", "#d54e33"),
    ]
    figure(DOC, items, "E50  ·  Priorité des achats et taille des positions")
    seal(DOC, [OUT])


def e51():
    models = {}
    for k, batch in (("old", PREVIOUS), ("new", e49.BATCH)):
        file = Path("artifacts/models") / batch / "oracle_path/directional/manifest.json"
        df = pd.DataFrame(json.loads(file.read_bytes())["models"])
        models[k] = df[df.side == "long"].set_index(["year", "symbol"]).sha256
    hashes = pd.DataFrame(models)
    stats = []
    for year, g in hashes.groupby(level="year"):
        stats.append(
            {
                "year": year,
                "old": int(g.old.count()),
                "new": int(g.new.count()),
                "common": int(g.dropna().shape[0]),
                "identical": int(g.old.eq(g.new).sum()),
            }
        )
    pd.DataFrame(stats).to_csv(REPORT / "versions.csv", index=False)
    pd.concat([coverage(f).assign(model=m) for f, m in [(OLD, "old"), (OUT, "new")]]).query("arm=='B29'").to_csv(
        REPORT / "coverage.csv", index=False
    )
    items = [("B29_8_old", "Ancien", "#8171ba"), ("B29_8_new", "E49", "#00887a")]
    figure(REPORT, items, "E51  ·  Même stratégie B29, deux générations de modèles")
    seal(REPORT, [OLD, OUT])


if __name__ == "__main__":
    e50()
    if "--both" in sys.argv:
        e51()
