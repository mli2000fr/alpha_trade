"""Qualify explicit US recovery from the archived plan and terminal receipts."""

import json
import re
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

from sqlalchemy import text

from common.market_calendar import get_market_calendar

ROOT = Path(__file__).resolve().parents[2]
SUCCESS = frozenset({'COMPLETED', 'COMPLETED_WITH_WARNINGS'})
PLAN_FIELDS = ('trade_date', 'account_id', 'execution_mode', 'strategy_profile', 'options', 'steps',
               'selected_step_numbers', 'steps_configuration_source', 'other_paper_accounts',
               'additional_account_workflows', 'run_other_paper_accounts', 'horizon_exit_queue_enabled')
SELECTION_IDS = ('q051_run_id', 'llm_filter_run_id', 'options_filter_run_id')
_LEGACY_CALENDAR_ERROR = 'Calendrier fiable absent pour US_EQ/NYSE; fallback weekday-only interdit'


def recovery_session(now, *, calendar=None):
    if now.tzinfo is None:
        raise ValueError('Aware recovery timestamp required')
    today = now.astimezone(ZoneInfo('Europe/Paris')).date()
    calendar = calendar or get_market_calendar('US_EQ', allow_us_weekday_fallback=False)
    sessions = [s for s in calendar.sessions(today-timedelta(days=21), today) if s.is_open]
    current = [s for s in sessions if s.session_date == today]
    if current:
        if len(current) != 1 or current[0].open_at_utc is None:
            raise ValueError('Ambiguous US opening')
        if now >= current[0].open_at_utc:
            return None
    elif today.weekday() < 5:
        return None
    closed = [s for s in sessions if s.session_date < today and s.close_at_utc <= now]
    if not closed:
        raise ValueError('Previous closed US session unavailable')
    return max(closed, key=lambda s: s.session_date).session_date


def _identifier(value):
    if not isinstance(value, str) or not re.fullmatch(r'[A-Za-z0-9_-]+', value):
        raise ValueError('Invalid archived run identity')
    return value


def _record(root, run_id, *, workflow=False):
    run_id = _identifier(run_id)
    base = root/'artifacts/ihm_pipeline_runs'
    paths = [base/'pipeline_workflow'/run_id/'record.json'] if workflow else list(base.glob(f'*/{run_id}/record.json'))
    if len(paths) != 1:
        raise ValueError('Workflow receipt unavailable or ambiguous')
    record = json.loads(paths[0].read_text(encoding='utf-8'))
    if record.get('run_id') != run_id:
        raise ValueError('Workflow receipt identity mismatch')
    return record


def _plan(root, row, details):
    path = root/'artifacts/operations/us_pipeline'/_identifier(row['run_id'])/'plan.json'
    plan = json.loads(path.read_text(encoding='utf-8'))
    if any(plan[key] != details[key] for key in PLAN_FIELDS) or plan.get('recovery') != details.get('recovery'):
        raise ValueError('Plan archive different du recu SQL.')
    options = plan['options']
    if any(options[key] != plan[key] for key in ('trade_date', 'account_id', 'execution_mode')):
        raise ValueError('Options du plan incoherentes.')
    if (plan['execution_mode'] not in {'paper', 'simulate'}
            or options.get('q051_paper_enabled') and options['execution_mode'] != 'paper'
            or type(plan['run_other_paper_accounts']) is not bool
            or type(plan['horizon_exit_queue_enabled']) is not bool):
        raise ValueError('Mode du plan archive interdit.')
    return plan


def account_steps(plan):
    from service.forward_pit.us_pipeline import selected_steps
    accounts = [plan['account_id'], *plan['other_paper_accounts']]
    if (any(not isinstance(account, str) or not account for account in accounts)
            or len(set(accounts)) != len(accounts)
            or (len(accounts) > 1 and (plan['execution_mode'] != 'paper' or not plan['run_other_paper_accounts']))):
        raise ValueError('Liste des comptes archivee invalide.')
    groups = [plan, *plan['additional_account_workflows']]
    if accounts != [group['account_id'] for group in groups]:
        raise ValueError('Ordre des comptes archive incoherent.')
    result = {}
    for index, group in enumerate(groups):
        numbers = group['selected_step_numbers']
        definitions = selected_steps(numbers)
        if index and numbers != [11, 12]:
            raise ValueError('Etapes secondaires archivees invalides.')
        if ([(s.num, s.key) for s in definitions] != [(str(s['number']), s['key']) for s in group['steps']]
                or any(not isinstance(s['command'], list) or not s['command']
                       or not all(isinstance(arg, str) for arg in s['command']) for s in group['steps'])):
            raise ValueError('Etapes archivees incompatibles.')
        result[accounts[index]] = [dict(step, number=int(step['number'])) for step in group['steps']]
    return result


