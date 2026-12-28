"""One common E49 sample at 100,000 USD, independent of the legacy 4,000 USD comparison."""

import hashlib
import json
from pathlib import Path

import pandas as pd
import streamlit as st

from common.virtual_portfolios import DEFAULT_CAPITAL, E74

ARCHIVE = Path(__file__).resolve().parents[2] / "doc/backtesting/us_e72_progression_20261228"
RULES = {"E74-C5": ("C5", "N"), "E74-C5-D": ("C5", "E71D"), "E74-B5": ("B5", "N"), "E74-B5-C": ("B5", "C")}


def historical(folder=ARCHIVE):
    hashes = json.loads((folder / "manifest.json").read_bytes())["sha256"]

    def read(name):
        file = folder / name
        expected = hashes["doc/backtesting/us_e72_progression_20261228/" + name]
        with file.open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != expected:
                raise ValueError("Archive E74 modifiée")
            stream.seek(0)
            return pd.read_csv(stream)

    curves = read("equity.csv")
    totals = read("accounts.csv")
    frames = {}
    rows = []
    for mode, (selection, arm) in RULES.items():

        def sample(data, selection=selection, arm=arm):
            return data[
                (data.selection == selection) & (data.arm == arm) & (data.bp == 8) & (data.period == "continuous")
            ]

        f = sample(curves)[["date", "nav"]].copy()
        stats = sample(totals)
        if (
            len(stats) != 1
            or len(f) != 198
            or not f.date.is_unique
            or not f.date.is_monotonic_increasing
            or abs(f.nav.iloc[-1] - stats.end.iloc[0]) > 1e-6
        ):
            raise ValueError("Parcours E74 incomplet")
        f = pd.concat([pd.DataFrame({"date": ["2026-01-02"], "nav": [DEFAULT_CAPITAL]}), f], ignore_index=True)
        f["index"] = f.index
        f["day"] = pd.to_datetime(f.date).dt.date
        if frames and not f.day.equals(next(iter(frames.values())).day):
            raise ValueError("Périodes E74 différentes")
        f["return_pct"] = 100 * (f.nav / DEFAULT_CAPITAL - 1)
        f["dd_pct"] = 100 * (f.nav / f.nav.cummax() - 1)
        frames[mode] = f
        rows.append(
            {
                "Portefeuille": E74[mode],
                "Capital final ($)": round(f.nav.iloc[-1], 2),
                "Rendement (%)": round(f.return_pct.iloc[-1], 2),
                "Recul maximal en séance (%)": round(100 * stats.dd.iloc[0], 2),
                "Achats": int(stats.buys.iloc[0]),
            }
        )
    return frames, rows


def render():
    from ihm.components.pilot_performance import build_pilot_figure

    try:
        frames, rows = historical()
    except (OSError, ValueError, TypeError, KeyError, IndexError):
        st.warning("Comparaison E74 indisponible. Vérifiez les archives E72.")
        return
    st.caption(
        "Simulation historique E49 · 100 000 $ par compte au 2 janvier 2026 · 198 séances du 5 janvier au 16 octobre "
        "· 0,08 % de frais par côté. Le suivi quotidien commence séparément dans Portefeuilles virtuels."
    )
    choice = st.multiselect("Portefeuilles E74", list(E74.values()), default=list(E74.values()), key="bt_e74_selection")
    if choice:
        dollar = st.radio("Unité E74", ["Rendement (%)", "Capital ($)"], key="bt_e74_unit", horizontal=True)
        selected = {m: f for m, f in frames.items() if E74[m] in choice}
        st.plotly_chart(
            build_pilot_figure(None, e74=selected, dollars=dollar == "Capital ($)"), key="bt_e74_chart", width="stretch"
        )
        st.dataframe([r for r in rows if r["Portefeuille"] in choice], hide_index=True, width="stretch")
        st.caption(
            "Le graphique mesure les reculs aux clôtures. Le tableau tient aussi compte des variations en séance."
        )
