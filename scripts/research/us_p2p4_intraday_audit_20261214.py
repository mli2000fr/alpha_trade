from pathlib import Path
from backtesting.winner_pilot_data import DATA
from scripts.research.us_q051_price_repair_20261129 import Tape
import numpy as np
OUT=Path('artifacts/research/us_p2p4_intraday_audit/20261214-v1')
OUT.mkdir(exist_ok=True,parents=True)
from backtesting.winner_campaign_replay import build_parser,run
from pathlib import Path
import tempfile,json
from dataclasses import asdict
from backtesting.winner_pilot_book import ARCHIVE,PilotSettings
from ihm.services.backtesting_runner import BacktestRunOptions, build_backtesting_command
with tempfile.TemporaryDirectory(dir='artifacts') as dest:
 opts=BacktestRunOptions(start='2021-01-01',end='2026-10-01',equity=4000.,ml_mode='off',winner_enabled=True,winner_symbol_source='model-universe',
 winner_pilot_settings=asdict(PilotSettings(sizing='P2-P4')),winner_top_n=179,winner_per_symbol_long_enabled=True,winner_per_symbol_top_long=10,winner_per_symbol_min_long_probability=.5,winner_per_symbol_min_long_auc=.5,winner_cost_per_leg_bps=8.,winner_research_assumptions=True,winner_daily_entry_enabled=True,winner_factor_model=False,winner_drawdown_controller_enabled=False,winner_options_filter_enabled=False,winner_min_oracle_coverage=.93,oracle_batch_id=ARCHIVE,max_positions=5,account_type='margin',margin_interest_rate=.065,output_dir=dest+'/sim')
 cmd=build_backtesting_command('run',opts)
 args=build_parser().parse_args(cmd[4:])
 import pandas as pd
 from backtesting.winner_pilot_book import Book
 from unittest.mock import patch
 orig=Book.settle
 rows=[]
 def wrapped(self,day,i,prices,tape,n,*a,**kw):
    before=set(self.held)
    first=len(self.orders)
    out=orig(self,day,i,prices,tape,n,*a,**kw)
    exits={o['symbol']:o['reason'] for o in self.orders[first:] if o['side']=='sell'}
    for s in before|set(out):
        rows.append((self.name,str(day),s,exits.get(s,''),s in out))
    return out
 # Audit the frozen pre-repair cache even when the replay engine has been upgraded.
 with patch.object(Book,'settle',wrapped), patch(
     'backtesting.winner_pilot_data._archive_day', lambda paths,*args:paths):
    r=run(args)
 folder=Path(dest)/'sim'
 gaps=pd.read_csv(folder/'daily-protection-fallback.csv')
 all_rows=pd.DataFrame(rows,columns=['book','date','symbol','exit','entry']).merge(gaps,on=['date','symbol'],how='left',validate='m:1')

 account=all_rows[all_rows.book=='account'].copy()
 assert len(account)==7253 and account.reason.notna().sum()==2397
 account.to_csv(OUT/'account.csv',index=False)
 marks=pd.read_csv(folder/'equity-5m.csv',parse_dates=['timestamp'])
 times={str(k):pd.DatetimeIndex(v.timestamp)-pd.Timedelta(minutes=5) for k,v in marks.groupby(marks.timestamp.dt.date)}
 daily={k:pd.read_parquet(DATA/(k+'.parquet')) for k in ('open','low','high','close','volume')}
 tape=Tape('B')
 out=[]
 for day,group in account[account.reason.notna()].groupby('date'):
    stamp=pd.Timestamp(day)
    bars=tape.day(stamp.date())
    idx=times[day]
    for rec in group.to_dict('records'):
        s=rec['symbol']
        g=bars.get(s)
        o={k:float(v.at[stamp,s]) for k,v in daily.items()}
        issue=[]
        if g is None or g.empty:
            issue=['absent']
            missing=idx
            count=0
        else:
            g=g.sort_values('timestamp')
            count=len(g)
            t=pd.DatetimeIndex(pd.to_datetime(g.timestamp,utc=True))
            missing=idx.difference(t)
            op,l,h,c,v=g[['open','low','high','close','volume']].to_numpy(dtype=float).T
            if t.has_duplicates:issue.append('duplicate')
            if len(t.difference(idx)):issue.append('off_grid')
            if len(missing):issue.append('partial')
            if not np.isfinite([op,l,h,c,v]).all() or np.min([op,l,h,c,v])<=0:issue.append('invalid')
            if (l>np.minimum(op,c)).any() or (h<np.maximum(op,c)).any():issue.append('ohlc')
            if idx[0]==t[0] and abs(o['open']/op[0]-1)>.01+1e-12:issue.append('open')
            rec.update(open5=op[0],low5=min(l),high5=max(h),close5=c[-1],vol5=sum(v),stop_low_match=abs(o['low']-min(l))<.005)
        assert issue,(day,s)
        out.append(dict(**rec,**o,issue='+'.join(issue),bars=count,expected=len(idx),missing=len(missing),first=idx[0] in missing,last=idx[-1] in missing,missing_utc=','.join(missing.strftime('%H:%M'))))
    if len(out)%100<3:print('Reviewed',len(out),flush=True)
 a=pd.DataFrame(out)
 a.to_csv(OUT/'audit.csv',index=False)
 print(a.groupby('issue').size(),a.missing.describe(),a.groupby('issue').exit.value_counts())

