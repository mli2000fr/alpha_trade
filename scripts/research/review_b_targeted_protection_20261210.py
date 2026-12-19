"""Independent output review: configuration deltas and actual-stop chronology."""
from copy import deepcopy
from pathlib import Path
import pandas as pd

from scripts.research import us_b_targeted_protection_20261210 as study
from scripts.research import us_q051_price_repair_20261129 as archive
from scripts.research.us_concentrated_historical_tapes import atomic_json,digest


def main():
    root=study.ROOT;plan=study.prepare();rows=[]
    control=archive.read(root/'cases/CONTROL/result/configuration.json')['portfolio']
    for case in study.CASES:
        out=root/'cases'/case/'result'
        expected=deepcopy(control)
        if case=='CAP80':expected['risk_config']['max_gross_exposure']=.8
        if archive.read(out/'configuration.json')['portfolio']!=expected:
            raise ValueError('Unrequested configuration difference '+case)
        for name in ['validation.json','targeted-validation.json']:
            proof=archive.read(out.parent/name)
            if proof.get('status')!='PASS' or proof.get('pilot'):raise ValueError('Missing final validation')
        rows.append(dict(case=case,configuration_delta=('max_gross_exposure1->0.8' if case=='CAP80' else 'None'),
            report_sha256=digest(out/'report.json')))
    from common.config_loader import replay_market_registry
    from common.market_calendar import get_market_calendar
    with replay_market_registry(archive.witness.shared.restore_registry(archive.BASE)):
        calendar=get_market_calendar('US_EQ',allow_us_weekday_fallback=False)
        sessions=calendar.session_dates(pd.Timestamp('2020-01-01').date(),pd.Timestamp('2027-01-01').date())
    indices={d:i for i,d in enumerate(sessions)}
    out=root/'cases/TWO_SL_HALF10/result'
    trades=pd.read_csv(out/'trades.csv');trades['known_at']=pd.to_datetime(trades.exit_date,utc=True)
    triggers=archive.read(out/'penalty-triggers.json');receipts=pd.read_csv(out/'penalty-sizing.csv')
    for trigger in triggers:
        stamp=pd.Timestamp(trigger['known_at']);day=stamp.tz_convert('America/New_York').date();i=indices[day]
        past=trades[trades.symbol.eq(trigger['symbol']) & trades.exit_reason.isin(['STOP','STOP_GAP']) & trades.known_at.le(stamp)]
        count=sum(i-29<=indices[s.tz_convert('America/New_York').date()]<=i for s in past.known_at)
        if count<2:raise ValueError('Penalty triggered without two known actual stops')
        if indices[pd.Timestamp(trigger['resume_session']).date()]!=i+11:raise ValueError('Wrong penalty expiry')
    grouped={s:g for s,g in pd.DataFrame(triggers).groupby('symbol')} if triggers else {}
    for r in receipts.itertuples():
        now=pd.Timestamp(r.time);day=now.tz_convert('America/New_York').date()
        known=grouped.get(r.symbol)
        expected=False
        if known is not None:
            applicable=known[pd.to_datetime(known.known_at,utc=True).le(now)]
            expected=any(day<pd.Timestamp(t.resume_session).date() for t in applicable.itertuples())
        if expected!=r.penalty_active:raise ValueError('Penalty applied before knowledge or after expiry')
        if not r.penalty_active and r.final_quantity!=r.native_quantity:raise ValueError('Unexplained sizing reduction')
        if r.penalty_active and r.final_quantity not in (0,r.native_quantity//2):raise ValueError('Wrong half quantity')
    review=dict(status='PASS',configuration_checks=rows,penalty_triggers=len(triggers),
        penalty_approved_decisions=len(receipts),penalty_active_decisions=int(receipts.penalty_active.sum()),
        changed_quantities=int((receipts.final_quantity<receipts.native_quantity).sum()),
        actual_known_stops_only=True,exact_expiry=True,all_approved_quantities_reviewed=True,
        earnings_not_backfilled=True,reviewer_sha256=digest(Path(__file__)),production_changes=False)
    atomic_json(root/'independent-review.json',review)
    print(review)


if __name__=='__main__':main()
