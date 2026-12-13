"""Configurable scheduled US steps 1..14 using the Pipeline page workflow."""
from __future__ import annotations

from dataclasses import asdict, replace
from datetime import UTC, datetime, timedelta
import json
import logging
from pathlib import Path
import time
from zoneinfo import ZoneInfo

from common.market_calendar import get_market_calendar
from common.config_loader import load_config
from service.llm_directional.config import load_filter_config
from ihm.services.pipeline_runner import (
    build_pipeline_command, get_pipeline_steps, pipeline_page_default_options,
)

LOGGER = logging.getLogger(__name__)
ROOT = Path(__file__).resolve().parents[2]
WORKFLOW_FINALIZATION_TIMEOUT_SECONDS = 120


def load_pipeline_policy():
    policy = load_config(str(ROOT/'config.yaml')).get('us_pipeline')
    if not isinstance(policy, dict):
        raise ValueError('Section us_pipeline required in config.yaml')
    return policy


def selected_steps(numbers, *, config_key='steps'):
    if (not isinstance(numbers, list) or not numbers or
            any(type(n) is not int or not 1 <= n <= 14 for n in numbers) or
            len(set(numbers)) != len(numbers)):
        raise ValueError(f'us_pipeline.{config_key} must be a nonempty list of unique integers 1..14')
    wanted = sorted(numbers)
    steps = tuple(s for s in get_pipeline_steps() if s.num in {str(n) for n in wanted})
    if [s.num for s in steps] != [str(n) for n in wanted]:
        raise ValueError('US Pipeline definition differs from selected numbered steps')
    return steps


def session_steps(policy, day):
    """Choose once from the US session, never from the clock of a later step."""
    key = 'steps_friday' if day.weekday() == 4 else 'steps'
    return key, selected_steps(policy.get(key), config_key=key)


def require_paper_account(account_id):
    # Fresh local registry, no broker request or credentials in the plan.
    from service.alpaca.accounts import AccountRegistry
    if AccountRegistry().resolve(account_id).mode != 'paper':
        raise ValueError('us_pipeline PAPER requires an Alpaca account configured in paper mode')


def execution_options(options, policy, steps):
    if options.execution_mode == 'live':
        raise ValueError('Scheduled us_pipeline forbids LIVE execution')
    mode = policy.get('execution_mode', 'simulate')
    account_id = policy.get('account_id', 'default')
    if mode not in ('simulate', 'paper'):
        raise ValueError('us_pipeline.execution_mode must be simulate or paper; LIVE forbidden')
    if not isinstance(account_id, str) or not account_id.strip():
        raise ValueError('us_pipeline.account_id must be a nonempty account identifier')
    account_id = account_id.strip()
    # Corporate actions have no simulation flag: they read the broker and/or
    # update the account ledger. Never target a LIVE account via 13/14, even
    # when the execution step itself is configured as simulate.
    if (any(s.num in ('13', '14') for s in steps) or
            mode == 'paper' and any(s.num in ('11', '12') for s in steps)):
        require_paper_account(account_id)
    return replace(options, execution_mode=mode, account_id=account_id)


def collection_options(options, cfg, day):
    """Pin collection windows to the session, not the wall clock after midnight."""
    from common.universe_files import universe_file_source_from_path
    values = {}
    bars = cfg.get('bars_collection') or {}
    values.update(eodhd_import_target_date=day.isoformat(),
                  eodhd_import_require_target_coverage=True,
                  eodhd_import_wait_for_publication=True,
                  eodhd_import_min_target_coverage=float(bars.get('min_coverage_ratio', .95)),
                  eodhd_import_benchmark_symbol=str(bars.get('benchmark_symbol', 'SPY')))
    shared_file = cfg.get('symbols_file')
    if shared_file:
        source = universe_file_source_from_path(shared_file, root=ROOT)
        values.update(screener_custom_universe_file=str(shared_file),
                      sentiment_pipeline_symbol_source=source,
                      ml_predict_symbol_source=source,
                      eodhd_import_symbol_source=source)
    for name in ('quotes', 'earnings'):
        policy = cfg.get(f'{name}_collection')
        if policy is None:
            continue
        prefix = f'data_integrity_{name}_'
        source = universe_file_source_from_path(shared_file or policy['symbols_file'], root=ROOT)
        lookback = int(policy['lookback_days'])
        forward = int(policy.get('forward_days', 0))
        if lookback < 0 or forward < 0:
            raise ValueError('Collection windows must be nonnegative')
        values.update({prefix+'symbol_source': source,
            prefix+'from_date': (day-timedelta(days=lookback)).isoformat(),
            prefix+'to_date': (day+timedelta(days=forward)).isoformat(),
            prefix+'batch_size': int(policy['batch_size'])})
        if name == 'earnings':
            values[prefix+'provider'] = policy.get('provider', 'finnhub')
            values[prefix+'resume'] = True
        else:
            # The scheduled session contract is always historical, never RT.
            values[prefix+'mode'] = 'historical'
    return replace(options, **values)


