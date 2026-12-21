"""Rejeu descriptif du détecteur sur les extraits bruts figés de l'audit du 20/12/2026."""

from pathlib import Path

import pandas as pd
import pandas_market_calendars as mcal

from service.long_us.data import BREAKS
from service.long_us.detector import detect
from service.long_us.monitor import ROOT, measures, outcomes, publish

AUDIT = Path("artifacts/research/us_batch_long_20261220")
BATCHES = {
    "bars": "daily_bars_sync",
    "events": "corporate_actions_sync",
    "iv": "oracle_options_indicative_snapshot",
    "borrow": "borrow_status_snapshot",
    "opening": "oracle_opening_window_sync",
    "macro": "public_macro_snapshot_sync",
    "sector": "security_master_snapshot",
}


def load():
    runs = pd.read_parquet(AUDIT / "runs.parquet").set_index("run_id")
    sources = {}
    for name, batch in BATCHES.items():
        raw = pd.read_parquet(AUDIT / ("snap.parquet" if name == "iv" else name + ".parquet"))
        if "symbol" in raw and "bars" in sources:
            raw = raw[raw.symbol.isin(sources["bars"].symbol.unique())]
        data = raw.join(runs.loc[runs.batch_name.eq(batch), ["finished_at", "status"]], on="run_id", how="inner")
        data = (
            data[data.status.isin(["COMPLETED", "COMPLETED_WITH_WARNINGS"])].dropna(subset=["t", "finished_at"]).copy()
        )
        data["t"] = data[["t", "finished_at"]].max(axis=1)
        if "d" in data:
            data["d"] = pd.to_datetime(data.d)
        sources[name] = data
    fund = pd.read_parquet(AUDIT / "fund.parquet").rename(
        columns={"net_margin": "margin", "fiscal_period_end": "period_end"}
    )
    symbols = sources["bars"].symbol.unique()
    fund = fund[fund.form.isin(["10-Q", "10-K"]) & fund.source.eq("SEC_EDGAR") & fund.symbol.isin(symbols)].copy()
    fund["d"] = pd.to_datetime(fund.d)
    fund["period_end"] = pd.to_datetime(fund.period_end)
    sources["fund"] = fund
    return sources


def replay():
    raw = load()
    dates = mcal.get_calendar("NYSE").schedule("2026-08-15", "2026-12-16").index
    bars = raw["bars"]
    events = raw["events"][raw["events"].kind.isin(BREAKS)]
    b = raw["borrow"]
    m = raw["macro"]
    sector = raw["sector"]
    opening = raw["opening"]
    fund = raw["fund"]
    iv = raw["iv"]
    results = []
    for i in range(dates.get_loc("2026-09-21"), len(dates) - 9):
        day = dates[i]
        prior = dates[i - 13 : i]
        window = dates[i : i + 10]
        # Le classement ne voit aucune sortie. Les résultats utilisent les cours du même extrait.
        frame, report = detect(
            day,
            prior,
            {
                "bars": bars[bars.d.isin(prior)],
                "events": events[events.d.between(prior[0], day)],
                "iv": iv[iv.d.isin(prior[-3:])],
                "borrow": b[b.t.between(day - pd.Timedelta(days=7), day, inclusive="left")],
                "sector": sector[
                    sector.d.between(day - pd.Timedelta(days=30), day, inclusive="left") & sector.sector.notna()
                ],
                "macro": m[
                    m.d.between(day - pd.Timedelta(days=30), day, inclusive="left") & m.k.eq("TREASURY_CMT_NOMINAL_10Y")
                ],
                "opening": opening[opening.d == prior[-1]],
                "fund": fund[fund.d.between(day - pd.Timedelta(days=580), day, inclusive="left")],
            },
        )
        row = {key: report[key] for key in ["session", "eligible", "selected", "quality", "opening", "status"]}
        if not frame.empty:
            row.update(measures(outcomes(frame, window, bars, events)))
        results.append(row)
    summary = pd.DataFrame(results)
    ROOT.mkdir(exist_ok=True, parents=True)
    publish(ROOT, "audit.csv", summary.to_csv(index=False))
    valid = summary[summary.selected > 0]
    print("Dates", len(valid), "/", len(summary))
    print(valid.filter(regex="_net$|_win$").mean())
    print(valid.groupby(valid.session.str[:7]).detector_net.agg(["size", "mean"]))


if __name__ == "__main__":
    replay()
