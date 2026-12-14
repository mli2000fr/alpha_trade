"""Parameterized replay of the sealed P5 book. No shared mutable state with forward validation."""
from dataclasses import dataclass
from math import floor, isfinite
import numpy as np
from risk_management.concentration import SymbolTradeTracker, ConsecutiveLossTracker
from backtesting.winner_mixed import MixedProtection

ARCHIVE = 'annual-b-2021-2026'
RESEARCH_BATCH = 'model-factory-20261118172104-2f6a31'
PROFILES = ('T3','P1-A','P1-B','P2','P4','P2-P4')


@dataclass(frozen=True)
class PilotSettings:
    expected_value: bool = True
    t3: bool = True
    pilot: bool = True
    capital: float = 100000.
    positions: int = 5
    weight: float = .20
    sizing: str = 'P1-A'
    mixed_protection: bool = False

    @property
    def uses_p2(self):
        return self.sizing in ('P2','P2-P4')

    @property
    def uses_p4(self):
        return self.sizing in ('P4','P2-P4')

    def __post_init__(self):
        if type(self.mixed_protection) is not bool or (self.mixed_protection and self.sizing != 'P2-P4'):
            raise ValueError('Protection mixte réservée au compte simulé P2 brut + P4')
        if any(type(x) is not bool for x in (self.expected_value, self.t3, self.pilot)):
            raise ValueError('Options de classement ou pilote non booléennes')
        if self.t3 and not self.expected_value:
            raise ValueError('Le classement T3 requiert le modèle d’espérance de gain')
        if self.uses_p4 and not (self.expected_value and self.t3 and self.pilot):
            raise ValueError('P4 requiert le reclassement par espérance, T3 et le portefeuille pilote P1-A')
        if self.uses_p2 and not (self.expected_value and self.t3 and self.pilot):
            raise ValueError('P2 brut requiert le reclassement par espérance, T3 et le portefeuille pilote')
        if self.sizing not in PROFILES or (not self.pilot and self.sizing != 'T3'):
            raise ValueError('Dimensionnement incompatible avec le portefeuille pilote')
        if type(self.positions) is not int or not 1 <= self.positions <= 50:
            raise ValueError('Limite de positions invalide')
        if (type(self.capital) not in (int,float) or not 1000 <= self.capital <= 1e9
                or type(self.weight) not in (int,float) or not .05 <= self.weight <= 1.):
            raise ValueError('Capital pilote ou poids invalide')


def priority(names, expected, returns, weights, weight=.2):
    """Same 60-close marginal downside ranking as T3. Input order resolves ties."""
    if not names:
        return []
    def downside(r):
        return np.sqrt(np.mean(np.minimum(r, 0.)**2, axis=0))
    port = sum((np.array(returns[s])*w for s,w in weights.items()), np.zeros(60))
    x = np.column_stack([returns[s] for s in names])
    risk = (downside(port[:,None]+weight*x)-downside(port))/weight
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
    def __init__(self, name, config, initial, fee, financing):
        self.config = config
        self.fee = fee
        self.financing = financing
        self.name = name
        self.pilot = name=='pilot'
        self.mixed = MixedProtection() if config.mixed_protection and not self.pilot else None
        self.initial = self.cash = self.nav = self.peak = config.capital if self.pilot else initial
        self.dd = self.fees = self.interest = self.exposure = 0.
        self.bars = self.wins = self.closed = self.stops = 0
        self.held = {}
        self.claims = []
        self.orders = []
        self.count = SymbolTradeTracker(10,90)
        self.loss = ConsecutiveLossTracker(3,90)

    def settle(self, day, i, prices, tape, n, dividends, targets, *, share_caps=None):
        """targets is an ordered map frozen before using any intraday high/low."""
        for s,amount,pay in dividends:
            if s in self.held:
                if amount is None:
                    raise ValueError(f'Opération sur titres non qualifiée pour {s} le {day}')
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
            fee = price*qty*self.fee
            proceeds = price*qty-fee
            self.cash += proceeds
            self.fees += fee
            gross = (price-lot['price'])*qty + lot.get('realised', 0.)
            initial_qty = qty + lot.get('trimmed', 0)
            net = gross-fee-lot['price']*initial_qty*self.fee+lot['div']-lot.get('adjustment_fees', 0.)
            if self.mixed:
                self.mixed.stops = (self.mixed.stops + [why != 'HORIZON_OPEN'])[-10:]
            self.loss.record(s,gross,day,'buy')
            self.closed += 1
            self.wins += int(net>0)
            self.stops += int(why!='HORIZON_OPEN')
            self.orders.append(dict(day=str(day),symbol=s,side='sell',qty=qty,price=float(price),
                                    minute=minute,reason=why,entry=lot['entry'],pnl=float(net),
                                    entry_price=lot['price'],holding_days=i-lot['index'],dividend=lot['div']))
            if 'trimmed' in lot:
                self.orders[-1].update(initial_qty=initial_qty, adjustment_fees=lot['adjustment_fees'])
            return proceeds

        for s,lot in list(held.items()):
            if i-lot['index']==10:
                exit_lot(s,marks[s],'HORIZON_OPEN',0)
            elif marks[s]<=lot['stop']:
                exit_lot(s,marks[s],'STOP_GAP',0)
        if self.mixed:
            self.mixed.execute(self, day, marks, unpaid)
        bought = {}
        for s,weight in targets.items():
            if len(held)>=self.config.positions:
                break
            if (s in prior or s not in prices or not self.count.allow_entry(s,day,'buy')
                    or self.loss.is_blacklisted(s,day,'buy')):
                continue
            p = prices[s]
            eq = self.cash+unpaid+sum(marks[k]*v['qty'] for k,v in held.items())
            power = self.cash+unpaid+(eq if eq>=2000 else 0.)
            limit = min(self.config.weight*eq,self.cash+unpaid,power/1.0025,weight*eq)
            minimum = max(50.,.05*eq) if self.pilot else 50.
            if limit<minimum or not isfinite(p) or p<=0:
                continue
            qty = limit/p if self.pilot else floor(limit/p)
            if share_caps is not None:
                # The virtual B account cannot exceed the whole shares approved on J.
                qty = min(qty, share_caps[s])
            value = qty*p
            if value+1e-9<minimum:
                continue
            stop = round((p if self.pilot else value/qty)*.95,2)
            marks[s] = float(tape[s][0,0])
            held[s] = dict(index=i,entry=str(day),qty=qty,price=p,stop=stop,div=0.)
            self.count.record(s,day,'buy')
            bought[s] = value/eq
            self.cash -= value*(1+self.fee)
            self.fees += value*self.fee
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
        interest = max(-self.cash,0)*self.financing/252
        self.cash -= interest
        self.interest += interest
        equity = gross+balance
        self.nav = float(self.cash+unpaid+gross[-1])
        if (len(held)>self.config.positions or not np.isfinite(equity).all() or min(equity)<=0
                or abs(equity[-1]-interest-self.nav)>1e-6):
            raise ValueError('Rapprochement du portefeuille impossible')
        self.dd = min(self.dd,float((equity/np.maximum.accumulate(np.maximum(self.peak,equity))-1).min()))
        self.peak = max(self.peak,float(equity.max()))
        self.exposure += float((gross/equity).sum())
        self.bars += n
        self.last_equity, self.last_gross, self.last_interest = equity, gross, interest
        return bought