def llm_options(options, steps, *, config=None):
    """Bind scheduled 10/11/12 to the explicit LLM policy, never UI state.

    Collection-only runs do not invoke or validate the optional LLM service.
    A fresh scheduled selection requires step 10; never adopt a latest LLM run.
    The batch's shared collection universe remains authoritative.
    """
    if options.q051_paper_enabled:
        return options
    from ihm.services.pipeline_runner import path_directional_options
    normalized=path_directional_options(options)
    if normalized is not options:return normalized
    numbers = {step.num for step in steps}
    if not numbers.intersection({'10', '11', '12'}):
        return options
    config = config if config is not None else load_filter_config()
    if not config.enabled:
        # The shared switch also overrides stale launch/session options.
        return replace(options, llm_filter_enabled=False, llm_filter_run_id=None,
                       llm_specific_protections=False)
    if '10' not in numbers:
        raise ValueError('us_pipeline : filtre LLM actif, inclure étape 10 avant 11/12 ; aucun fallback latest')
    if options.execution_mode != 'paper' or options.account_id != 'default':
        raise ValueError('us_pipeline : filtre LLM réservé au compte default PAPER')
    import uuid
    return replace(options,
        llm_filter_enabled=True,
        llm_filter_run_id=f'llm-{uuid.uuid4().hex}',
        llm_specific_protections=bool(config.protections and config.protections.enabled),
        ml_predict_batch_id=config.default_oracle_batch_id,
        ml_live_predict_batch_id=config.default_oracle_batch_id)


def options_filter_options(options, steps, *, config=None):
    if options.q051_paper_enabled:
        return options
    from ihm.services.pipeline_runner import path_directional_options
    normalized=path_directional_options(options)
    if normalized is not options:return normalized
    if not {s.num for s in steps}.intersection({'10', '11', '12'}):
        return options
    from service.options_directional.config import load_options_filter_config
    config = config if config is not None else load_options_filter_config()
    if not config.enabled:
        return replace(options, options_filter_enabled=False, options_filter_run_id=None)
    if options.llm_filter_enabled:
        raise ValueError('us_pipeline : choisir un seul filtre LLM ou options, pas de cumul implicite')
    if '10' not in {s.num for s in steps}:
        raise ValueError('us_pipeline : filtre options actif, inclure étape 10 avant 11/12')
    if options.execution_mode != 'paper':
        raise ValueError('us_pipeline : filtre options réservé aux comptes PAPER')
    require_paper_account(options.account_id or 'default')
    import uuid
    return replace(options, options_filter_enabled=True, options_filter_run_id=f'opt-{uuid.uuid4().hex}',
                   ml_predict_batch_id=config.default_oracle_batch_id,
                   ml_live_predict_batch_id=config.default_oracle_batch_id)


def gpt_filter_enabled(policy):
    value = policy.get('gpt_filter_enabled', False)
    if type(value) is not bool:
        raise ValueError('us_pipeline.gpt_filter_enabled : booléen true/false requis')
    return value


