"""E101. Sensitivity to ownership, overlapping launches and common dates."""

import json
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.us_e101_review import DOC, KEY, e, observations, paired, prior, scopes, summarize


def read(name):
    return prior.read(name, DOC)


def isolate(r):
    # A title can leave the shortlist while the pilot still holds it.
    r = r.copy()
    gone = r.state.eq("removed")
    r.loc[gone & r.still_owned.eq(0), "state"] = "removed_free"
    r.loc[gone & r.still_owned.eq(r.lost), "state"] = "removed_owned"
    r.loc[r.state.eq("removed"), "state"] = "removed_partial"
    return r


def block_check(frame, dates, n=10, draws=5000):
    """Equal weight for each matched trading date, circular calendar blocks, descriptive only."""
    s = frame.groupby("entry").gap.mean().reindex(dates).to_numpy()
    if np.isfinite(s).sum() < n:
        raise ValueError("Too few dates")
    rng = np.random.default_rng(101)
    starts = rng.integers(len(s), size=(draws, (len(s) + n - 1) // n))
    samples = s[(starts[:, :, None] + np.arange(n)) % len(s)].reshape(draws, -1)[:, : len(s)]
    means = np.nanmean(samples, axis=1)
    lo, hi = np.nanquantile(means, [0.025, 0.975])
    return {
        "pairs": len(frame),
        "dates": np.isfinite(s).sum(),
        "wins": int((s > 0).sum()),
        "mean": np.nanmean(s),
        "lower": lo,
        "upper": hi,
    }


def analyze():
    events = read("events")
    panel = scopes(events).merge(read("prices"), on=KEY, how="left", validate="many_to_one")
    panel = isolate(panel)
    split = summarize(observations(panel, 5), ["scope", "state"])
    strict = observations(panel, 5, True)
    owners = paired(strict.replace({"state": {"removed_owned": "removed"}}))
    a = read("matched")
    dates = prior.read("signals").query("offset==20 and bp==8").entry.tolist()
    rows = []
    for label, table in [("all", a), ("owned", owners)]:
        for h, g in table.query('scope=="rolling" and comparison=="both"').groupby("horizon"):
            rows.append({"sample": label, "horizon": h, **block_check(g, dates)})
    # When some votes remain, tell a new pilot from one renewing its proposal.
    active = panel[(panel.scope == "rolling_live") & panel.state.str.startswith("removed")].copy()
    active["rotation"] = np.select(
        [active.new.eq(0), active.new.eq(active.now)], ["renewal", "replacement"], default="both"
    )
    active["state"] = active.rotation
    turnover = summarize(observations(active, 5), ["scope", "state"])
    # Actual opening orders in the E98-B reference, kept outside the decision features.
    buys = (
        prior.read("orders")
        .query("arm=='A' and bp==8 and reason=='OPEN'")
        .drop(columns="entry")
        .rename(columns={"day": "entry"})
    )
    keys = ["offset", *KEY]
    alerts = events[events.widening & events.requested].merge(
        buys[keys + ["qty"]], on=keys, how="left", validate="one_to_one"
    )
    alerts["executed"] = alerts.qty.notna()
    return {
        "alert_fills": alerts,
        "ownership": split,
        "owned_pairs": owners,
        "blocks": pd.DataFrame(rows),
        "turnover": turnover,
    }


def plot(summary, counts, path):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    ink, green, blue, grey = "#162f45", "#00766c", "#365da1", "#697e94"
    totals = counts[counts.scope == "rolling"].sum(numeric_only=True)
    data = summary[summary.scope == "rolling"]
    with plt.rc_context({"text.color": ink, "font.size": 11, "ytick.color": ink, "xtick.color": ink}):
        fig, (left, right) = plt.subplots(1, 2, figsize=(12, 5.3), gridspec_kw={"width_ratios": [1, 1.25]})
        fig.subplots_adjust(left=0.06, right=0.97, top=0.70, bottom=0.22, wspace=0.25)
        fig.text(0.055, 0.90, "E101   |   Quand un pilote cesse de proposer un titre", size=19, weight="bold")
        fig.text(
            0.055,
            0.82,
            "139 départs de 40 séances   •   3 février au 16 octobre 2026   •   Cinq pilotes simulés",
            size=12,
        )
        left.set_title("Voix perdues lors des baisses", loc="left", color=ink, weight="bold", pad=14)
        for i, (name, key, color) in enumerate(
            [
                ("Toujours admissible et détenu", "held", green),
                ("Sorti de la présélection", "removed", blue),
                ("Admissible et non détenu", "other", grey),
            ]
        ):
            rate = 100 * totals[key] / totals.lost
            left.barh(i, rate, color=color, height=0.27)
            left.text(0, i - 0.25, name, va="center")
            left.text(rate + 2, i, f"{rate:.1f} %".replace(".", ","), va="center", color=color, weight="bold")
        left.set_ylim(2.45, -0.55)
        left.set_xlim(0, 82)
        left.axis("off")
        right.set_title("Évolution moyenne du cours après le signal", loc="left", color=ink, weight="bold", pad=14)
        for i, (key, color, name) in enumerate(
            [("held", green, "Détenu et admissible"), ("removed", blue, "Sorti de la présélection")]
        ):
            values = data[data.state == key].set_index("horizon").loc[[1, 5, 10], "mean"] * 100
            x = np.arange(3) + 0.19 * (2 * i - 1)
            right.bar(x, values, width=0.35, color=color, label=name)
            for x0, y in zip(x, values, strict=True):
                right.text(
                    x0, y + 0.045, f"{y:.2f} %".replace(".", ","), ha="center", color=color, weight="bold", fontsize=10
                )
        right.set_xticks(range(3), ["1 séance", "5 séances", "10 séances"])
        right.set_ylim(0, 2.2)
        right.set_yticks([])
        right.spines[:].set_visible(False)
        right.tick_params(length=0)
        right.legend(loc="upper left", bbox_to_anchor=(-0.04, -0.11), ncol=2, frameon=False, fontsize=10)
        fig.text(
            0.055,
            0.048,
            "À gauche, les départs se chevauchent. À droite, chaque date et titre compte une fois par groupe, hors frais et dividendes.",
            size=10,
        )
        fig.savefig(path, dpi=130)
        plt.close(fig)


def main():
    report = json.loads((DOC / "review.json").read_bytes())
    for name, value in report["sha256"].items():
        if e.digest(Path(name)) != value:
            raise ValueError(name)
    outputs = analyze()
    for name, data in outputs.items():
        data.to_csv(DOC / f"{name}.csv", index=False)
    plot(read("summary"), read("counts"), DOC / "e101.png")
    files = [DOC / f"{name}.csv" for name in outputs] + [
        DOC / "e101.png",
        DOC / "review.json",
        Path("scripts/research/us_e101_checks.py"),
        Path("tests/test_us_e101_retraits.py"),
    ]
    for path in files:
        report["sha256"][path.as_posix()] = e.digest(path)
    (DOC / "manifest.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(outputs["blocks"].to_string(index=False))


if __name__ == "__main__":
    main()
