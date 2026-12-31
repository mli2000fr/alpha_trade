"""Plot E48 comparisons and fingerprint the audit sources and outputs."""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from scripts.research.us_e48_identite import DOC, LIVE, MODELS, B, digest, js


def chart():
    r = pd.read_csv(DOC / "accounts.csv").query("bp==8").pivot(index="arm", columns="mode", values="end")
    r = r.loc[["E43", "E42", "E47", "E44", "B29"]]
    diff = r.deduplicate - r.original
    c = pd.read_csv(DOC / "pipeline_cases.csv").query('symbol=="SATS"')
    ink, gray = "#122e48", "#495e72"
    teal, pale, rust = "#00756b", "#d8e6ef", "#b64931"
    fig, (a, b) = plt.subplots(1, 2, figsize=(12, 5.25), gridspec_kw={"width_ratios": [1.25, 1]})
    fig.subplots_adjust(left=0.095, right=0.96, bottom=0.22, top=0.67, wspace=0.27)
    fig.text(
        0.035, 0.895, "E48   /   Deux problèmes d’identité dans les données US", fontsize=20, weight="bold", color=ink
    )
    fig.text(
        0.035,
        0.806,
        "EXPI et AGNT désignent une seule action. Le symbole SATS, lui, a changé d’émetteur.",
        fontsize=13,
        color=gray,
    )
    a.set_title(
        "Effet du retrait du doublon avant le pilote",
        loc="left",
        x=-0.125,
        color=ink,
        weight="bold",
        fontsize=12,
        pad=14,
    )
    a.barh(range(len(r)), diff, color=np.where(diff > 0, teal, rust), height=0.60)
    a.set_yticks(range(len(r)), r.index)
    a.axvline(0, color=gray, lw=0.7)
    a.set_xlim(-7300, 12500)
    for i, n in enumerate(diff):
        a.text(
            n + (240 if n > 0 else -240),
            i,
            f"{n:+,.0f} $".replace(",", " "),
            va="center",
            ha="left" if n > 0 else "right",
            color=ink,
            weight="bold",
            fontsize=10,
        )
    a.set_xticks([])
    a.invert_yaxis()
    a.tick_params(length=0, pad=7, labelcolor=ink)
    a.spines[:].set_visible(False)
    b.set_title("SATS dans les cinq séances de décembre", loc="left", color=ink, weight="bold", fontsize=12, pad=14)
    b.set_xlim(-0.5, 4.5)
    b.set_ylim(-0.3, 3.8)
    b.axis("off")
    for i, (label, n) in enumerate(
        [
            ("Classé par Oracle", len(c)),
            ("Dans les 179 premiers", c.oracle_rank.le(179).sum()),
            ("Avec un score LONG", c.long_probability.count()),
            ("Retenu par le pilote", c.after.sum()),
        ]
    ):
        y = 3 - i
        b.text(-0.48, y, label, va="center", fontsize=10.5, color=ink)
        b.scatter(np.arange(5) * 0.37 + 2.10, [y] * 5, s=160, c=[teal] * n + [pale] * (5 - n), linewidths=0)
        b.text(4, y, f"{n}/5", va="center", ha="left", weight="bold", color=ink, fontsize=11)
    fig.text(
        0.035,
        0.114,
        "À gauche, variation du capital final par rapport au rejeu initial, de janvier 2023 à octobre 2026 avec 0,08 % de frais par côté.",
        color=gray,
        fontsize=10,
    )
    fig.text(
        0.035,
        0.055,
        "À droite, sélections PAPER du 18 au 24 décembre 2026. Aucun ordre SATS dans les 36 ordres conservés.",
        color=gray,
        fontsize=10,
    )
    fig.savefig(DOC / "e48.png", dpi=135)
    plt.close(fig)


def main():
    chart()
    files = [
        *DOC.glob("*.csv"),
        DOC / "protocole.md",
        DOC / "e48.png",
        *Path("scripts/research").glob("us_e48*.py"),
        Path("tests/test_us_e48_identite.py"),
        B / "rankings.parquet",
        B / "models.json",
        DOC.parent / "us_e47_essoufflement_20261227" / "manifest.json",
        DOC.parent / "us_e43_deux_tailles_20261227" / "choices.csv",
        DOC.parent / "us_e47_essoufflement_20261227" / "signals.csv",
    ]
    for folder in [LIVE, *[MODELS / v["batch_id"] / "oracle_path" for v in js(B / "models.json").values()]]:
        files.extend(
            [
                folder / "protocol.json",
                folder / "labels.parquet",
                folder / "feature_profile.json",
                *folder.glob("folds/*/done.json"),
                *folder.glob("chunks/*/done.json"),
            ]
        )
    files.append(LIVE / "directional/manifest.json")
    hashes = {p.as_posix(): digest(p) for p in sorted(files)}
    (DOC / "manifest.json").write_text(json.dumps({"hashes": hashes, "audit_only": True}, indent=2), encoding="utf-8")
    print(len(hashes), "hashes")


if __name__ == "__main__":
    main()
