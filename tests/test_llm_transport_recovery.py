"""Offline recovery: retry only proven pre-send failures, preserve partial answers."""
from copy import deepcopy
from dataclasses import replace
from types import SimpleNamespace
import json
import socket

import pytest
import requests
from urllib3.exceptions import MaxRetryError, NameResolutionError, NewConnectionError, ProtocolError

from service.llm_directional import openai_client as transport, runner
from service.llm_directional.config import FilterConfig
from service.llm_directional.repository import Repository
from tests.test_llm_fresh_evidence import engine, ctx, NOW
from tests.test_llm_trend_evidence import CONFIG, answer


def connection_error(reason):
    return requests.ConnectionError(MaxRetryError(None, '/secret-url', reason))


def client(monkeypatch, outcomes):
    monkeypatch.setenv('OPENAI_API_KEY', 'SECRET-KEY')
    calls, sleeps = [], []
    def post(*args, **kwargs):
        calls.append(kwargs)
        result = outcomes[min(len(calls) - 1, len(outcomes) - 1)]
        if isinstance(result, BaseException):
            raise result
        return result
    monkeypatch.setattr(transport.time, 'sleep', sleeps.append)
    return transport.ResponsesClient(FilterConfig(), SimpleNamespace(post=post)), calls, sleeps


OK = SimpleNamespace(status_code=200, json=lambda: {'status': 'completed'})


@pytest.mark.parametrize('error', [
    requests.ConnectTimeout('SECRET-KEY'),
    connection_error(NewConnectionError(None, 'SECRET-KEY')),
    connection_error(NameResolutionError('secret-host', None, socket.gaierror())),
])
def test_pre_send_failure_recovers_without_changing_request(monkeypatch, error, caplog):
    api, calls, sleeps = client(monkeypatch, [error, error, OK])
    assert api({}) == {'status': 'completed'}
    assert len(calls) == 3 and sleeps == [1, 2]
    assert all(call == calls[0] for call in calls)
    assert calls[0]['allow_redirects'] is False
    assert 'SECRET-KEY' not in caplog.text and 'secret-host' not in caplog.text


def test_pre_send_attempts_are_bounded_and_redacted(monkeypatch):
    api, calls, sleeps = client(monkeypatch, [requests.ConnectTimeout('SECRET-KEY')])
    with pytest.raises(transport.ProviderTransportError) as caught:
        api({})
    assert len(calls) == 3 and sleeps == [1, 2]
    assert caught.value.safe_to_retry and caught.value.attempts == 3
    assert 'SECRET-KEY' not in str(caught.value)


def test_read_timeout_after_reconnection_stops_immediately(monkeypatch):
    api, calls, sleeps = client(monkeypatch, [
        requests.ConnectTimeout(), requests.ReadTimeout(), OK])
    with pytest.raises(transport.ProviderTransportError) as caught:
        api({})
    assert len(calls) == 2 and sleeps == [1]
    assert caught.value.failure == 'READ_TIMEOUT' and not caught.value.safe_to_retry


@pytest.mark.parametrize('error', [
    requests.ConnectionError('SECRET-KEY'),
    requests.ConnectionError(ProtocolError('SECRET-KEY', ConnectionResetError())),
    requests.ReadTimeout('SECRET-KEY'), requests.Timeout('SECRET-KEY'),
    requests.exceptions.SSLError('SECRET-KEY'), requests.exceptions.ProxyError('SECRET-KEY'),
])
def test_uncertain_or_tls_failure_never_repeats_paid_post(monkeypatch, error):
    # An old chained connect error must not turn a later read failure into retry.
    error.__context__ = NewConnectionError(None, 'SECRET-KEY')
    api, calls, sleeps = client(monkeypatch, [error, OK])
    with pytest.raises(transport.ProviderTransportError) as caught:
        api({})
    assert len(calls) == 1 and not sleeps
    assert not caught.value.safe_to_retry
    assert 'SECRET-KEY' not in str(caught.value)


@pytest.mark.parametrize('status', [401, 429, 500, 503])
def test_http_response_is_not_a_pre_send_failure(monkeypatch, status):
    response = SimpleNamespace(status_code=status, headers={}, text='SECRET-KEY')
    api, calls, sleeps = client(monkeypatch, [response, OK])
    with pytest.raises(transport.ProviderHTTPError) as caught:
        api({})
    assert caught.value.status_code == status and len(calls) == 1 and not sleeps
    assert 'SECRET-KEY' not in str(caught.value)


@pytest.mark.parametrize('kind', ['transport', 'invalid', 'call'])
def test_failure_summary_distinguishes_unreceived_and_invalid_and_keeps_valid(engine, monkeypatch, kind):
    monkeypatch.setattr(runner, 'validate_analysis_window', lambda *a, **k: None)
    monkeypatch.setattr(runner, 'utcnow', lambda: NOW)
    cfg = replace(CONFIG, enabled=True, oracle_top_n=2, max_selected=2)
    first = ctx(engine, cfg)
    second = deepcopy(first)
    second.update(symbol='DEF', oracle_rank=2, oracle_score=.7)
    def call(request):
        context = json.loads(request['input'])
        if context['symbol'] == first['symbol']:
            return answer(context)
        if kind == 'transport':
            raise transport.ProviderTransportError('OpenAI', 'CONNECTION_ERROR', 1, False)
        if kind == 'call':
            raise transport.ProviderHTTPError('OpenAI HTTP 503', 503)
        return {'invalid': True}
    expected = {
        'transport': '1 erreurs réseau; 0 échecs avant réponse; 0 réponses invalides',
        'invalid': '0 erreurs réseau; 0 échecs avant réponse; 1 réponses invalides',
        'call': '0 erreurs réseau; 1 échecs avant réponse; 0 réponses invalides',
    }[kind]
    with pytest.raises(RuntimeError, match=expected):
        runner.analyze(engine=engine, batch_id='oracle', trade_date=NOW.date(),
            symbol_source='universe', run_id='network-test', config=cfg,
            inputs=[first, second], client=call, check_account=False)
    run, rows = Repository(engine).get('network-test')
    assert run['status'] == 'FAILED' and json.loads(run['selected_json']) == []
    assert [row['status'] for row in rows] == ['VALID', 'FAILED']
    assert rows[0]['response_json'] is not None
    assert (rows[1]['response_json'] is not None) == (kind == 'invalid')
    assert 'RuntimeError: RuntimeError:' not in run['error_message']
