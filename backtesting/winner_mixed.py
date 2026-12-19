"""Close-to-next-open protection for simulated P2-P4 followers only."""
from dataclasses import dataclass, field
from math import floor, isfinite

from common.mixed_protection import mixed_active


@dataclass
class MixedProtection:
    closes: list[list[float]] = field(default_factory=list)
    stops: list[bool] = field(default_factory=list)
    active: bool = False
    pending: dict[str, int] = field(default_factory=dict)

    @property
    def factor(self):
        return .75 if self.active else 1.

    def observe(self, book, spy, marks, *, decide=True):
        if not isfinite(spy) or spy <= 0:
            raise ValueError('Protection mixte : cours SPY indisponible')
        self.closes.append([float(book.nav), float(spy)])
        self.closes = self.closes[-11:]
        if not decide or len(self.closes) < 11 or len(self.stops) < 10:
            return
        nav0, spy0 = self.closes[0]
        active = mixed_active(nav0, book.nav, spy0, float(spy), self.stops)
        if active != self.active:
            self.active = active
            for symbol, lot in book.held.items():
                if active:
                    qty = -(lot['qty'] // 2) if marks[symbol] < lot['price'] else 0
                else:
                    qty = lot.get('trimmed', 0)
                if qty:
                    self.pending[symbol] = qty

    def execute(self, book, day, marks, unpaid):
        """H11 and gap stops have priority. Adjustments never restart a lot."""
        for symbol, change in self.pending.items():
            if symbol not in book.held:
                continue
            lot = book.held[symbol]
            price = marks[symbol]
            if change > 0:
                equity = book.cash + unpaid + sum(marks[s] * v['qty'] for s, v in book.held.items())
                change = min(change, floor(book.cash / (price * (1 + book.fee))),
                             floor(book.config.weight * equity / price) - lot['qty'])
                if change <= 0:
                    continue
            value = price * change
            if abs(value) < 50:
                continue
            fee = abs(value) * book.fee
            book.cash -= value + fee
            book.fees += fee
            lot['qty'] += change
            lot['trimmed'] = lot.get('trimmed', 0) - change
            lot['realised'] = lot.get('realised', 0.) - change * (price - lot['price'])
            lot['adjustment_fees'] = lot.get('adjustment_fees', 0.) + fee
            book.orders.append(dict(day=str(day), symbol=symbol, side='sell' if change < 0 else 'buy',
                                    qty=abs(change), price=price, minute=0,
                                    reason='MIXED_TRIM' if change < 0 else 'MIXED_RESTORE'))
        self.pending.clear()