def _check_attempt(root, row, details, groups, offsets, seen_workflows):
    """Advance only the prefix confirmed by both the parent and child receipts."""
    remaining = [(account, steps[offsets[account]:]) for account, steps in groups.items()
                 if offsets[account] < len(steps)]
    if row['requested_count'] != sum(len(steps) for _, steps in remaining):
        raise ValueError('Compteur des etapes planifiees incompatible.')
    workflows = details['account_workflows']
    if not workflows or len(workflows) > len(remaining):
        raise ValueError('Recu du workflow absent : lancement non verifiable.')
    total = 0
    for index, (workflow, (account, steps)) in enumerate(zip(workflows, remaining, strict=False)):
        workflow_id = workflow['workflow_run_id']
        if workflow_id in seen_workflows:
            raise ValueError('Reçu workflow partagé entre plusieurs tentatives.')
        seen_workflows.add(workflow_id)
        keys = [step['key'] for step in steps]
        parent = _record(root, workflow_id, workflow=True)
        if (workflow['account_id'] != account or parent['account_id'] != account
                or workflow['status'] != parent['status'] or parent['command'] != keys
                or workflow['selected_step_numbers'] != [s['number'] for s in steps]
                or parent['workflow_total_steps'] != len(steps) or not parent.get('finished_at')):
            raise ValueError('Recu du workflow incompatible avec le plan.')
        count = parent['workflow_completed_steps']
        children = parent['workflow_child_run_ids']
        done = parent['status'] == 'completed'
        if (type(count) is not int or not 0 <= count <= len(steps) or workflow['completed_steps'] != count
                or len(children) not in (count, count + 1) or len(set(children)) != len(children)
                or count == len(steps) and (not done or len(children) != count or parent['returncode'] != 0)
                or count < len(steps) and (parent['status'] != 'failed' or type(parent['returncode']) is not int
                                           or parent['returncode'] == 0
                                           or index != len(workflows) - 1)):
            raise ValueError('Progression du workflow incoherente ou non terminee.')
        failed_child_id = children[-1] if len(children) == count + 1 else None
        for pos, child_id in enumerate(children):
            child = _record(root, child_id)
            step = steps[pos]
            if (child['parent_run_id'] != workflow_id or child['account_id'] != account
                    or child['step_key'] != step['key'] or not child.get('finished_at')
                    or (pos < count and (child['status'], child['returncode']) != ('completed', 0))
                    or (pos == count and (child['status'] != 'failed' or child['returncode'] != parent['returncode']))):
                raise ValueError('Recu enfant incompatible ou non termine.')
            if step['number'] >= 10 and child['command'] != step['command']:
                raise ValueError('Commande de prédiction ou de compte différente du plan archivé.')
        current = keys[len(children) - 1] if children else None
        if parent['workflow_current_step_key'] is None:
            # Finalization clears the cursor even if starting the next child
            # failed before its ID was recorded. Only terminal receipts prove it.
            if (parent.get('workflow_current_child_run_id') is not None
                    or not done and not failed_child_id):
                raise ValueError('Démarrage sans reçu enfant : tentative non vérifiable.')
        elif parent['workflow_current_step_key'] != current:
            raise ValueError('Démarrage sans reçu enfant : tentative non vérifiable.')
        if failed_child_id and (
                details.get('failed_child_run_id', failed_child_id) != failed_child_id
                or details.get('failed_child_returncode', parent['returncode']) != parent['returncode']):
            raise ValueError('Échec enfant différent du reçu SQL.')
        if not done and len(children) > count and steps[count]['number'] >= 11:
            raise ValueError(f'{account} : etape {steps[count]["number"]} deja tentee ; reconciliation requise.')
        offsets[account] += count
        total += count
    if (row['persisted_count'] != total
            or (len(workflows) < len(remaining) and workflows[-1]['status'] == 'completed')
            or (workflows[-1]['status'] != 'completed' and details.get('failed_account_id') != workflows[-1]['account_id'])):
        raise ValueError('Progression batch incompatible ou lancement non verifiable.')


def _resume(root, relevant):
    plan, groups, offsets, previous = None, {}, {}, None
    seen_workflows = set()
    for row, details in reversed(relevant):
        candidate = _plan(root, row, details)
        candidate_groups = account_steps(candidate)
        if candidate.get('recovery'):
            recovery = candidate['recovery']
            if (not plan or recovery.get('previous_run_id') != previous
                    or recovery.get('resume_offsets') != offsets
                    or any(candidate[key] != plan[key] for key in PLAN_FIELDS
                           if key not in {'options', 'steps', 'additional_account_workflows'})):
                raise ValueError('Chaine de rattrapage incoherente.')
            prediction_done = any(s['number'] == 10 for s in groups[plan['account_id']][:offsets[plan['account_id']]])
            mutable = () if prediction_done else SELECTION_IDS
            if ({k: v for k, v in candidate['options'].items() if k not in mutable}
                    != {k: v for k, v in plan['options'].items() if k not in mutable}):
                raise ValueError('Options modifiees dans la chaine de rattrapage.')
        else:
            if any(any(s['number'] >= 11 for s in groups[a][:offset]) for a, offset in offsets.items()):
                raise ValueError('Nouvelle tentative sans lien avec une mutation deja validee.')
            offsets = dict.fromkeys(candidate_groups, 0)
        groups, plan, previous = candidate_groups, candidate, row['run_id']
        _check_attempt(root, row, details, groups, offsets, seen_workflows)
    return plan, offsets, previous