def fresh_pipeline_options(cfg, policy, day, steps):
    """One fresh daily configuration for the scheduler and the Pipeline page.

    Read-only construction: never starts a collector, watcher or broker order.
    Recovery retains its already sealed options instead of calling this helper.
    """
    options = collection_options(pipeline_page_default_options(trade_date=str(day)), cfg, day)
    options = execution_options(options, policy, steps)
    if {s.num for s in steps}.intersection({'10', '11', '12'}):
        from common.q051_paper import pipeline_options
        options = pipeline_options(options, policy)
        if options.q051_paper_enabled and {s.num for s in steps}.intersection({'11', '12'}) and '10' not in {s.num for s in steps}:
            raise ValueError('Q051 quotidien : inclure étape 10 pour figer une nouvelle sélection partagée')
    options = llm_options(options, steps)
    options = options_filter_options(options, steps)
    configured_gpt = gpt_filter_enabled(policy)
    override = cfg.get('_manual_q051_llm_filter')
    if override is not None and type(override) is not bool:
        raise ValueError('Option GPT du lancement : booléen requis')
    enabled_gpt = configured_gpt if override is None else override
    if enabled_gpt and {s.num for s in steps}.intersection({'10', '11', '12'}):
        if not options.q051_paper_enabled or options.execution_mode != 'paper' or options.account_id != 'default':
            raise ValueError('Filtre GPT du batch : profil Q051/B actif sur default PAPER requis')
        if not {'10', '11', '12'} <= {s.num for s in steps}:
            raise ValueError('Filtre GPT du batch : inclure les étapes 10/11/12')
        from service.llm_directional.config import load_filter_config as llm_config
        if override is not None and not llm_config().manual_opt_in_allowed:
            raise ValueError('Activation LLM manuelle interdite dans config.yaml')
        options = replace(options, llm_filter_enabled=True, llm_specific_protections=False)
    elif options.q051_paper_enabled or 'gpt_filter_enabled' in policy or override is not None:
        options = replace(options, llm_filter_enabled=False, llm_filter_run_id=None, llm_specific_protections=False)
    return options


def session_plan(now, *, calendar=None):
    """No weekday-only fallback; date is the actual NY session, frozen once."""
    if now.tzinfo is None:
        raise ValueError('Aware run timestamp required')
    paris, ny = now.astimezone(ZoneInfo('Europe/Paris')), now.astimezone(ZoneInfo('America/New_York'))
    day = ny.date()
    calendar = calendar or get_market_calendar('US_EQ', allow_us_weekday_fallback=False)
    if paris.weekday() >= 5 or day.weekday() >= 5:
        return day, 'NON_TRADING_DAY'
    sessions = calendar.sessions(day, day)
    opened = [s for s in sessions if s.is_open]
    if not opened:
        return day, 'NON_TRADING_DAY'
    if len(opened) != 1 or opened[0].close_at_utc is None:
        raise ValueError('Ambiguous US calendar session')
    if now < opened[0].close_at_utc:
        return day, 'SESSION_NOT_CLOSED'
    return day, None


def additional_paper_accounts(options, policy, steps):
    """Freeze the secondary account list; never duplicate prediction or use LIVE."""
    enabled = policy.get('run_other_paper_accounts', True)
    if type(enabled) is not bool:
        raise ValueError('us_pipeline.run_other_paper_accounts must be boolean')
    if not enabled or options.execution_mode != 'paper' or not {'11', '12'} <= {s.num for s in steps}:
        return ()
    if options.llm_filter_enabled and not options.q051_paper_enabled:
        raise ValueError('us_pipeline : filtre LLM limité à default ; mettre run_other_paper_accounts: false')
    from service.alpaca.accounts import AccountRegistry
    # Registry objects contain credentials; only their identifiers leave here.
    return tuple(dict.fromkeys(a.account_id for a in AccountRegistry().list_accounts()
        if a.mode == 'paper' and a.account_id != options.account_id))


