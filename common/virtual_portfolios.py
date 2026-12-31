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
FOLLOWUPS = {"E33": "E33 · Trajectoires ventes et marges", "E37": "E37 · Priorité par rareté",
             "E42": "E42 · Risque LONG à trois tailles", "E43": "E43 · Risque LONG à deux tailles"}
E74 = {"E74-C5": "E74 · C5 témoin", "E74-C5-D": "E74 · C5 + E71-D",
       "E74-B5": "E74 · B5 témoin", "E74-B5-C": "E74 · B5 + E68-C"}
E80 = {"E80-C": "E80 · C commun personnalisé", "E80-D": "E80 · D combinaison dynamique"}
E83 = {"E83-A": "E83-A · Cinq pilotes diversifiés", "E83-D": "E83-D · Consensus dynamique",
       "E87-B": "E87-B · Protection progressive", "E96-C": "E96-C · Écart croissant entre pilotes"}
E98 = {"E98-B": "E98-B · Consensus des cinq pilotes", "E105-B": "E105-B · Stop relevé après cinq séances"}
# E74 publishes all four books atomically. Its 100,000 USD replay is separate from the legacy comparison.
TRACKED = {**FOLLOWUPS, "E53": "E53 · Hybride à quatre pilotes",
           "E55": "E55 · Consensus E49 à deux tailles", "E56": "E56 · Accord en progression", **E74, **E80, **E83, **E98,
           "E113": "E113 · Corrélation des candidats LONG", "E114-A": "E114-A · E33 et corrélation LONG"}


@dataclass(frozen=True)
class VirtualPortfolios:
    capital: float
    enabled: tuple[str, ...]
    # E28 follows the same capital but publishes both accounts together, outside the single-book loop.
    e28_enabled: bool | None = None
    followups: tuple[str, ...] = ()


def validate_capital(capital):
    if (type(capital) not in (int, float) or not 1000 <= capital <= 1e9
            or Decimal(str(capital)) != Decimal(str(capital)).quantize(Decimal('0.01'))):
        raise ValueError('Capital virtuel invalide (1 000 à 1 milliard USD, au centime)')
    return float(capital)


def settings(config=None):
    pipeline = (load_config() if config is None else config).get('us_pipeline', {})
    cfg = pipeline.get('virtual_portfolios')
    if cfg is None:
        # Only the previous B flag is opt-in in older installations.
        cfg = {'b_enabled': pipeline.get('b_virtual_enabled', False)}
    if not isinstance(cfg, dict):
        raise ValueError('us_pipeline.virtual_portfolios doit être un bloc de configuration')
    capital = validate_capital(cfg.get('initial_capital', DEFAULT_CAPITAL))
    enabled = []
    for key, mode in MODES.items():
        flag = cfg.get(key + '_enabled', cfg.get('p2_p4_enabled', False) if mode == MIXED else False)
        if type(flag) is not bool:
            raise ValueError(f'virtual_portfolios.{key}_enabled doit être un booléen')
        if flag:
            enabled.append(mode)
    if 'e28_enabled' in cfg and type(cfg['e28_enabled']) is not bool:
        raise ValueError('virtual_portfolios.e28_enabled doit être un booléen')
    followups = []
    for mode in TRACKED:
        key = 'e74_enabled' if mode in E74 else 'e80_enabled' if mode in E80 else 'e83_enabled' if mode in E83 else 'e98_enabled' if mode in E98 else mode.lower() + '_enabled'
        key = key.replace("-", "_")
        if type(cfg.get(key, False)) is not bool:
            raise ValueError(f'virtual_portfolios.{key} doit être un booléen')
        if cfg.get(key):
            followups.append(mode)
    if set(E98).intersection(followups) and (not set(E83).issubset(followups) or "P2-P4" not in enabled):
        raise ValueError("Le suivi E98-B et E105-B exige e83_enabled et p2_p4_enabled")
    if "E113" in followups and "P2-P4" not in enabled:
        raise ValueError("Le suivi E113 exige p2_p4_enabled")
    if "E114-A" in followups and (not {"E33", "E113"} <= set(followups) or not cfg.get("e28_enabled")):
        raise ValueError("Le suivi E114-A exige e28_enabled, e33_enabled et e113_enabled")
    return VirtualPortfolios(float(capital), tuple(enabled), cfg.get('e28_enabled'), tuple(followups))


def pair_directory(capital):
    # The first publication at $4,000 predated capital-specific E28 directories.
    return 'e28-pair-v1' if capital == 4000 else f'e28-pair-v1-{round(capital * 100)}c'


def journal(base: Path, mode: str, capital: float) -> Path:
    if mode not in MODES.values() and mode not in TRACKED:
        raise ValueError('Portefeuille virtuel inconnu')
    name = 'b-witness-v1' if mode == 'B' else f'{mode.lower()}-virtual-v1'
    if mode in E74:
        name = "e74-virtual-v1"
    if mode in E80:
        name = "e80-virtual-v1"
    if mode in E83:
        name = "e83-virtual-v1"
    if mode in E98:
        name = "e98-virtual-v1"
    if capital != DEFAULT_CAPITAL:
        name += f'-{round(capital * 100)}c'
    return base / name