def _failed_before_session_plan(root, row, details):
    # A calendar refusal before execute_pipeline returns is persisted with
    # Outcome(failed=1), no step counters and no plan directory. The directory
    # is created before launching any workflow or final horizon exits.
    if (row['error_message'] != _LEGACY_CALENDAR_ERROR or not row['finished_at']
            or not row['details_json'] or details not in ({}, {'warnings': []})
            or row['failed_count'] != 1
            or any(row[key] != 0 for key in ('requested_count', 'received_count', 'persisted_count',
                                             'empty_count', 'warning_count'))):
        return False
    try:
        (root/'artifacts/operations/us_pipeline'/_identifier(row['run_id'])).lstat()
    except FileNotFoundError:
        return True
    except (OSError, ValueError):
        return False
    return False


def recovery_state(engine, *, now=None, calendar=None, root=None, exclude_run_id=None):
    now = now or datetime.now(UTC)
    target = recovery_session(now, calendar=calendar)
    state = dict(visible=False, eligible=False, trade_date=str(target) if target else None,
                 completed_accounts=[], source_run_ids=[], resume_options=None)
    if target is None:
        return state
    if engine is None or engine.url.database != 'alpha_trade':
        raise ValueError('Recovery requires the US alpha_trade database')
    root = Path(root) if root is not None else ROOT
    with engine.connect() as conn:
        rows = conn.execute(text('''SELECT run_id, status, finished_at, requested_count,
            received_count, persisted_count, empty_count, failed_count, warning_count, error_message, details_json
            FROM pit_collection_runs
            WHERE batch_name='us_pipeline' AND started_at>=:since
            ORDER BY started_at DESC, run_id DESC'''),
            {'since': datetime.combine(target-timedelta(days=1), datetime.min.time())}).mappings().all()
    relevant, active = [], False
    for row in rows:
        if row['run_id'] == exclude_run_id:
            continue
        if row['status'] == 'RUNNING':
            active = True
        try:
            details = json.loads(row['details_json'] or '{}')
            if not isinstance(details, dict):
                raise ValueError('Invalid details')
        except ValueError:
            return dict(state, visible=True, reason='Historique US illisible.')
        if not details.get('trade_date') and row['status'] == 'FAILED':
            if _failed_before_session_plan(root, row, details):
                continue
            return dict(state, visible=True, reason='Tentative US en echec sans seance verifiable.')
        if details.get('skip_reason') or row['status'] in {'SKIPPED', 'DRY_RUN'}:
            continue
        if details.get('trade_date') != str(target):
            continue
        if (row['status'] in SUCCESS and row['finished_at'] and (row['requested_count'] or 0) > 0
                and row['persisted_count'] == row['requested_count'] and not row['failed_count']):
            return state
        relevant.append((row, details))
    state['visible'] = True
    if active:
        return dict(state, reason='Un batch US est encore en cours ; aucun rattrapage concurrent.')
    if not relevant:
        return dict(state, reason='Aucun plan archive pour la seance ; reprise automatique indisponible.')
    try:
        if any(not row['finished_at'] for row, _ in relevant):
            raise ValueError('Tentative sans recu de fin.')
        plan, offsets, previous = _resume(root, relevant)
        completed = [account for account, steps in account_steps(plan).items() if offsets[account] == len(steps)]
        if len(completed) == len(offsets):
            raise ValueError('Toutes les etapes sont validees ; verifier la phase finale separement.')
    except (ValueError, OSError, KeyError, TypeError, AttributeError, IndexError) as exc:
        return dict(state, reason=str(exc))
    state.update(eligible=True, completed_accounts=completed, resume_options=plan['options'], plan=plan,
                 source_run_ids=[row['run_id'] for row, _ in relevant], previous_run_id=previous,
                 resume_offsets=offsets)
    return state


def require_recovery(engine, requested, *, now=None, root=None, exclude_run_id=None):
    if type(requested) is not str or date.fromisoformat(requested).isoformat() != requested:
        raise ValueError('Recovery date must be YYYY-MM-DD')
    state = recovery_state(engine, now=now, root=root, exclude_run_id=exclude_run_id)
    if not state['eligible'] or state['trade_date'] != requested:
        raise ValueError(state.get('reason') or 'Rattrapage indisponible : séance déjà finalisée, date incorrecte ou marché ouvert.')
    return state
