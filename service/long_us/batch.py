"""Entrée du planificateur commun pour la simulation LONG du matin."""

import pandas as pd

from service.forward_pit.outcomes import Outcome

from . import data, monitor
from .__main__ import clock, generate, plan
from .report import dashboard


def collect(engine, cfg, run_id, dry_run):
    root = monitor.MORNING_ROOT
    now = clock()
    day = now.tz_localize("UTC").tz_convert("Europe/Paris").date()
    try:
        plan(day, now, decision_cutoff=data.morning_cutoff)
    except ValueError as exc:
        return Outcome(details={"skip_reason": str(exc), "session": str(day)})
    if dry_run:
        return Outcome(details={"session": str(day), "cutoff_utc": data.morning_cutoff(pd.Timestamp(day)).isoformat()})
    root.mkdir(parents=True, exist_ok=True)
    with engine.connect() as con:
        con.exec_driver_sql("START TRANSACTION READ ONLY")
        try:
            key = generate(con, root, None, now, decision_cutoff=data.morning_cutoff)
            report, _ = monitor.read(key)
            summary = monitor.follow(con, root, clock())
        finally:
            con.rollback()
    dashboard(root, summary)
    warnings = []
    if report["status"] == "ABSTENTION_COUVERTURE":
        warnings.append("Couverture IV insuffisante : abstention.")
    if report["mode"] == "rejeu":
        warnings.append("Calcul après ouverture : observation historique.")
    return Outcome(
        requested=report["liquid"],
        received=report["eligible"],
        persisted=report["selected"],
        empty=report["liquid"] - report["eligible"],
        warnings=warnings,
        details={
            "session": report["session"],
            "mode": report["mode"],
            "decision_status": report["status"],
            "cutoff_utc": report["cutoff_utc"],
            "quality": report["quality"],
            "coverage_iv": report["coverage_iv"],
            "report": str(key),
        },
    )