def execute_pipeline(engine, cfg, run_id, dry_run, *, now=None):
    """The broker exit phase also runs when a workflow fails before step12.

    Existing positions' frozen exits still run after a workflow failure,
    including watcher startup failure. New-entry checks remain unchanged.
    """
    from service.forward_pit.batch import BatchRunError
    from execution_engine.winner_horizon_queue import enabled,run as queue_exits
    outcome=None
    failure=None
    try:
        outcome=_execute_pipeline(engine,cfg,run_id,dry_run,now=now)
    except BatchRunError as exc:
        outcome=exc.outcome
        failure=exc
    if (outcome is not None and not dry_run and outcome.details.get('execution_orders')
            and outcome.details.get('execution_mode')=='paper' and enabled(load_pipeline_policy())):
        results=[]
        directory=ROOT/'artifacts/operations/us_pipeline'/run_id
        accounts=list(dict.fromkeys([outcome.details['account_id'],*outcome.details.get('other_paper_accounts',[])]))
        for account in accounts:
            try:
                result=queue_exits(engine,account,source_run_id=run_id,directory=directory)
            except Exception as exc:
                LOGGER.exception('Contrôle final des sorties échéance impossible compte=%s',account)
                result=dict(account_id=account,status='FAILED',submitted=0,failed=1,reason=str(exc)[:400])
            results.append(result)
            if result.get('failed'):
                outcome.failed=max(outcome.failed,1)  # Global final-phase failure, not extra workflow steps.
                outcome.warnings.append(f'Sorties échéance {account} : {result["failed"]} sortie(s) non confirmée(s)')
        outcome.details['horizon_exit_queue']=results
        directory.mkdir(parents=True,exist_ok=True)
        (directory/'horizon-exits-summary.json').write_text(json.dumps(results,indent=2),encoding='utf-8')
    if failure is not None:
        raise failure
    return outcome


