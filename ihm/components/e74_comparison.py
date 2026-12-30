"""One common E49 sample at 100,000 USD, independent of the legacy 4,000 USD comparison."""

import hashlib
import json
from pathlib import Path

import pandas as pd
import streamlit as st

from common.virtual_portfolios import DEFAULT_CAPITAL, E74, E80, E83, E98

ARCHIVE = Path(__file__).resolve().parents[2] / "doc/backtesting/us_e72_progression_20261228"
RULES = {"E74-C5": ("C5", "N"), "E74-C5-D": ("C5", "E71D"), "E74-B5": ("B5", "N"), "E74-B5-C": ("B5", "C")}


def historical(folder=ARCHIVE, *, pooled=False, group=None):
    hashes = json.loads((folder / "manifest.json").read_bytes())["sha256"]

    def read(name):
        file = folder / name
        archive = group or ("us_e80_mutualisation_20261229" if pooled else "us_e72_progression_20261228")
        expected = hashes[f"doc/backtesting/{archive}/{name}"]
        with file.open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != expected:
                raise ValueError("Archive E74 modifiée")
            stream.seek(0)
            return pd.read_csv(stream)

    family = {
        "us_e83_pilotes_20261229": "E83",
        "us_e87_priorite_20261229": "E87",
        "us_e96_dispersion_20261229": "E96",
        "us_e105_protection_20261230": "E105",
    }.get(group)
    protected = family in ("E87", "E96", "E105")
    curves = read("daily.csv" if pooled else "equity.csv")
    totals = read("accounts.csv")
    frames = {}
    rows = []
    rules = {m: (None, m[-1]) for m in E80} if pooled else RULES
    if group:
        rules = {m: (None, m[-1]) for m in E83 if m.startswith(family + "-")}
    if family == "E105":
        rules = {"E98-B": (None, "A"), "E105-B": (None, "B")}
    for mode, (selection, arm) in rules.items():

        def sample(data, selection=selection, arm=arm):
            return data[
                (True if pooled else data.selection == selection)
                & (data.arm == arm)
                & (data.bp == 8)
                & (data.period == ("launch" if protected else "continuous"))
                & (data.offset.eq(20) if protected else True)
            ]

        f = sample(curves)[["date", "nav"]].copy()
        stats = sample(totals)
        if (
            len(stats) != 1
            or len(f) != (178 if protected else 198)
            or not f.date.is_unique
            or not f.date.is_monotonic_increasing
            or abs(f.nav.iloc[-1] - stats.end.iloc[0]) > 1e-6
        ):
            raise ValueError("Parcours E74 incomplet")
        f = pd.concat(
            [pd.DataFrame({"date": ["2026-02-02" if protected else "2026-01-02"], "nav": [DEFAULT_CAPITAL]}), f],
            ignore_index=True,
        )
        f["index"] = f.index
        f["day"] = pd.to_datetime(f.date).dt.date
        if frames and not f.day.equals(next(iter(frames.values())).day):
            raise ValueError("Périodes E74 différentes")
        f["return_pct"] = 100 * (f.nav / DEFAULT_CAPITAL - 1)
        f["dd_pct"] = 100 * (f.nav / f.nav.cummax() - 1)
        frames[mode] = f
        rows.append(
            {
                "Portefeuille": ({**E83, **E98} if group else E80 if pooled else E74)[mode],
                "Capital final ($)": round(f.nav.iloc[-1], 2),
                "Rendement (%)": round(f.return_pct.iloc[-1], 2),
                "Recul maximal en séance (%)": round(100 * stats.dd.iloc[0], 2),
                "Achats": int(stats.buys.iloc[0]),
            }
        )
    return frames, rows


def render(*, include_e80=False, include_e83=False):
    from ihm.components.pilot_performance import build_pilot_figure
    from ihm.services.pilot_performance import common_period

    try:
        frames, rows = historical()
    except (OSError, ValueError, TypeError, KeyError, IndexError):
        st.warning("Comparaison E74 indisponible. Vérifiez les archives E72.")
        return
    names = E74.copy()
    if include_e80:
        try:
            pair, stats = historical(ARCHIVE.parent / "us_e80_mutualisation_20261229", pooled=True)
            if not next(iter(pair.values())).day.equals(next(iter(frames.values())).day):
                raise ValueError("Périodes incompatibles")
            frames.update(pair)
            rows.extend(stats)
            names.update(E80)
        except (OSError, ValueError, TypeError, KeyError, IndexError):
            st.warning("Archives E80 indisponibles ou incohérentes.")
    if include_e83:
        for folder in ("us_e83_pilotes_20261229", "us_e87_priorite_20261229", "us_e96_dispersion_20261229",
                       "us_e105_protection_20261230"):
            try:
                extra, _ = historical(ARCHIVE.parent / folder, pooled=True, group=folder)
                for curve in extra.values():
                    if curve.day.tolist() != next(iter(frames.values())).day.tolist()[-len(curve) :]:
                        raise ValueError("Dates incompatibles")
                frames.update(extra)
                names.update({m: {**E83, **E98}[m] for m in extra})
            except (OSError, ValueError, TypeError, KeyError, IndexError):
                st.warning(f"Archive indisponible ou incohérente · {folder}")
        st.caption(
            "Simulation historique E49 · 100 000 $ par compte au démarrage · 0,08 % de frais par côté. "
            "E87-B, E96-C, E98-B et E105-B démarrent après 20 séances. Les soldes incluent les opérations antérieures à la période commune."
        )
    else:
        st.caption(
            "Simulation historique E49 · 100 000 $ par compte au 2 janvier 2026 · 198 séances du 5 janvier au 16 octobre "
            "· 0,08 % de frais par côté. Le suivi quotidien commence séparément dans Portefeuilles virtuels."
        )
    choice = st.multiselect(
        "Portefeuilles virtuels", list(names.values()), default=list(names.values()), key="bt_e74_selection"
    )
    if choice:
        dollar = st.radio("Unité", ["Rendement (%)", "Capital ($)"], key="bt_e74_unit", horizontal=True)
        selected = {m: f for m, f in frames.items() if names[m] in choice}
        if include_e83:
            selected = {m: f for m, (f, _) in common_period({m: (f, {}) for m, f in selected.items()}).items()}
            dates = next(iter(selected.values())).day
            st.caption(
                f"Période commune du {dates.iloc[0]:%d/%m/%Y} au {dates.iloc[-1]:%d/%m/%Y} · {len(dates) - 1} séances."
            )
            rows = [
                {
                    "Portefeuille": names[m],
                    "Solde initial ($)": round(f.nav.iloc[0], 2),
                    "Capital final ($)": round(f.nav.iloc[-1], 2),
                    "Rendement (%)": round(f.return_pct.iloc[-1], 2),
                    "Recul maximal aux clôtures (%)": round(f.dd_pct.min(), 2),
                }
                for m, f in selected.items()
            ]
        st.plotly_chart(
            build_pilot_figure(None, e74=selected, e80=selected, e83=selected, dollars=dollar == "Capital ($)"),
            key="bt_e74_chart",
            width="stretch",
        )
        st.dataframe([r for r in rows if r["Portefeuille"] in choice], hide_index=True, width="stretch")
        if not include_e83:
            st.caption(
                "Le graphique mesure les reculs aux clôtures. Le tableau tient aussi compte des variations en séance."
            )
