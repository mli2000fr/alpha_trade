"""Reorder B2's existing candidates by the frozen annual expected returns."""
from scripts.research import us_gap_size_20261212 as gap
from scripts.research.us_b_ev_20261212 import ROOT as EV
from scripts.research.us_gap_size_report_20261212 import verify_sizing
from scripts.research.us_concentrated_historical_tapes import atomic_json, digest
from pathlib import Path
from unittest.mock import patch
import pandas as pd

OUT = gap.OUT.parents[1] / 'us_b2_ev/20261212-v1'
CASES = {'B': gap.BASE['B'], 'B2': gap.OUT/'B2',
         'EV': EV/'RERANK', 'B2_EV': OUT/'B2_EV'}


def inputs():
    f = EV/'RERANK.parquet'
    assert digest(f) == gap.read(CASES['EV']/'protocol.json')['signal_hash']
    assert gap.read(CASES['EV']/'validated.json')['status'] == 'PASS'
    assert gap.read(CASES['B2']/'verified.json')['status'] == 'PASS'
    table = gap.prepare('B')
    pd.testing.assert_frame_equal(table,pd.read_parquet(CASES['B2']/'ex_ante.parquet'))
    keys = ['trade_date','symbol']
    data = pd.read_parquet(f)
    assert data.selected.all() and data.side.eq('long').all()
    assert not data.duplicated(['trade_date','rank']).any()
    cmp = table.merge(data[keys+['rank']],on=keys,validate='one_to_one',suffixes=('_b','_ev'))
    assert len(cmp)==len(data)==len(table)==10492
    assert cmp.groupby('trade_date').uniform.nunique().max()==1
    return f,table,cmp


def run():
    import backtesting.winner_portfolio_budget as wp
    f,table,cmp = inputs()
    path = CASES['B2_EV']
    path.mkdir(exist_ok=False,parents=True)
    changed = cmp.rank_b.ne(cmp.rank_ev)
    atomic_json(OUT/'protocol.json',dict(signals=digest(f),caps=digest(CASES['B2']/'ex_ante.parquet'),
        script=digest(Path(__file__)),rows=len(cmp),changes=int(changed.sum()),
        changed_dates=cmp.trade_date[changed].nunique(),controls={k:str(v) for k,v in CASES.items()}))
    print(gap.read(OUT/'protocol.json'),flush=True)
    rule=gap.Size(table,'uniform',None)
    def policy(close,*,target,regime,daily_entry):
        assert target is None and not regime and daily_entry
        return rule,None
    with patch.object(wp,'replay_protections',policy):
        gap.driver.run('B',signal_file=f,output_folder=path)
    pd.DataFrame(rule.log).to_csv(path/'sizing.csv',index=False)
    assert gap.read(path/'progress.json')['done']==1443
    assert all(gap.read(p/'protocol.json')['config']==gap.read(path/'protocol.json')['config']
               for p in CASES.values())
    stats=verify_sizing(path,'B','uniform',table,pd.read_csv(path/'events.csv'))
    stats['first_cut']=str(stats['first_cut'])
    atomic_json(path/'verified.json',dict(status='PASS',balance=gap.check(path),
        sizing=stats,signals=digest(f)))


if __name__=='__main__':
    run()
