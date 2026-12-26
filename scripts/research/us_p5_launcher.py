"""Scheduled and manual gate for the frozen P5 research engine."""
import argparse
from datetime import UTC, datetime
from pathlib import Path

from common.config_loader import load_batch_config

LOG = Path(__file__).resolve().parents[2] / 'artifacts/research/us_p5_forward/20261213-v1/launcher.log'


def enabled():
    section = load_batch_config().get('us_pipeline')
    value = section.get('p5_forward_enabled') if isinstance(section, dict) else None
    if type(value) is not bool:
        raise ValueError('batch.yaml — us_pipeline.p5_forward_enabled doit valoir true ou false')
    return value


def record(message):
    LOG.parent.mkdir(parents=True, exist_ok=True)
    with LOG.open('a', encoding='utf-8') as stream:
        stream.write(f'{datetime.now(UTC).isoformat()} {message}\n')
    print(message)


def run(check=False):
    try:
        active = enabled()
    except Exception as exc:
        record(f'P5 CONFIG_ERROR ({type(exc).__name__}) — vérifier batch.yaml et us_pipeline.p5_forward_enabled')
        raise
    if not active:
        record('P5 DISABLED — us_pipeline.p5_forward_enabled=false')
        return
    version = load_batch_config()['us_pipeline'].get('p5_forward_version', 1)
    if type(version) is not int or version not in (1, 2):
        raise ValueError('us_pipeline.p5_forward_version doit valoir 1 ou 2')
    if check or version == 1:
        from scripts.research import us_p5_forward
        record('P5 CONTROL' if check else 'P5 FORWARD v1')
        us_p5_forward.run(check=check)
    else:
        from scripts.research import us_p5_forward_v2
        record('P5 FORWARD v2')
        us_p5_forward_v2.run()


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--check', action='store_true', help='Contrôle historique séparé des 9 et 10 décembre')
    run(parser.parse_args().check)
