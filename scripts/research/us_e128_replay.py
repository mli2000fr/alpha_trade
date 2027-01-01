"""E128 · Contrefactuel rétrospectif sur signaux E127 figés, sans toucher au service."""
import shutil
import sys
from unittest.mock import patch

import pandas as pd
from threadpoolctl import threadpool_limits

from scripts.research import us_e127_replay as e, us_e127_report as report
from scripts.research.us_e128_audit import save, WORK, DOC

# Première anomalie, jamais la date d'annonce ou d'exécution normale du split.
VETO = {s: pd.Timestamp("2026-" + date) for date, names in [
    ("06-01", "ATRO SPGI"), ("06-09", "SNEX"),
    ("07-13", "AVB CLBK MNST REZI RUSHA SFBS"),
    ("11-09", "EMBJ"), ("11-30", "SITM")] for s in names.split()}


def filtered(days):
    for day, entries in days.items():
        for tag, rows in entries.items():
            entries[tag] = [r for r in rows if r.symbol not in VETO or day < VETO[r.symbol]]
    return days


def run(arm):
    assert arm in e.ROOTS
    folder = WORK / arm
    folder.mkdir(exist_ok=True, parents=True)
    for name in ("open", "low", "close", "enhanced", "slates"):
        shutil.copyfile(e.WORK / arm / f"{name}.parquet", folder / f"{name}.parquet")
    last = pd.read_parquet(e.WORK / arm / "scores.parquet", columns=["date"]).date.max()
    original = e.sim.get_slates
    with (threadpool_limits(limits=1), e.sim.profile_scope("q051_b_witness_v1"),
          patch.object(e.sim, "OUT", folder), patch.object(e.e126, "CACHE", folder),
          patch.object(e.sim, "get_slates", lambda p: filtered(original(p)))):
        e.sim.run("veto", "2021-01-04")
        e.e126.extra("veto", start="2021-01-04", last=last)


def compare(arm):
    nav, base, orders = report.audit(arm, "principal")
    with patch.object(report, "WORK", WORK):
        after, results, _ = report.audit(arm, "veto")
    pd.testing.assert_frame_equal(nav.loc[:"2026-06-01"], after.loc[:"2026-06-01"], check_exact=True)
    out = base[["final", 2026, "repli_2026"]].join(
        results[["final", 2026, "repli_2026"]].add_suffix("_veto"))
    out["delta_usd"] = out.final_veto - out.final
    out["delta_points"] = (out["2026_veto"] - out[2026]) * 100
    out["ecart_max_usd"] = (after - nav).abs().max()
    save(out.reset_index(), f"portefeuilles_{arm}")
    held = []
    transitions = pd.read_csv(DOC / "transitions.csv", sep=";", parse_dates=["date"], decimal=",")
    for row in transitions[transitions.symbol.isin(VETO) & transitions.date.ge("2026-06-01")
                           & transitions.compensation].itertuples():
        day = row.date.date().isoformat()
        hit = orders[(orders.symbol == row.symbol) & (orders.side == "sell")
                     & (orders.day >= day) & orders.entry.lt(day)]
        held.append(hit.assign(rupture=day))
    save(pd.concat(held), f"positions_{arm}")
    print(arm, out.delta_usd.describe(), out.loc[report.B29], flush=True)


if __name__ == "__main__":
    if sys.argv[1] == "compare":
        for arm in e.ROOTS:
            compare(arm)
    else:
        run(sys.argv[1])