def _execute_pipeline(engine, cfg, run_id, dry_run, *, now=None):
    # Lazy import prevents the registration module from forming an import cycle.
    from service.forward_pit.batch import Outcome, BatchRunError
    from ihm.services.process_registry import start_pipeline_workflow, poll_pipeline_run
    if engine.url.database != 'alpha_trade':
        raise ValueError('US pipeline requires alpha_trade, never CN/FR')
    if cfg.get('market_code') != 'US_EQ':
        raise ValueError('US_EQ market scope required')
    recovery = None
    if cfg.get('_manual_recovery_date') is not None:
        from service.forward_pit.us_pipeline_recovery import require_recovery
        recovery = require_recovery(engine, cfg['_manual_recovery_date'], now=now,
                                    root=ROOT, exclude_run_id=run_id)
        from datetime import date
        day, skip = date.fromisoformat(recovery['trade_date']), None
    else:
        day, skip = session_plan(now or datetime.now(UTC))
    policy = load_pipeline_policy()
    if skip:
        return Outcome(details={'skip_reason': skip, 'trade_date': str(day), 'counter_unit': 'pipeline_steps'})
    steps_key, steps = session_steps(policy, day)
    if recovery and recovery['resume_options']:
        from ihm.services.pipeline_runner import PipelineLaunchOptions
        options = PipelineLaunchOptions(**recovery['resume_options'])
        if options.trade_date != str(day) or options.account_id != policy.get('account_id', 'default'):
            raise ValueError('Rattrapage : séance/compte différent du plan initial')
        checked = execution_options(options, policy, steps)
        if checked.execution_mode != options.execution_mode:
            raise ValueError('Rattrapage : mode d’exécution différent du plan initial')
    else:
        options = fresh_pipeline_options(cfg, policy, day, steps)
    other_accounts = additional_paper_accounts(options, policy, steps)
    secondary_steps = selected_steps([11, 12])
    account_plans = [(replace(options, account_id=account), secondary_steps) for account in other_accounts]
    preserved = set(recovery['completed_accounts']) if recovery else set()
    all_accounts = {options.account_id, *other_accounts}
    if not preserved.issubset(all_accounts):
        raise ValueError('Rattrapage : liste des comptes différente du plan initial')
    remaining_plans = [(opts, seq) for opts, seq in [(options, steps), *account_plans]
                       if opts.account_id not in preserved]
    if not remaining_plans:
        raise ValueError('Tous les comptes sont déjà finalisés pour cette séance')
    plan = dict(market_code='US_EQ', trade_date=str(day), defaults='FRESH_PIPELINE_PAGE',
        strategy_profile=options.q051_profile_id if options.q051_paper_enabled else 'standard',
        date_override='PIN_LAST_CLOSED_SESSION_EXPLICIT_RECOVERY' if recovery else 'PIN_CURRENT_US_SESSION_NO_OLD_SNAPSHOT', options=asdict(options),
        steps=[dict(number=s.num, key=s.key, command=build_pipeline_command(s.key, options)) for s in steps],
        selected_step_numbers=[int(s.num) for s in steps],
        configuration_source='config.yaml:us_pipeline',
        steps_configuration_source=f'config.yaml:us_pipeline.{steps_key}',
        counter_unit='pipeline_steps', training=False,
        account_id=options.account_id,
        execution_mode=options.execution_mode,
        run_other_paper_accounts=policy.get('run_other_paper_accounts', True),
        other_paper_accounts=list(other_accounts),
        additional_account_workflows=[dict(account_id=account_options.account_id,
            selected_step_numbers=[11, 12],
            steps=[dict(number=s.num, key=s.key, command=build_pipeline_command(s.key, account_options))
                   for s in account_steps]) for account_options, account_steps in account_plans],
        watcher_before_execution=any(s.num=='12' for s in steps) and options.execution_mode=='paper',
        execution_orders=any(s.num=='12' for s in steps) and options.execution_mode=='paper')
    from execution_engine.winner_horizon_queue import enabled as horizon_queue_enabled
    plan['horizon_exit_queue_enabled']=horizon_queue_enabled(policy)
    if options.q051_paper_enabled:
        from common.q051_paper import reference
        active_profile = reference(options.q051_profile_id)
        if active_profile.get('pilot'):
            LOGGER.info('Pilote PAPER partagé %s, espérance nette + T3, 5 positions maximum, poids maximal 20%%',
                        active_profile['pilot']['sizing'])
        LOGGER.info('Profil %s PAPER actif : TOP10%% Oracle H10 → TOP%d LONG, SL5/open11, '
            'plafond achats1x, sans B4/DD15 ni options ; LLM activé=%s anti-SL=%s vol20=%s régime=%s sélection=%s modèle=%s',
            options.q051_profile_id, active_profile['selection']['long_top_n'],
            options.llm_filter_enabled,
            active_profile['selection'].get('apply_anti_sl', 'selon modèle'),
            active_profile['portfolio_volatility'].get('enabled', True), active_profile['regime'].get('enabled', True),
            options.q051_run_id,options.ml_live_predict_batch_id)
    if recovery:
        plan['recovery'] = {k:v for k,v in recovery.items() if k != 'resume_options'}
        LOGGER.info('Rattrapage explicite séance=%s ; comptes déjà terminés conservés=%s ; comptes restants=%s',
                    day, sorted(preserved), [opts.account_id for opts, _ in remaining_plans])
    outcome = Outcome(requested=sum(len(seq) for _, seq in remaining_plans), details=plan)
    if dry_run:
        LOGGER.info('US pipeline plan: %s', json.dumps(plan, default=str))
        return outcome
    directory = ROOT/'artifacts/operations/us_pipeline'/run_id
    directory.mkdir(parents=True, exist_ok=False)
    (directory/'plan.json').write_text(json.dumps(plan, indent=2, default=str), encoding='utf-8')
    def before_step(step, current_options, stop_event):
        if step.key=='risk_management' and current_options.q051_paper_enabled and current_options.llm_filter_enabled:
            from service.q051_paper.human_selection import wait_for_selection
            return wait_for_selection(current_options,stop_event)
        if step.key != 'execution' or current_options.execution_mode != 'paper':
            return None
        from service.forward_pit.watcher_startup import ensure_watcher
        result = ensure_watcher(engine, current_options, directory=directory, stop_event=stop_event)
        outcome.details.setdefault('watcher_before_execution_results', {})[current_options.account_id] = result
        if current_options.account_id == options.account_id:
            outcome.details['watcher_before_execution_result'] = result
        return result
    outcome.details.update(plan_path=str(directory/'plan.json'), account_workflows=[])
    for account_options, account_steps in remaining_plans:
        account = account_options.account_id
        outcome.details['active_account_id'] = account
        try:
            record = start_pipeline_workflow(account_options, db_config={'name': 'alpha_trade'},
                selected_step_keys=tuple(s.key for s in account_steps), before_step=before_step)
        except Exception as exc:
            outcome.failed = 1
            outcome.details['failed_account_id'] = account
            raise BatchRunError(f'US pipeline could not start account={account}: {exc}', outcome) from exc
        account_result = dict(account_id=account, workflow_run_id=record.run_id,
            selected_step_numbers=[int(s.num) for s in account_steps], status='running')
        outcome.details['account_workflows'].append(account_result)
        outcome.details['current_workflow_run_id'] = record.run_id
        if account == options.account_id:
            outcome.details['workflow_run_id'] = record.run_id
        LOGGER.info('US pipeline account=%s workflow=%s trade_date=%s steps=%s',
            account, record.run_id, day, account_result['selected_step_numbers'])
        previous, offset = None, outcome.persisted
        finalization_started = None
        while True:
            try:
                snapshot = poll_pipeline_run(record.run_id)
            except Exception as exc:
                outcome.failed = 1
                outcome.details['failed_account_id'] = account
                raise BatchRunError(f'US workflow monitoring failed account={account}: {exc}', outcome) from exc
            if snapshot is None:
                outcome.failed = 1
                outcome.details['failed_account_id'] = account
                raise BatchRunError(f'US workflow monitoring lost account={account}; no subsequent workflow launched', outcome)
            completed = int(snapshot.get('workflow_completed_steps') or 0)
            outcome.received = outcome.persisted = offset + completed
            progress = (completed, snapshot.get('workflow_current_step_label'))
            if progress != previous:
                LOGGER.info('US pipeline account=%s %d/%d step=%s; total=%d/%d',
                    account, completed, len(account_steps), progress[1], outcome.persisted, outcome.requested)
                previous = progress
            if snapshot.get('status') not in ('starting', 'running', 'scheduled'):
                if snapshot.get('workflow_finalizing', False):
                    if finalization_started is None:
                        finalization_started = time.monotonic()
                        LOGGER.info('US pipeline account=%s : attente de la libération du workflow=%s',
                                    account, record.run_id)
                    if time.monotonic()-finalization_started >= WORKFLOW_FINALIZATION_TIMEOUT_SECONDS:
                        outcome.failed = 1
                        outcome.details['failed_account_id'] = account
                        outcome.details['workflow_finalization_timeout'] = record.run_id
                        raise BatchRunError(f'US workflow finalization timed out account={account}; '
                            'no subsequent account launched', outcome)
                    time.sleep(.5)
                    continue
                account_result.update(status=snapshot.get('status'), completed_steps=completed,
                    summary=snapshot.get('run_summary') or {}, log=snapshot.get('combined_path'))
                outcome.details['workflow_status'] = snapshot.get('status')
                outcome.details['workflow_summary'] = account_result['summary']
                outcome.details['workflow_log'] = account_result['log']
                if snapshot.get('status') != 'completed' or completed != len(account_steps):
                    outcome.failed = 1
                    outcome.details['failed_account_id'] = account
                    failed_step = progress[1] or 'voir journal workflow'
                    children = snapshot.get('workflow_child_run_ids') or []
                    if children:
                        last_child = poll_pipeline_run(children[-1]) or {}
                        failed_step = last_child.get('step_label') or failed_step
                        outcome.details['failed_child_run_id'] = children[-1]
                        outcome.details['failed_child_returncode'] = last_child.get('returncode')
                    raise BatchRunError(f'US pipeline interrupted after {completed}/{len(account_steps)} steps ({failed_step}); '
                        f'account={account} status={snapshot.get("status")} workflow={record.run_id}', outcome)
                break
            time.sleep(.5)
    return outcome
