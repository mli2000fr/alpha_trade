"""Forward B benchmark. Only local market data and the pre-pilot ranking are inputs."""
import logging
import math

from common.config_loader import load_config
from common.q051_paper import profile_scope, reference
from common.virtual_portfolios import P2_MODES, settings
from .risk import quantity

LOG = logging.getLogger(__name__)


def proposals(book, prices, candidates, eligible, day):
    """Apply the B risk budget to this book only. Freeze maximum shares before J+1."""
    positions = []
    for symbol, lot in book.held.items():
        mark = float(prices.close[-1, prices.cols[symbol]])
        if not math.isfinite(mark) or mark <= 0:
            raise ValueError(f'Clôture indisponible pour la position virtuelle {symbol}')
        positions.append(dict(symbol=symbol, quantity=lot['qty'], mark=mark, side='long'))
    ctx = dict(equity=book.nav, available_buying_power=book.cash + (book.nav if book.nav >= 2000 else 0.),
               positions=positions, pending_entries=[], sector_map={}, signal_day=day)
    policy = reference()
    ranking = candidates.sort_values('rank').symbol.tolist()
    targets, excluded = [], {}
    for symbol in ranking:
        price = float(prices.close[-1, prices.cols[symbol]])
        if symbol not in eligible:
            excluded[symbol] = 'NOT_TRADABLE'
            continue
        if not math.isfinite(price) or price <= 0:
            excluded[symbol] = 'MISSING_CLOSE'
            continue
        ctx['concentration_allowed'] = (book.count.allow_entry(symbol, day, 'buy')
                                        and not book.loss.is_blacklisted(symbol, day, 'buy'))
        result = quantity(symbol=symbol, price=price, proposed=math.floor(book.nav / price), context=ctx)
        shares = int(result['quantity'])
        if not shares:
            excluded[symbol] = result['reason']
            continue
        notional = shares * price
        targets.append(dict(symbol=symbol, shares=shares, close=price,
                            weight=policy['risk']['max_position_weight']))
        ctx['pending_entries'].append(dict(symbol=symbol, side='buy', notional=notional))
        ctx['available_buying_power'] -= notional * (1 + policy['winner']['cost_reserve_bps_per_leg']/10000)
    return dict(ranking=ranking, targets=targets, excluded=excluded)


def observe(engine, folder, ranked, root, batch, day, eligible, *, signals=None, rerank=None):
    """Observe local portfolios without changing the PAPER selection or validation."""
    try:
        cfg = settings(load_config())
        if not cfg.enabled:
            return
        from .pilot import prepare
        with profile_scope('q051_b_witness_v1'):
            slate = rerank() if rerank is not None else ranked.copy()
            if 'B' in cfg.enabled:
                _record(prepare, engine, folder, slate, root, batch, day, 'B',
                        capital=cfg.capital, witness_eligible=eligible)
            # Only the signal book is shared within a family. Each follower has its own ledger.
            for family, options in [(P2_MODES, dict(p2_source=True)), (('P1-A-P3B',), dict(p3b_source=True))]:
                active = [mode for mode in family if mode in cfg.enabled]
                if not active:
                    continue
                try:
                    source = prepare(engine, folder, slate.copy(), root, batch, day, shadow_source=True, **options)
                except Exception:
                    label = 'P2 brut' if family == P2_MODES else 'P1-A + P3-B'
                    LOG.warning('%s virtuel indisponible le %s. Les autres portefeuilles continuent.',
                                label, day, exc_info=True)
                    continue
                for mode in active:
                    _record(prepare, engine, folder, slate, root, batch, day, mode,
                            capital=cfg.capital, simulation=mode, signals=source)
            modes = [mode for mode in cfg.enabled if mode not in ('B', *P2_MODES, 'P1-A-P3B')]
            # The combined PAPER pilot has a different ranking. T3/P1/P4 keep their own T3 source.
            if modes and (signals is None or 'p2_sha256' in signals['data']['inputs']):
                signals = prepare(engine, folder, slate.copy(), root, batch, day, shadow_source=True)
            for mode in modes:
                _record(prepare, engine, folder, slate, root, batch, day, mode,
                        capital=cfg.capital, simulation=mode, signals=signals)
    except Exception:
        LOG.warning('Suivi virtuel incomplet le %s. Le parcours PAPER continue indépendamment.', day,
                    exc_info=True)


def _record(prepare, engine, folder, slate, root, batch, day, mode, **kwargs):
    try:
        data = prepare(engine, folder, slate.copy(), root, batch, day, **kwargs)['data']
        LOG.info('%s virtuel sans GPT le %s · %.2f $ · %d positions · %d propositions',
                 mode, day, data['state']['nav'], len(data['state']['held']), len(data['targets']))
    except Exception:
        LOG.warning('%s virtuel indisponible le %s. Les autres portefeuilles continuent.', mode, day,
                    exc_info=True)
