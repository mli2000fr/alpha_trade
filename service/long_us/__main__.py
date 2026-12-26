"""python -m service.long_us [--date AAAA-MM-JJ]"""

import argparse
from datetime import UTC, datetime

import pandas as pd
import pandas_market_calendars as mcal

from database.connection import get_sqlalchemy_engine

from . import data, monitor
from .detector import detect
from .report import dashboard


def clock():
    return pd.Timestamp(datetime.now(UTC)).tz_localize(None)


def plan(requested, now, *, decision_cutoff=data.cutoff):
    target = pd.Timestamp(requested) if requested else now.normalize()
    schedule = mcal.get_calendar("NYSE").schedule(target - pd.Timedelta(days=45), target + pd.Timedelta(days=30))
    if requested:
        if target not in schedule.index or decision_cutoff(target) > now:
            raise ValueError("Séance NYSE absente ou heure de décision encore à venir.")
        day = target
    else:
        day = schedule.index[schedule.index.map(decision_cutoff) <= now][-1]
    pos = schedule.index.get_loc(day)
    return schedule.index[pos - 13 : pos], schedule.iloc[pos : pos + 10]


def generate(con, root, requested, now, *, decision_cutoff=data.cutoff):
    prior, period = plan(requested, now, decision_cutoff=decision_cutoff)
    day = period.index[0]
    opening = period.market_open.iloc[0].tz_convert(None)
    mode = "prospectif" if now < opening else "rejeu"
    session = str(day.date())
    if requested is None and (root / "prospectif" / session).exists():
        return root / "prospectif" / session
    existing = root / mode / session
    if existing.exists():
        return existing
    if decision_cutoff is data.cutoff:
        sources = data.inputs(con, day, prior)
    else:
        sources = data.inputs(con, day, prior, decision_cutoff=decision_cutoff)
    frame, report = detect(day, prior, sources, decision_cutoff=decision_cutoff)
    created = clock()
    if created >= opening:
        mode = "rejeu"
    report.update(
        mode=mode,
        created_utc=created.isoformat() + "Z",
        sessions=period.index.strftime("%Y-%m-%d").tolist(),
        exit_day=str(period.index[-1].date()),
        exit_close_utc=period.market_close.iloc[-1].tz_convert(None).isoformat(),
    )
    return monitor.freeze(root, report, frame)


def main():
    parser = argparse.ArgumentParser(description="Détecteur LONG US en simulation locale, lecture seule.")
    group = parser.add_mutually_exclusive_group()
    group.add_argument(
        "--date",
        type=lambda s: datetime.strptime(s, "%Y-%m-%d").date(),
        help="Date NYSE à rejouer, par défaut dernière décision à 13 h UTC.",
    )
    group.add_argument("--suivi", action="store_true", help="Actualiser uniquement les résultats arrivés à échéance.")
    parser.add_argument("--matin", action="store_true", help="Profil quotidien arrêté à 06:10 Paris.")
    args = parser.parse_args()
    root = monitor.MORNING_ROOT if args.matin else monitor.ROOT
    decision_cutoff = data.morning_cutoff if args.matin else data.cutoff
    root.mkdir(exist_ok=True, parents=True)
    with get_sqlalchemy_engine(db_name="alpha_trade").connect() as con:
        con.exec_driver_sql("START TRANSACTION READ ONLY")
        try:
            if not args.suivi:
                key = generate(con, root, args.date, clock(), decision_cutoff=decision_cutoff)
                report, _ = monitor.read(key)
                print(key, report["status"], "admissibles", report["eligible"], "retenus", report["selected"])
            summary = monitor.follow(con, root, clock())
        finally:
            con.rollback()
    dashboard(root, summary)
    print((root / "index.html").resolve())


if __name__ == "__main__":
    main()
