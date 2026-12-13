"""Replay-only volatility corridor. No shared configuration or broker orders."""
import math
import pandas as pd
from backtesting.winner_global_liquidation import GlobalLiquidation, close_campaign
from scripts.research.us_b_protection_partial_policy_20261118 import reduce_campaign
from risk_management.portfolio_volatility import portfolio_limit


def plan(returns, day, positions, nav):
    if not positions:
        return 0., {}
    obs = portfolio_limit(returns, prior_day=day, positions=positions, pending=[],
        symbol=positions[0]['symbol'], price=positions[0]['mark'], equity=nav,
        proposed=0, target=.25, lookback=60)
    vol = obs['current_vol']
    if vol <= .30:
        return vol, {}
    return vol, {p['symbol']: int(p['qty'])-math.floor(p['qty']*.25/vol) for p in positions}


def controller(returns, apply_corridor, journal):
    class Corridor(GlobalLiquidation):
        order = None

        def resume(self, stamp, book):
            # Only settled previous-close holdings and marks are available here.
            if self.enabled or self.order is not None or book.pending_entries():
                raise ValueError('Competing liquidation or unresolved order')
            today = pd.Timestamp(stamp).tz_convert('America/New_York').tz_localize(None).normalize()
            prior = returns.index[returns.index < today][-1]
            positions = book.positions()
            try:
                vol, sales = plan(returns, prior, positions, book.equity())
            except ValueError as exc:
                raise ValueError(f'Cannot qualify held positions on {prior}: {positions}') from exc
            row = dict(day=str(prior.date()), next_open=stamp.isoformat(), nav=book.equity(),
                       vol=vol, positions=positions, proposed=sales, executed={})
            journal.append(row)
            if apply_corridor and sales:
                self.order = row
            return False

        def execute(self, stamp, store, repo, book, exec_cfg):
            if self.order is None:
                return
            row = self.order
            if stamp.isoformat()!=row['next_open']:
                raise ValueError('Not next opening')
            remaining = {p['symbol']:p['qty'] for p in book.positions()}
            records = {r['state']['symbol']:r for r in store.rows()
                       if any(l['remaining'] for l in r['state']['lots'])}
            for symbol, qty in sorted(row['proposed'].items()):
                held = remaining.get(symbol,0)
                if not held:  # Existing SL/open11 resolved first.
                    continue
                args = (records[symbol], store, repo, book, exec_cfg, stamp, len(journal))
                sold = close_campaign(*args) if qty==held else reduce_campaign(*args,qty)
                current = next((p['qty'] for p in book.positions() if p['symbol']==symbol),0)
                if sold!=qty or current!=held-qty:
                    raise ValueError('Failed opening reconciliation')
                row['executed'][symbol] = qty
            self.order = None
    return Corridor
