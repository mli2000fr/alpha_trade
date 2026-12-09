"""Publish the qualified C archive to the interactive comparison, no replay."""
from pathlib import Path
import json

from scripts.research.us_concentrated_historical_tapes import atomic_json, digest


ROOT=Path('artifacts/research/us_q051_modulated_budget/20261130-v1')


def main():
    folder=ROOT/'variants/C_VOL25_20_RECOVERY/cases/Q051_TOP10'
    out=folder/'result'
    read=lambda p:json.loads(p.read_text(encoding='utf-8'))
    proof=read(folder/'validation.json')
    report=read(out/'report.json')
    modulation=read(folder/'modulation-validation.json')
    if (read(ROOT/'validation.json').get('status')!='PASS'
            or proof.get('status')!='PASS' or proof.get('pilot') is not False
            or proof.get('realized_price_scales') is not True
            or proof.get('source_report_sha256')!=digest(out/'report.json')
            or modulation.get('status')!='PASS' or modulation.get('every_applied_target_checked') is not True
            or modulation.get('case')!='C_VOL25_20_RECOVERY'
            or report.get('research_case')!='C_VOL25_20_RECOVERY'
            or report.get('permanent_budget') is not True
            or report.get('normal_target')!=.25 or report.get('protected_target')!=.20):
        raise ValueError('C archive price/target/metadata proofs invalid')
    spec=dict(status='PASS',case='C_VOL25_20_RECOVERY',
        label='C — Vol25/20, bascule corrigée — TOP10',folder=str(out),
        normal_target=.25,protected_target=.20,
        report_sha256=digest(out/'report.json'),equity_sha256=digest(out/'equity-daily.csv'),
        reserve='Règle issue des audits ; période déjà explorée ; prix ajustés, exécution simplifiée et intraday partiel')
    for key,path in [('validation',folder/'validation.json'),('root_validation',ROOT/'validation.json'),
                     ('modulation_validation',folder/'modulation-validation.json')]:
        spec[key]=str(path)
        spec[key+'_sha256']=digest(path)
    atomic_json(ROOT/'comparison-publication.json',spec)
    print('C comparison publication PASS')


if __name__=='__main__':main()
