"""Research-only entry protections. Native approval and cash remain authoritative."""
from contextlib import contextmanager
from datetime import timedelta
from unittest.mock import patch

import pandas as pd


def fast_deadline_runtime(native):
    class FastDeadline(native):
        def deadline(self):
            from common.winner_pyramiding import aware
            due=self.state.get('due_open')
            # Native MOO window starts ten minutes before the frozen due open.
            # Before it, the native method necessarily returns False; skip only
            # the repeated official-calendar lookup, not any portfolio check.
            if due and self.now < aware(due)-timedelta(minutes=10):
                return False
            return super().deadline()
    return FastDeadline


def net_fills(fills,fee):
    """Fee-adjusted cash prices; request IDs/quantities/chronology unchanged."""
    rows=[]
    for row in fills:
        item=dict(row)
        item['avg_fill_price']=float(row['avg_fill_price'])*(1+fee if row['side']=='buy' else 1-fee)
        rows.append(item)
    return rows


class TwoStopPenalty:
    def __init__(self,sessions,window=30,duration=10):
        self.sessions=list(sessions);self.index={d:i for i,d in enumerate(self.sessions)}
        self.window=window;self.duration=duration;self.history={};self.until={};self.seen=set()
        self.triggers=[];self.receipts=[]

    def observe(self,symbol,reason,known_at,campaign_id):
        if campaign_id in self.seen:raise ValueError('Duplicate completed campaign')
        self.seen.add(campaign_id)
        if reason not in ('STOP','STOP_GAP'):return
        stamp=pd.Timestamp(known_at)
        if stamp.tzinfo is None:raise ValueError('Naive stop availability')
        i=self.index[stamp.tz_convert('America/New_York').date()]
        history=[s for s in self.history.get(symbol,[]) if s>=i-self.window+1]+[i]
        self.history[symbol]=history
        if len(history)>=2:
            resume=i+self.duration+1
            if resume>=len(self.sessions):raise ValueError('Incomplete penalty calendar')
            self.until[symbol]=max(self.until.get(symbol,0),resume)
            self.triggers.append(dict(symbol=symbol,campaign_id=campaign_id,known_at=stamp.isoformat(),
                trigger_session=str(self.sessions[i]),resume_session=str(self.sessions[self.until[symbol]])))

    def active(self,symbol,now):
        day=pd.Timestamp(now).tz_convert('America/New_York').date()
        return self.index[day]<self.until.get(symbol,-1)

    def wrap(self,native):
        def approve(state,version,proposed,snapshot,now,*,context):
            original=native(state,version,proposed,snapshot,now,context=context)
            quantity=int(original['max_quantity']);active=self.active(state['symbol'],now)
            result=(native(state,version,min(proposed,quantity//2),snapshot,now,context=context)
                if active and quantity>0 else original)
            self.receipts.append(dict(time=str(now),symbol=state['symbol'],penalty_active=active,
                native_quantity=quantity,final_quantity=int(result['max_quantity'])))
            return result
        return approve


@contextmanager
def installed(ledger=None,net_losses=False,fee=.0008):
    from backtesting.winner_intraday import ReplayBroker
    import backtesting.winner_intraday as replay
    from execution_engine import winner_live_risk
    native_close=ReplayBroker.close;native_concentration=winner_live_risk.concentration_allowed
    native_init=ReplayBroker.__init__
    receipts=[]
    def init(book,*args,**kwargs):
        native_init(book,*args,**kwargs)
        if net_losses and abs(book.fee-fee)>1e-12:
            raise ValueError('Net-loss fee differs from actual replay fee')
    def close(book,*args,**kwargs):
        before=len(book.trades);result=native_close(book,*args,**kwargs)
        if ledger:
            for t in book.trades[before:]:
                if any(l['remaining'] for l in book.lots.values() if l['campaign_id']==t['campaign_id']):
                    raise ValueError('This penalty protocol requires whole-position exits')
                # Current replay stamps STOP at bar CLOSE already. STOP_GAP at
                # observed opening; daily fallback at official session close.
                ledger.observe(t['symbol'],t['exit_reason'],book.now,t['campaign_id'])
        return result
    def concentration(fills,cfg,symbol,today,kind):
        original=native_concentration(fills,cfg,symbol,today,kind)
        result=native_concentration(net_fills(fills,fee),cfg,symbol,today,kind)
        if result!=original:
            receipts.append(dict(date=str(today),symbol=symbol,original_allowed=original,net_allowed=result))
        return result
    with patch.object(replay,'WinnerCampaignRuntime',fast_deadline_runtime(replay.WinnerCampaignRuntime)):
        with patch.object(ReplayBroker,'close',close),patch.object(ReplayBroker,'__init__',init):
            if net_losses:
                with patch.object(winner_live_risk,'concentration_allowed',concentration):yield receipts
            else:yield receipts
