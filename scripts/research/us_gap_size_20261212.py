"""P2. Research-only overnight downside sizing, using the frozen P1 controls."""
from scripts.research.us_oracle_exit_h5_20261212 import (
    driver, INPUTS, STATE, OUT as PRIOR, read, pd, np, atomic_json, digest,
    patch, ModulatedBudget, check)
from pathlib import Path
import sys
import math

OUT = PRIOR.parents[1] / 'us_gap_size/20261212-v1'
BASE = {'B': PRIOR/'T0', 'C': PRIOR/'T3'}
MODES = ('baseline', 'individual', 'uniform')


def signals(profile):
    return INPUTS / ('signals-B.parquet' if profile == 'B' else 'signals-Q051_TOP10.parquet')


def prepare(profile):
    """Only use each close and earlier data. No forward fill across missing sessions."""
    f = pd.read_parquet(signals(profile), columns=['trade_date','symbol','rank'])
    o, c = [pd.read_parquet(INPUTS / (field+'.parquet')) for field in ('open','close')]
    assert o.index.equals(c.index) and o.columns.equals(c.columns) and o.index.is_monotonic_increasing
    overnight = 1 - o / c.shift(1)
    i, j = o.index.get_indexer(f.trade_date), o.columns.get_indexer(f.symbol)
    assert min(i)>=60 and max(i)<len(o)-1 and min(j)>=0
    history = overnight.to_numpy()[i[:,None]-np.arange(60), j[:,None]]
    f['observations'] = np.isfinite(history).sum(axis=1)
    f['tail'] = np.where(f.observations.eq(60),np.sort(history,axis=1)[:,-3:].mean(axis=1),np.nan)
    f['individual'] = (.05/f['tail'].clip(lower=.05)).clip(lower=.50).fillna(1.)
    f['uniform'] = f.groupby('trade_date').individual.transform('mean')
    f['entry'] = o.index[i+1]
    assert (f.entry>f.trade_date).all() and not f.duplicated(['entry','symbol']).any()
    np.testing.assert_allclose(f.groupby('trade_date').individual.sum(),f.groupby('trade_date').uniform.sum())
    return f


class Size:
    def __init__(self,table,mode,parent):
        self.scale = table.set_index(['entry','symbol'])[mode].to_dict()
        self.parent = parent
        self.log = []

    def wrap(self,native):
        original = self.parent.wrap(native) if self.parent else native
        def approve(state,version,proposed,snapshot,now,*,context):
            decision = original(state,version,proposed,snapshot,now,context=context)
            q = int(decision['max_quantity'])
            if q <= 0:
                return decision
            day = pd.Timestamp(now.date())
            s = state['symbol']
            m = self.scale[day,s]
            weight = context['risk_config'].max_position_weight
            assert weight == .20 and .5<=m<=1.
            cap = math.floor(context['equity'] * weight * m / snapshot['daily_open'])
            if cap < q:
                decision = native(state,version,cap,snapshot,now,context=context)
            final = int(decision['max_quantity'])
            assert 0<=final<=min(q,cap)
            self.log.append(dict(entry=day,symbol=s,before=q,cap=cap,final=final,scale=m,
                                 equity=context['equity'],price=snapshot['daily_open']))
            return decision
        return approve


def run(case):
    import backtesting.winner_portfolio_budget as wp
    profile, mode = case[0], MODES[int(case[1])]
    assert mode != 'baseline' and profile in BASE
    folder = OUT/case
    folder.mkdir(exist_ok=False,parents=True)
    table = prepare(profile)
    table.to_parquet(folder/'ex_ante.parquet',index=False)
    source = 'B' if profile=='B' else 'Q051_TOP10'
    ref = BASE[profile]
    assert read(ref/'verified.json')['status']=='PASS'
    assert read(ref/'protocol.json')['signal_hash']==digest(signals(profile))
    rules=[]
    def policy(close,*,target,regime,daily_entry):
        assert target is None and not regime and daily_entry
        parent = ModulatedBudget(close,pd.read_parquet(STATE)) if profile=='C' else None
        rules.append(Size(table,mode,parent))
        return rules[-1],None
    print(case,mode,len(table),table['tail'].isna().sum(),table[mode].mean(),flush=True)
    with patch.dict(driver.CASES,{'B':(source,4000,20)}), patch.object(wp,'replay_protections',policy):
        driver.run('B',signal_file=signals(profile),output_folder=folder)
    assert len(rules)==1
    rule=rules[0]
    if rule.parent:
        pd.DataFrame(rule.parent.receipts).to_csv(folder/'budget.csv',index=False)
    log=pd.DataFrame(rule.log)
    log.to_csv(folder/'sizing.csv',index=False)
    assert read(folder/'protocol.json')['config']==read(ref/'protocol.json')['config']
    assert read(folder/'progress.json')['done']==1443
    balance=check(folder)
    atomic_json(folder/'verified.json',dict(status='PASS',case=case,mode=mode,balance=balance,
        controls=str(ref),signals=digest(signals(profile)),states=digest(STATE),script=digest(Path(__file__))))


if __name__=='__main__':
    run(sys.argv[1])
