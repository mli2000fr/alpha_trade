"""One-day accounting for the five-name pilot and its passive research followers."""
from math import floor, isfinite
import numpy as np
from risk_management.concentration import SymbolTradeTracker, ConsecutiveLossTracker

FEE = .0008
PROFILES = ('T3','P1-A','P1-B')


def priority(names, expected, returns, weights):
    """Same 60-close marginal downside ranking as T3. Input order resolves ties."""
    if not names:
        return []
    def downside(r):
        return np.sqrt(np.mean(np.minimum(r, 0.)**2, axis=0))
    port = sum((np.array(returns[s])*w for s,w in weights.items()), np.zeros(60))
    x = np.column_stack([returns[s] for s in names])
    risk = (downside(port[:,None]+.2*x)-downside(port))/.2
    ev = np.array([expected[s] for s in names])
    if not np.isfinite(risk).all() or not np.isfinite(ev).all():
        raise ValueError('Entrées du classement T3 incomplètes')
    score = np.where(ev>0, ev/np.where(risk>1e-12,risk,1.), ev)
    score[(ev>0)&(risk<=1e-12)] = np.inf
    return [names[k] for k in np.argsort(-score,kind='stable')]


def sizes(raw, history):
    if len(history)<60:
        return {'T3':1.,'P1-A':.75,'P1-B':.75}
    h = np.asarray(history)
    pct = ((h<raw).sum(axis=0)+.5*(h==raw).sum(axis=0))/len(h)
    return {'T3':1.,'P1-A':float(1-.3*pct[0]),'P1-B':float(1-.5*pct[1])}


class Book:
    def __init__(self, name):
        self.name = name
        self.pilot = name=='pilot'
        self.initial = self.cash = self.nav = self.peak = 100000. if self.pilot else 4000.
        self.dd = self.fees = self.interest = self.exposure = 0.
        self.bars = self.wins = self.closed = self.stops = 0
        self.held = {}
        self.claims = []
        self.orders = []
        self.count = SymbolTradeTracker(10,90)
        self.loss = ConsecutiveLossTracker(3,90)

    def settle(self, day, i, prices, tape, n, dividends, targets):
        """targets is an ordered map frozen before using any intraday high/low."""
        for s,amount,pay in dividends:
            if s in self.held:
                value = self.held[s]['qty']*amount
                self.held[s]['div'] += value
                self.claims.append((pay,value))
        self.cash += sum(v for t,v in self.claims if t<=day)
        self.claims = [(t,v) for t,v in self.claims if t>day]
        unpaid = sum(v for t,v in self.claims)
        held = self.held
        prior = set(held)
        marks = {s:float(tape[s][0,0]) for s in prior}

        def exit_lot(s, price, why, minute):
            lot = held.pop(s)
            qty = lot['qty']
            fee = price*qty*FEE
            proceeds = price*qty-fee
            self.cash += proceeds
            self.fees += fee
            gross = (price-lot['price'])*qty
            net = gross-fee-lot['price']*qty*FEE+lot['div']
            self.loss.record(s,gross,day,'buy')
            self.closed += 1
            self.wins += int(net>0)
            self.stops += int(why!='HORIZON_OPEN')
            self.orders.append(dict(day=str(day),symbol=s,side='sell',qty=qty,price=float(price),
                                    minute=minute,reason=why,entry=lot['entry'],pnl=float(net)))
            return proceeds

        for s,lot in list(held.items()):
            if i-lot['index']==10:
                exit_lot(s,marks[s],'HORIZON_OPEN',0)
            elif marks[s]<=lot['stop']:
                exit_lot(s,marks[s],'STOP_GAP',0)
        bought = {}
        for s,weight in targets.items():
            if len(held)>=5:
                break
            if (s in prior or s not in prices or not self.count.allow_entry(s,day,'buy')
                    or self.loss.is_blacklisted(s,day,'buy')):
                continue
            p = prices[s]
            eq = self.cash+unpaid+sum(marks[k]*v['qty'] for k,v in held.items())
            power = self.cash+unpaid+(eq if eq>=2000 else 0.)
            limit = min(.20*eq,self.cash+unpaid,power/1.0025,weight*eq)
            minimum = max(50.,.05*eq) if self.pilot else 50.
            if limit<minimum or not isfinite(p) or p<=0:
                continue
            qty = limit/p if self.pilot else floor(limit/p)
            value = qty*p
            if value+1e-9<minimum:
                continue
            stop = round((p if self.pilot else value/qty)*.95,2)
            marks[s] = float(tape[s][0,0])
            held[s] = dict(index=i,entry=str(day),qty=qty,price=p,stop=stop,div=0.)
            self.count.record(s,day,'buy')
            bought[s] = value/eq
            self.cash -= value*(1+FEE)
            self.fees += value*FEE
            self.orders.append(dict(day=str(day),symbol=s,side='buy',qty=qty,price=float(p),
                                    minute=0,reason='OPEN',stop=stop,weight=float(value/eq)))
        balance = np.full(n,self.cash+unpaid,dtype=float)
        gross = np.zeros(n)
        stops = []
        for s,lot in held.items():
            x = tape[s]
            stop = lot['stop']
            hits = np.flatnonzero(x[:,1]<=stop)
            end = n
            if len(hits):
                end = int(hits[0])
                gap = x[end,0]<=stop
                stops.append((5*(end+int(not gap)),s,float(x[end,0]) if gap else stop,
                              'STOP_GAP' if gap else 'STOP',end))
            gross[:end] += x[:end,2]*lot['qty']
        for minute,s,price,why,end in sorted(stops,key=lambda v:v[0]):
            balance[end:] += exit_lot(s,price,why,minute)
        interest = max(-self.cash,0)*.065/252
        self.cash -= interest
        self.interest += interest
        equity = gross+balance
        self.nav = float(self.cash+unpaid+gross[-1])
        if (len(held)>5 or not np.isfinite(equity).all() or min(equity)<=0
                or abs(equity[-1]-interest-self.nav)>1e-6):
            raise ValueError('Rapprochement du portefeuille impossible')
        self.dd = min(self.dd,float((equity/np.maximum.accumulate(np.maximum(self.peak,equity))-1).min()))
        self.peak = max(self.peak,float(equity.max()))
        self.exposure += float((gross/equity).sum())
        self.bars += n
        return bought

    def summary(self):
        return dict(profile=self.name,capital=self.nav,return_pct=100*(self.nav/self.initial-1),
                    max_dd_pct=self.dd*100,closed=self.closed,stops=self.stops,
                    win_pct=100*self.wins/self.closed if self.closed else None,
                    open_count=len(self.held),exposure_pct=100*self.exposure/self.bars,
                    fees=float(self.fees),interest=float(self.interest))

