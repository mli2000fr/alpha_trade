"""Lectures MySQL bornées. Tous les instants en base sont en UTC sans fuseau."""

from datetime import timedelta

import pandas as pd
from sqlalchemy import text

BREAKS = ("split", "reverse_split", "spinoff", "spinoff_from", "ticker_adopted", "ticker_retired", "delisted")


def cutoff(day):
    return day + pd.Timedelta(hours=13)


def morning_cutoff(day):
    """06:10 Paris, avant le départ du PC et avec gestion du changement d'heure."""
    return (day + pd.Timedelta(hours=6, minutes=10)).tz_localize("Europe/Paris").tz_convert(None)


def ny(day):
    return day.tz_localize("America/New_York").tz_convert("UTC").tz_localize(None)


def collected(con, table, batch, columns, where, params, group=""):
    # Qualifier le lot, y compris sa fin, avant tout agrégat de contrats ou de minutes.
    know = "greatest(s.available_at,s.observed_at,r.finished_at)"
    sql = f"""
              SELECT {columns}, {f"max({know})" if group else know} t, s.run_id, r.status
              FROM {table} s JOIN pit_collection_runs r ON r.run_id=s.run_id
              WHERE r.batch_name=:batch AND r.status IN ('COMPLETED','COMPLETED_WITH_WARNINGS')
              AND {know}<:cut AND {where}"""
    if group:
        sql += f" GROUP BY s.run_id,r.status,{group}"
    out = pd.read_sql_query(text(sql), con, params={**params, "batch": batch})
    if "d" in out:
        out["d"] = pd.to_datetime(out.d)
    return out


def prices(con, start, end, limit):
    p = {"start": start, "end": end, "cut": limit}
    bars = collected(
        con,
        "stock_bars_daily_versions",
        "daily_bars_sync",
        "s.symbol,s.trade_date d,s.open o,s.close c,s.volume v,s.id",
        "s.trade_date between :start and :end and s.provider='business_quant' and s.adjustment_mode='raw'",
        p,
    )
    events = collected(
        con,
        "corporate_action_source_events",
        "corporate_actions_sync",
        "s.symbol,s.effective_date d,s.action_type kind",
        "s.effective_date between :start and :end",
        p,
    )
    return bars, events[events.kind.isin(BREAKS)]


def inputs(con, day, prior, *, decision_cutoff=cutoff):
    limit = decision_cutoff(day)
    bars, events = prices(con, prior[0], day, limit)
    p = {"day": day, "cut": limit}
    borrow = collected(
        con,
        "stock_borrow_status_snapshots",
        "borrow_status_snapshot",
        "s.symbol,s.tradable",
        "s.observed_at>=date_sub(:day,interval 7 day) and s.observed_at<:day",
        p,
    )
    sector = collected(
        con,
        "security_master_snapshots",
        "security_master_snapshot",
        "s.symbol,s.sector,s.snapshot_date d",
        "s.snapshot_date>=date_sub(:day,interval 30 day) and s.snapshot_date<:day and s.sector is not null",
        p,
    )
    macro = collected(
        con,
        "macro_public_observation_versions",
        "public_macro_snapshot_sync",
        "s.period_end d,s.value_num val",
        """s.period_end>=date_sub(:day,interval 30 day) and s.period_end<:day
        and s.metric_key='TREASURY_CMT_NOMINAL_10Y' and s.value_num is not null""",
        p,
    )
    # Cette table ne dispose pas d'un run_id. Contrôler réception et période en plus de la date de dépôt.
    fund = pd.read_sql_query(
        text("""select symbol, trade_date d, fiscal_period_end period_end, form,
        greatest(fetched_at,available_date) t, roe, net_margin margin, revenue_growth_yoy growth
        from stock_fundamentals_daily where source='SEC_EDGAR' and form in ('10-Q','10-K')
        and trade_date>=date_sub(:day,interval 580 day) and trade_date<:day
        and greatest(fetched_at,available_date)<:cut and datediff(trade_date,fiscal_period_end) between 0 and 120"""),
        con,
        params=p,
        parse_dates=["d", "period_end"],
    )
    windows = []
    for d, following in zip(prior[-3:], [*prior[-2:], day], strict=True):
        # Les trois instantanés sont figés chacun avant la séance immédiatement suivante.
        frame = collected(
            con,
            "stock_option_snapshots",
            "oracle_options_indicative_snapshot",
            """s.underlying_symbol symbol,
            avg(if(s.option_type='CALL',s.implied_volatility,null)) ci,
            avg(if(s.option_type='PUT',s.implied_volatility,null)) pi""",
            """s.provider='alpaca' and s.feed='indicative' and s.observed_at>=:start and s.observed_at<:end and
            s.expiration_date between date_add(:d,interval 3 day) and date_add(:d,interval 25 day)""",
            {"cut": decision_cutoff(following), "start": ny(d), "end": ny(d + timedelta(days=1)), "d": d},
            "s.underlying_symbol",
        )
        windows.append(frame.assign(d=d))
    iv = pd.concat([w for w in windows if not w.empty] or windows[:1], ignore_index=True)
    start = ny(prior[-1] + pd.Timedelta(hours=9, minutes=30))
    opening = collected(
        con,
        "stock_opening_window_bar_versions",
        "oracle_opening_window_sync",
        """s.symbol,count(*) n,count(distinct s.bar_timestamp) nu,
        max(if(s.bar_timestamp=:start,s.open,null)) a,max(if(s.bar_timestamp=:last,s.close,null)) z""",
        """s.session_name='OPEN' and s.provider='alpaca' and s.feed='sip' and s.adjustment_mode='raw'
        and s.available_at>=:start and s.available_at<:cut
        and s.bar_timestamp between :start and :last""",
        {"cut": limit, "start": start, "last": start + timedelta(minutes=59)},
        "s.symbol",
    )
    return {
        "bars": bars,
        "events": events,
        "borrow": borrow,
        "sector": sector,
        "macro": macro,
        "fund": fund,
        "iv": iv,
        "opening": opening,
    }
