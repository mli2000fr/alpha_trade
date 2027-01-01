"""Scheduled Q051 10/11/12 with immutable selection and per-account admissions.

No training/options filter/global profile mutation. Optional batch/manual cloud LLM
estimates LONG probabilities before explicit human selection. Winner owns fills,
SL5 and the open11 deadline. Historical trend vetoes remain revalidable.
"""
import argparse
from dataclasses import asdict
from datetime import UTC, date, datetime
import hashlib
import json
import logging
import math
from pathlib import Path
import re
import uuid

import pandas as pd
from sqlalchemy import MetaData, Table

from common.q051_paper import (ROOT, reference, settings, require_paper,
                               execution_config, validate_frozen)
from common.winner_pyramiding import aware
from common.universe_files import US_RETIRED_SYMBOLS, us_coverage_symbols

LOG = logging.getLogger(__name__)
ARTIFACTS = ROOT / 'artifacts/q051_paper'


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def write(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('x', encoding='utf-8') as stream:
        json.dump(value, stream, indent=2, default=str, ensure_ascii=False)


def directory(run_id):
    if not re.fullmatch(r'q051-[a-f0-9]{32}', run_id):
        raise ValueError('Q051 : identifiant de sélection exact requis')
    return ARTIFACTS / run_id


def contract(batch, artifacts_dir, day):
    from modelFactory.oracle_path.predict import load_contract
    from modelFactory.oracle_path.directional import enabled, load_manifest
    requirements = reference().get('requirements', {})
    if requirements:
        from modelFactory.oracle_path.predict import model_root
        path = model_root(artifacts_dir, batch)
        if not (path/'report.json').is_file():
            raise ValueError('B témoin : entraînement du batch non terminé ; attendre Oracle, per-symbol et anti-SL avant étape10.')
    root, protocol, profile, folds = load_contract(artifacts_dir, batch)
    if protocol['horizon'] != 10 or not enabled(protocol):
        raise ValueError('Q051 exige Oracle parcours H10 avec bundle per-symbol LONG')
    if requirements:
        if protocol.get('directional_contract', {}).get('feature_mode') != requirements['directional_feature_mode']:
            raise ValueError('B témoin : batch per-symbol compact_volatility (29 variables) requis')
        if requirements['anti_sl']:
            from modelFactory.oracle_path.anti_sl import enabled as anti_enabled, load_manifest as load_anti_manifest
            if not anti_enabled(protocol):
                raise ValueError('B + anti-SL : sélectionner un batch avec tête anti-SL entraînée')
            load_anti_manifest(root)
    manifest, _ = load_manifest(root)
    from modelFactory.oracle_path.directional import ModelSelector
    selector=ModelSelector(manifest)
    if not any(selector.select(symbol,'long',day) is not None for symbol in protocol['universe']):
        raise ValueError('Q051 : aucun modèle LONG causal disponible à cette date')
    if reference().get('pilot'):
        from .pilot import weights_file
        weights_file(root,batch,day)
        if reference()['pilot']['sizing']=='P2-P4':
            from .virtual_p2 import paper_model
            paper_model(root,batch,day)
    return root, protocol


def rank_selection(verified, model_root, universe_size):
    from backtesting.per_symbol_selection import PerSymbolSelection, attach_calibration_auc, select_per_symbol
    # Keep lineage checks on the full trained universe, exclude before all new rankings.
    verified = verified.loc[~verified.symbol.isin(US_RETIRED_SYMBOLS)].copy()
    policy = reference()['selection']
    config = PerSymbolSelection(oracle_top_n=max(1, math.ceil(universe_size*policy['oracle_fraction'])),
        long_top_n=policy['long_top_n'], allow_short=False,
        min_long_probability=policy['min_long_probability'], min_long_auc=policy['min_long_auc'])
    return select_per_symbol(attach_calibration_auc(verified, model_root), config,
        apply_anti_sl=policy.get('apply_anti_sl', True)), config


def predict(engine, *, run_id, batch, day, artifacts_dir, account='default', llm_filter_enabled=False):
    from .virtual_reset import publication
    with publication(ARTIFACTS) as publish_virtual:
        return _predict(engine, run_id=run_id, batch=batch, day=day, artifacts_dir=artifacts_dir,
                        account=account, llm_filter_enabled=llm_filter_enabled, publish_virtual=publish_virtual)


def _predict(engine, *, run_id, batch, day, artifacts_dir, account, llm_filter_enabled, publish_virtual):
    from modelFactory.oracle_path.predict import predict_oracle_path_history
    from modelFactory.oracle.predictions_store import load_oracle_predictions
    from modelFactory.oracle_path.directional import read_predictions
    folder = directory(run_id)
    folder.mkdir(parents=True, exist_ok=False)
    write(folder/'started.json', dict(profile=reference(), batch_id=batch, trade_date=day, started_at=datetime.now(UTC)))
    root, protocol = contract(batch, artifacts_dir, day)
    if llm_filter_enabled:
        if account != 'default':
            raise ValueError('Analyse LLM Q051 partagée : lancement initial sur default PAPER requis')
        from service.q051_paper.probability_filter import config as probability_config
        probability_config(protocol['horizon'], reference()['selection']['long_top_n'])
    from service.q051_paper.coverage import capture as capture_coverage
    _, broker, _ = make_broker(engine, account)
    coverage, assets = capture_coverage(broker._client, protocol['universe'], account=account, day=day)
    write(folder/'alpaca_assets.json', assets)
    write(folder/'coverage.json', coverage)
    predict_oracle_path_history(engine, batch, str(day), str(day), artifacts_dir=artifacts_dir,
                               symbols=protocol['universe'], horizon=10, paper_serving_coverage=coverage)
    cutoff = datetime.now(UTC)
    oracle = load_oracle_predictions(engine, batch_id=batch, start_date=str(day), end_date=str(day),
                                     artifacts_dir=artifacts_dir)
    from modelFactory.oracle_path.predict import prediction_coverage_ratio, coverage_minimum
    eligible = us_coverage_symbols(protocol['universe'], eligible=coverage['eligible'])
    covered = set(oracle.symbol) & set(eligible)
    minimum = coverage_minimum(len(eligible), protocol, prediction_coverage_ratio())
    if len(covered) < minimum:
        raise ValueError('Q051 : couverture Oracle insuffisante')
    verified = read_predictions(engine, root, oracle, batch, cutoff=cutoff)
    allowed = set(protocol['universe']) - US_RETIRED_SYMBOLS
    # Keep the trained TOP fraction and P2 cohort on old bundles (179), 163 after retraining.
    ranked, policy = rank_selection(verified, root, len(protocol['universe']))
    pilot_record = None
    if reference().get('pilot'):
        from .pilot import prepare, apply as apply_pilot
        pilot_record = prepare(engine,folder,ranked,root,batch,day)
    if publish_virtual and protocol.get('directional_contract', {}).get('feature_mode') == 'compact_volatility':
        from .virtual_b import observe
        observe(engine, folder, ranked, root, batch, day, eligible, signals=pilot_record,
                rerank=None if pilot_record else
                lambda: rank_selection(verified.copy(), root, len(protocol['universe']))[0])
    if pilot_record is not None:
        ranked = apply_pilot(ranked,pilot_record,reference()['pilot']['sizing'])
    llm_receipt = None
    if llm_filter_enabled:
        from service.q051_paper.probability_filter import apply
        ranked, llm_receipt = apply(engine, ranked, run_id=run_id, batch=batch, day=day,
                                    horizon=protocol['horizon'])
    ranked.to_parquet(folder/'selection.parquet', index=False)
    selected = ranked[ranked.selected].sort_values('rank')
    report = dict(status='COMPLETED', stage='predict', strategy_profile=reference()['profile_id'],
        run_id=run_id, batch_id=batch, trade_date=str(day), cutoff=cutoff.isoformat(),
        entry_time_in_force=settings().get('entry_time_in_force','opg'),
        exit_time_in_force=settings().get('exit_time_in_force','opg'),
        profile=reference(), policy=asdict(policy), universe_count=len(protocol['universe']),
        selection_universe_count=len(allowed), retired_symbols=sorted(set(protocol['universe']) - allowed),
        coverage=dict(scope=coverage['scope'], observed=len(covered), denominator=len(eligible),
            ratio=len(covered)/len(eligible), minimum=minimum, threshold=prediction_coverage_ratio(),
            excluded_count=len(protocol['universe'])-len(eligible), receipt_sha256=digest(folder/'coverage.json'),
            assets_sha256=digest(folder/'alpaca_assets.json')),
        selected=selected.symbol.tolist(), protocol_sha256=digest(root/'protocol.json'),
        directional_manifest_sha256=digest(root/'directional/manifest.json'),
        selection_sha256=digest(folder/'selection.parquet'))
    if pilot_record is not None:
        if reference()['pilot']['sizing']=='P2-P4':
            report['p2_sha256'] = pilot_record['data']['inputs']['p2_sha256']
            report['mixed_protection_enabled'] = settings()['mixed_protection_enabled']
        report.update(pilot_sha256=pilot_record['sha256'],
                      pilot_ranking=pilot_record['data']['ranking'],
                      pilot_excluded=pilot_record['data']['excluded'],
                      pilot_targets=pilot_record['data']['targets'],
                      pilot_history_count=len(pilot_record['data']['history']))
    if llm_receipt is not None:
        report['llm_filter'] = llm_receipt
    from modelFactory.oracle_path.anti_sl import enabled as anti_enabled
    if anti_enabled(protocol):
        report.update(anti_sl_manifest_sha256=digest(root/'anti_sl/manifest.json'),
            anti_sl_excluded=int(ranked.anti_sl_rejected.sum()),
            anti_sl_automatic=reference()['selection'].get('apply_anti_sl', True))
    write(folder/'selection.json', report)
    write(folder/'seal.json', dict(report_sha256=digest(folder/'selection.json')))
    if publish_virtual and protocol.get('directional_contract', {}).get('feature_mode') == 'compact_volatility':
        try:
            from .e28 import observe as observe_e28
            observe_e28(engine, folder)
        except Exception:
            LOG.warning('E28 virtuel indisponible le %s. La sélection PAPER reste inchangée.', day, exc_info=True)
        try:
            from .virtual_followups import observe
            observe(engine, folder, root)
        except Exception:
            LOG.warning('Suivis virtuels indépendants indisponibles le %s. Sélection PAPER inchangée.', day, exc_info=True)
    LOG.info('%s : TOP%d Oracle → %d LONG (TOP%d puis score>0.50/AUC>=0.50, sans remplissage)',
             reference()['profile_id'], policy.oracle_top_n, len(selected), policy.long_top_n)
    return report


def qualified(run_id, *, batch, day, artifacts_dir, engine=None, require_human=True):
    folder = directory(run_id)
    report = json.loads((folder/'selection.json').read_text(encoding='utf-8'))
    seal = json.loads((folder/'seal.json').read_text())
    root, protocol = contract(batch, artifacts_dir, day)
    validate_frozen(report['profile'])
    if report['profile'] != reference():
        raise ValueError('Profil de la sélection différent du lancement ; reprendre le profil exact de l’étape10')
    from modelFactory.oracle_path.anti_sl import enabled as anti_enabled
    if anti_enabled(protocol) and report.get('anti_sl_manifest_sha256')!=digest(root/'anti_sl/manifest.json'):
        raise ValueError('Q051 : manifeste anti-SL différent de la sélection publiée')
    if (report['status'] != 'COMPLETED' or report['trade_date'] != str(day) or report['batch_id'] != batch
            or seal['report_sha256'] != digest(folder/'selection.json')
            or report['selection_sha256'] != digest(folder/'selection.parquet')
            or report['protocol_sha256'] != digest(root/'protocol.json')
            or report['directional_manifest_sha256'] != digest(root/'directional/manifest.json')
            or aware(report['cutoff']) > datetime.now(UTC)):
        raise ValueError('Q051 : sélection incomplète, modifiée ou autre modèle/date')
    from service.q051_paper.coverage import validate, fingerprint, timestamp
    coverage = json.loads((folder/'coverage.json').read_text(encoding='utf-8'))
    assets = json.loads((folder/'alpaca_assets.json').read_text(encoding='utf-8'))
    if (report['coverage']['receipt_sha256'] != digest(folder/'coverage.json')
            or report['coverage']['assets_sha256'] != digest(folder/'alpaca_assets.json')
            or coverage['source_payload_sha256'] != fingerprint(assets)):
        raise ValueError('Q051 : preuve de couverture modifiée')
    validate(coverage, protocol['universe'], [day], now=timestamp(coverage['observed_at']))
    if reference().get('pilot'):
        from .pilot import validate as validate_pilot
        if reference()['pilot']['sizing']=='P2-P4':
            from .virtual_p2 import paper_model
            if report.get('p2_sha256') != paper_model(root,batch,day)[1]:
                raise ValueError('Modèle P2 différent de la sélection de l’étape 10')
        validate_pilot(folder,report,pd.read_parquet(folder/'selection.parquet'))
    if report.get('llm_filter'):
        if engine is None:raise ValueError('Moteur US requis pour revalider les preuves LLM archivées')
        from service.llm_directional.prompts import probability_protocol
        from service.q051_paper.probability_filter import validate as validate_probability
        from service.q051_paper.llm_filter import validate as validate_legacy
        validate_llm=validate_probability if probability_protocol(report['llm_filter'].get('protocol')) else validate_legacy
        validate_llm(engine, report, pd.read_parquet(folder/'selection.parquet'), day)
        if require_human:
            from .human_selection import effective
            report,_=effective(folder,report,pd.read_parquet(folder/'selection.parquet'))
    return folder, report


def make_broker(engine, account, *, entry_time_in_force=None,exit_time_in_force=None):
    from execution_engine.db_io import ExecutionRepository
    from execution_engine.broker_adapter import BrokerAdapter
    from service.alpaca.trading_client import AlpacaTradingClient
    from common.verified_http import verified_session
    cfg = execution_config(account,entry_time_in_force=entry_time_in_force or settings().get('entry_time_in_force','opg'),
        exit_time_in_force=exit_time_in_force or settings().get('exit_time_in_force','opg'))
    return ExecutionRepository(engine), BrokerAdapter(AlpacaTradingClient(broker_mode='paper', account_id=account,
        session=verified_session()), cfg), cfg


def risk(engine, folder, selection, account, day):
    from .human_selection import required,effective
    if required(selection):
        original=json.loads((folder/'selection.json').read_text(encoding='utf-8'))
        selection,_=effective(folder,original,pd.read_parquet(folder/'selection.parquet'))
    from service.q051_paper.risk import capture, check_concentration, complete_context, quantity
    from common.q051_paper import risk_config
    repo, broker, config = make_broker(engine, account,entry_time_in_force=selection.get('entry_time_in_force','opg'),
        exit_time_in_force=selection.get('exit_time_in_force','opg'))
    account_folder = folder/'accounts'/account
    account_folder.mkdir(parents=True, exist_ok=True)
    path = account_folder/'risk.json'
    if path.exists():
        saved = json.loads(path.read_text())
        seal = account_folder/'risk.seal.json'
        if (saved.get('status') == 'COMPLETED' and saved.get('selection_sha256') == digest(folder/'selection.json')
                and saved.get('human_selection_sha256') == selection.get('human_selection_sha256')
                and seal.exists() and json.loads(seal.read_text())['risk_sha256'] == digest(path)):
            return saved
        raise ValueError('Q051 : risque précédent incomplet ; réconciliation requise')
    owner = uuid.uuid4().hex
    if not repo.acquire_execution_lock(account_id=account, exec_run_id=owner):
        raise ValueError('Q051 : compte déjà en cours d’exécution')
    try:
        write(account_folder/'risk.claim.json', dict(account_id=account, run_id=owner, started_at=datetime.now(UTC)))
        ranked = pd.read_parquet(folder/'selection.parquet')
        from .human_selection import effective,required
        if required(selection):
            original=json.loads((folder/'selection.json').read_text(encoding='utf-8'))
            selection,ranked=effective(folder,original,ranked)
        pilot = reference().get('pilot')
        if pilot:
            from .pilot import validate as validate_pilot
            weights = validate_pilot(folder,selection,ranked)
        selected = ranked[ranked.selected].sort_values('rank')
        if pilot:
            selected = selected.assign(rank=selected.symbol.map(
                {s:i for i,s in enumerate(weights,1)})).sort_values('rank')
        now = datetime.now(UTC)
        context = capture(repo, broker, account, day, now)
        mixed = None
        use_mixed = pilot and pilot['sizing']=='P2-P4' and selection.get('mixed_protection_enabled') is True
        if len(selected) or (use_mixed and context['positions']):
            context = complete_context(context, engine, selected.symbol.tolist())
        if use_mixed:
            from .mixed import decision as mixed_decision
            mixed = mixed_decision(engine, broker, context)
            if mixed['active']:
                weights = {s:w*.75 for s,w in weights.items()}
        decisions, targets = [], []
        for row in selected.to_dict('records'):
            symbol = row['symbol']
            if symbol in US_RETIRED_SYMBOLS:
                LOG.warning('Q051 %s : titre retiré de l’univers US, entrée refusée', symbol)
                continue
            price = context['reference_closes'].get(symbol)
            if price is None or not math.isfinite(float(price)) or price <= 0:
                LOG.warning('Q051 %s : clôture J absente, entrée refusée', symbol)
                continue
            asset = broker._client.get_asset(symbol)
            if asset.get('tradable') is not True or asset.get('status') != 'active':
                decision = dict(quantity=0, reason='BROKER_ASSET_NOT_TRADABLE')
            else:
                context['concentration_allowed'] = check_concentration(engine, account, symbol, now,
                    day, risk_config(context['equity']), 'ENTRY')
                if pilot:
                    context['pilot_weight'] = weights[symbol]
                decision = quantity(symbol=symbol, price=float(price), proposed=math.floor(context['equity']/price), context=context)
            q = decision['quantity']
            record = dict(run_id=owner, account_id=account, trade_date=day, symbol=symbol,
                decision='APPROVED' if q else 'REJECTED', reason=decision['reason'][:255],
                shares=q, approved_shares=q, proposed_shares=q, entry_price=float(price),
                target_weight=q*price/context['equity'], target_notional=q*price,
                score_used=float(row['long_probability']), score_source='q051_per_symbol_long',
                conviction_score=float(row['long_probability']), predicted_proba=float(row['long_probability']),
                sizing_method=(pilot['sizing']+'_pilot_sl5' if pilot else
                    'q051_sl5_cov60_vol20' if reference()['portfolio_volatility'].get('enabled', True)
                    else 'b_witness_sl5'), selection_rank=int(row['rank']), decision_rank=int(row['rank']),
                sector=context['sector_map'].get(symbol, 'UNKNOWN'), side='long',
                selector_signal_mode=reference()['profile_id'],
                selection_explanation=f'TOP10% Oracle → TOP{reference()["selection"]["long_top_n"]} LONG; score>0.50; AUC>=0.50',
                selector_earnings_blackout=False, price_asof_date=day, prediction_asof_date=day,
                stop_price_initial=float(price)*.95, risk_per_share=float(price)*.05,
                risk_budget_dollars=context['equity']*.0125, initial_risk_dollars=q*price*.05,
                take_profit_price=None)
            if pilot:
                record['selection_explanation'] += f" → {pilot['sizing']} poids cible {weights[symbol]:.6%}"
            decisions.append(record)
            if q:
                targets.append(record)
                context['pending_entries'].append(dict(symbol=symbol, side='buy', notional=q*price))
                context['available_buying_power'] -= q*price*1.0025
        # Canonical decisions and targets commit together. A publication failure
        # leaves the claim ambiguous, never permission for another set of buys.
        with engine.begin() as conn:
            for table_name, records in [('risk_decisions', decisions), ('portfolio_targets', targets)]:
                if records:
                    table = Table(table_name, MetaData(), autoload_with=conn)
                    conn.execute(table.insert(), [{k:v for k,v in r.items() if k in table.c} for r in records])
        report = dict(status='COMPLETED', stage='risk', run_id=owner, risk_run_id=owner,
            q051_run_id=selection['run_id'], account_id=account, trade_date=str(day),
            strategy_profile=reference()['profile_id'], selection_sha256=digest(folder/'selection.json'),
            equity=context['equity'], decisions=decisions, targets=len(targets), approved_count=len(targets),
            rejected_count=len(decisions)-len(targets), selected_count=len(selected),
            regime_allowed=context['regime_allowed'], profile_sha256=reference()['sha256'],
            finished_at=datetime.now(UTC).isoformat())
        if pilot:
            report.update(pilot_sha256=selection['pilot_sha256'],pilot_weights=weights)
        if mixed is not None:
            report['mixed_protection'] = mixed
        if selection.get('llm_filter'):
            report['llm_filter'] = selection['llm_filter']
        if selection.get('human_selection_sha256'):
            report['human_selection_sha256']=selection['human_selection_sha256']
        write(path, report)
        write(account_folder/'risk.seal.json', dict(risk_sha256=digest(path)))
        return report
    finally:
        repo.release_execution_lock(account_id=account, exec_run_id=owner)


def execute(engine, folder, selection, account, day):
    from .human_selection import required,effective
    if required(selection):
        original=json.loads((folder/'selection.json').read_text(encoding='utf-8'))
        selection,_=effective(folder,original,pd.read_parquet(folder/'selection.parquet'))
    from execution_engine.winner_plans import stage_targets, require_campaign_watcher
    from execution_engine.winner_campaign_store import WinnerCampaignStore
    from execution_engine.winner_standard_entry import submit_standard_plans
    from common.q051_paper import entry_window
    p = folder/'accounts'/account
    risk_path = p/'risk.json'
    result = json.loads(risk_path.read_text())
    if json.loads((p/'risk.seal.json').read_text())['risk_sha256'] != digest(risk_path):
        raise ValueError('Q051 : bilan de risque modifié après publication')
    if (result.get('status') != 'COMPLETED' or result['account_id'] != account
            or result['trade_date'] != str(day) or result['q051_run_id'] != selection['run_id']
            or result['selection_sha256'] != digest(folder/'selection.json')
            or result['profile_sha256'] != reference()['sha256']):
        raise ValueError('Q051 : risque exact du compte/date/sélection requis')
    if result.get('human_selection_sha256')!=selection.get('human_selection_sha256'):
        raise ValueError('Q051 : validation humaine différente de celle dimensionnée au risque')
    if reference().get('pilot'):
        if (result.get('pilot_sha256')!=selection.get('pilot_sha256') or not result.get('pilot_sha256')
                or any(d['symbol'] not in selection['selected'] or
                       d['target_weight']>result['pilot_weights'][d['symbol']]+1e-10
                       for d in result['decisions'])):
            raise ValueError('Pilote : poids ou sélection non conformes à l’étape 11')
    mixed = result.get('mixed_protection')
    if mixed is not None and (reference().get('pilot',{}).get('sizing')!='P2-P4'
                              or not selection.get('mixed_protection_enabled')):
        raise ValueError('Mixte PAPER : sélection incompatible')
    if not result['targets'] and not (mixed and mixed['changes']):
        return dict(status='COMPLETED', stage='execution', targets=0, submitted=0, reason='NO_RISK_TARGETS')
    if (p/'execution.json').exists():
        saved = json.loads((p/'execution.json').read_text())
        if saved.get('risk_run_id') != result['risk_run_id']:
            raise ValueError('Q051 : exécution antérieure d’un autre risque')
        return saved
    repo, broker, cfg = make_broker(engine, account,entry_time_in_force=selection.get('entry_time_in_force','opg'),
        exit_time_in_force=selection.get('exit_time_in_force','opg'))
    require_campaign_watcher(repo, cfg)
    owner = uuid.uuid4().hex
    if not repo.acquire_execution_lock(account_id=account, exec_run_id=owner):
        raise ValueError('Q051 : verrou d’exécution du compte actif')
    try:
        write(p/'execution.claim.json', dict(exec_run_id=owner, risk_run_id=result['risk_run_id'], started_at=datetime.now(UTC)))
        targets = repo.load_portfolio_targets(risk_run_id=result['risk_run_id'], trade_date=day, account_id=account) if result['targets'] else []
        if (len(targets) != result['targets'] or {t.symbol for t in targets} !=
                {d['symbol'] for d in result['decisions'] if d['approved_shares'] > 0}):
            raise ValueError('Q051 : cibles SQL différentes du risque publié')
        expected = {r['symbol']:r for r in result['decisions'] if r['approved_shares'] > 0}
        for target in targets:
            record = expected[target.symbol]
            if (target.side not in ('long','buy') or target.target_shares != record['shares']
                    or target.entry_price != record['entry_price']
                    or (reference().get('pilot') and not math.isclose(target.target_weight,
                        record['target_weight'],abs_tol=1e-6))
                    or target.risk_budget_dollars != record['risk_budget_dollars']):
                raise ValueError('Q051 : quantité/prix/budget SQL modifié après le risque')
        repo.insert_execution_run(exec_run_id=owner, risk_run_id=result['risk_run_id'], trade_date=day,
            broker_mode='paper', dry_run=False, total_targets=len(targets), account_id=account,
            execution_profile=cfg.execution_profile, submission_window=cfg.submission_window)
        if targets:
            repo.snapshot_execution_targets(exec_run_id=owner, account_id=account, targets=targets)
        store = WinnerCampaignStore(engine)
        _, plans = stage_targets(store, targets, cfg, owner)
        if mixed is not None:
            from .mixed import arm
            arm(store, account, mixed, result['risk_run_id'], plans)
        runtime = submit_standard_plans(store, repo, broker, cfg, plans)
        if runtime.get('requires_reconciliation'):
            repo.update_execution_run_status(owner, 'FAILED')
            raise ValueError('Q051 : soumission ambiguë, campagnes conservées ; aucune relance automatique')
        report = dict(status='COMPLETED', stage='execution', exec_run_id=owner,
            entry_time_in_force=selection.get('entry_time_in_force','opg'),
            exit_time_in_force=selection.get('exit_time_in_force','opg'),
            risk_run_id=result['risk_run_id'], account_id=account, trade_date=str(day),
            targets=len(targets), plans=plans, winner_standard_entry=runtime,
            submitted=runtime['winner_buys_submitted'], profile_sha256=reference()['sha256'])
        if mixed is not None:
            report['mixed_protection'] = mixed
        if selection.get('llm_filter'):
            report['llm_filter'] = selection['llm_filter']
        write(p/'execution.json', report)
        repo.update_execution_run_status(owner, 'COMPLETED')
        return report
    finally:
        repo.release_execution_lock(account_id=account, exec_run_id=owner)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stage', choices=['predict','risk','execution'], required=True)
    parser.add_argument('--run-id', required=True)
    parser.add_argument('--batch-id', required=True)
    parser.add_argument('--trade-date', required=True)
    parser.add_argument('--account', required=True)
    parser.add_argument('--artifacts-dir', default='artifacts/models')
    from common.q051_paper import PROFILE_FILES, PROFILE_ID, profile_scope
    parser.add_argument('--profile-id', choices=list(PROFILE_FILES), default=PROFILE_ID)
    parser.add_argument('--llm-filter', action='store_true', help='Filtre LLM du batch ou choix manuel, figé pour cette sélection')
    args = parser.parse_args()
    with profile_scope(args.profile_id):
        run_stage(args)


def run_stage(args):
    from service.paper_reset.guard import check_available
    check_available(args.account)
    logging.basicConfig(level=logging.INFO)
    require_paper(args.account)
    if getattr(args,'llm_filter',False) and args.stage != 'predict':
        raise ValueError('L’option LLM appartient à la nouvelle sélection de l’étape10 ; reprise scellée à11/12')
    policy = settings()
    if (not policy['enabled'] or policy['model_batch_id'] != args.batch_id
            or Path(args.artifacts_dir).resolve() != Path(policy['artifacts_dir']).resolve()):
        raise ValueError('Q051 : profil désactivé ou batch différent du paramétrage actif')
    from common.q051_paper import PILOT_IDS
    if (args.stage == 'predict' or args.profile_id in PILOT_IDS.values()
            or policy['profile_id'] in PILOT_IDS.values()) and policy['profile_id'] != args.profile_id:
        raise ValueError('Profil de prédiction différent du paramétrage actif ; reconstruire le lancement')
    from database.connection import get_sqlalchemy_engine
    engine = get_sqlalchemy_engine(db_name='alpha_trade')
    if engine.url.database != 'alpha_trade':
        raise ValueError('Q051 exclusivement alpha_trade US')
    day = date.fromisoformat(args.trade_date)
    if args.stage == 'predict':
        report = predict(engine, run_id=args.run_id, batch=args.batch_id, day=day,
                         artifacts_dir=args.artifacts_dir, account=args.account,
                         **({'llm_filter_enabled':True} if getattr(args,'llm_filter',False) else {}))
    else:
        folder, selected = qualified(args.run_id, batch=args.batch_id, day=day, artifacts_dir=args.artifacts_dir,engine=engine)
        report = risk(engine, folder, selected, args.account, day) if args.stage == 'risk' else execute(engine, folder, selected, args.account, day)
    from database.run_business_summaries import emit_run_summary, persist_run_business_summary
    summary = dict(report, step_key={'predict':'ml_predict','risk':'risk_management','execution':'execution'}[args.stage])
    summary.update(account_id=args.account, trade_date=str(day), run_mode='paper',
                   execution_mode='paper', broker_mode='paper', dry_run=False)
    if args.stage == 'execution':
        summary['run_id'] = report.get('exec_run_id', args.run_id)
    persist_run_business_summary(engine=engine, summary=summary, step_key=summary['step_key'],
        account_id=args.account, trade_date=day, entity_run_id=summary.get('run_id'), status=report['status'])
    emit_run_summary(summary)
    if args.stage in ('risk','execution'):
        from service.pipeline_telegram import notify_risk, notify_execution
        if args.stage == 'risk':
            notify_risk(engine, summary, args.account)
        else:
            notify_execution(engine, summary)


if __name__ == '__main__':
    main()
