"""Configuration of the independent, non-tradable step 10 portfolios."""
from dataclasses import dataclass
from decimal import Decimal
from pathlib import Path

from common.config_loader import load_config

MIXED = 'P2-P4-MIXED'
MODES = {'b': 'B', 't3': 'T3', 'p1_a': 'P1-A', 'p1_b': 'P1-B', 'p2': 'P2', 'p4': 'P4',
         'p1_a_p3_b': 'P1-A-P3B', 'p2_p4': 'P2-P4', 'p2_p4_mixed': MIXED}
P2_MODES = ('P2', 'P2-P4', MIXED)
P4_MODES = ('P4', 'P2-P4', MIXED)
DEFAULT_CAPITAL = 100000.


@dataclass(frozen=True)
class VirtualPortfolios:
    capital: float
    enabled: tuple[str, ...]


def settings(config=None):
    pipeline = (load_config() if config is None else config).get('us_pipeline', {})
    cfg = pipeline.get('virtual_portfolios')
    if cfg is None:
        # Only the previous B flag is opt-in in older installations.
        cfg = {'b_enabled': pipeline.get('b_virtual_enabled', False)}
    if not isinstance(cfg, dict):
        raise ValueError('us_pipeline.virtual_portfolios doit être un bloc de configuration')
    capital = cfg.get('initial_capital', DEFAULT_CAPITAL)
    if (type(capital) not in (int, float) or not 1000 <= capital <= 1e9
            or Decimal(str(capital)) != Decimal(str(capital)).quantize(Decimal('0.01'))):
        raise ValueError('Capital virtuel invalide (1 000 à 1 milliard USD, au centime)')
    enabled = []
    for key, mode in MODES.items():
        flag = cfg.get(key + '_enabled', cfg.get('p2_p4_enabled', False) if mode == MIXED else False)
        if type(flag) is not bool:
            raise ValueError(f'virtual_portfolios.{key}_enabled doit être un booléen')
        if flag:
            enabled.append(mode)
    return VirtualPortfolios(float(capital), tuple(enabled))


def journal(base: Path, mode: str, capital: float) -> Path:
    if mode not in MODES.values():
        raise ValueError('Portefeuille virtuel inconnu')
    name = 'b-witness-v1' if mode == 'B' else f'{mode.lower()}-virtual-v1'
    if capital != DEFAULT_CAPITAL:
        name += f'-{round(capital * 100)}c'
    return base / name
