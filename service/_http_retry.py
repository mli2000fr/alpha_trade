"""Politique de retry HTTP unifiée pour les clients du module ``service``.

Phase 1 du refactor (`prompt/refactor/plan.md`).

Centralise :
- Le backoff exponentiel (avec plafond et jitter optionnel).
- Un *circuit breaker* simple en mémoire processus (par hôte).
- La distinction entre erreurs réseau / 5xx (retry) et 4xx (non-retry sauf 408/429).

Tous les nouveaux appels HTTP des clients (Alpaca, Finnhub, news...) doivent
utiliser :func:`request_with_retry` au lieu de réimplémenter une boucle.
"""
from __future__ import annotations

import logging
import random
import re
import time
from dataclasses import dataclass, field
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from threading import Lock
from typing import Any, Callable, cast
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

import requests

LOGGER = logging.getLogger(__name__)
SENSITIVE_QUERY_KEYS = frozenset({"api_token", "token", "api_key", "apikey", "key", "secret"})

#: Codes HTTP transients qui méritent un retry.
RETRYABLE_HTTP_STATUS: frozenset[int] = frozenset({408, 425, 429, 500, 502, 503, 504})


@dataclass(frozen=True)
class RetryPolicy:
    """Paramétrage d'une boucle de retry exponentiel."""

    max_attempts: int = 5
    base_delay_seconds: float = 0.5
    max_delay_seconds: float = 30.0
    jitter: bool = True
    timeout_seconds: float = 10.0


@dataclass
class _CircuitState:
    consecutive_failures: int = 0
    open_until: float = 0.0


@dataclass
class CircuitBreaker:
    """Circuit breaker minimal *par hôte*.

    Ouvre après ``failure_threshold`` échecs consécutifs ; reste ouvert
    pendant ``open_seconds`` (les appels lèvent immédiatement
    :class:`CircuitOpenError`).
    """

    failure_threshold: int = 6
    open_seconds: float = 60.0
    _states: dict[str, _CircuitState] = field(default_factory=dict)
    _lock: Lock = field(default_factory=Lock)

    def _state(self, host: str) -> _CircuitState:
        with self._lock:
            return self._states.setdefault(host, _CircuitState())

    def check(self, host: str) -> None:
        state = self._state(host)
        now = time.monotonic()
        if state.open_until and now < state.open_until:
            remaining = max(0.0, state.open_until - now)
            raise CircuitOpenError(
                f"Circuit ouvert pour '{host}' (reste ~{_format_remaining_duration(remaining)})",
                retry_after_seconds=remaining,
            )

    def record_success(self, host: str) -> None:
        state = self._state(host)
        state.consecutive_failures = 0
        state.open_until = 0.0

    def record_failure(self, host: str) -> None:
        state = self._state(host)
        state.consecutive_failures += 1
        if state.consecutive_failures >= self.failure_threshold:
            state.open_until = time.monotonic() + self.open_seconds
            LOGGER.warning(
                "Circuit breaker OPEN pour host=%s (%s échecs consécutifs, %ss)",
                host,
                state.consecutive_failures,
                self.open_seconds,
            )


class CircuitOpenError(RuntimeError):
    """Levée quand le circuit breaker refuse un appel."""

    def __init__(self, message, *, retry_after_seconds=None):
        super().__init__(message)
        self.retry_after_seconds = retry_after_seconds


# Singleton par défaut, partagé par tous les clients qui n'en fournissent pas.
DEFAULT_CIRCUIT_BREAKER = CircuitBreaker()


def _backoff_delay(policy: RetryPolicy, attempt: int) -> float:
    base = policy.base_delay_seconds * (2 ** max(attempt - 1, 0))
    delay = min(base, policy.max_delay_seconds)
    if policy.jitter:
        delay *= 0.5 + random.random()  # [0.5x, 1.5x]
    return min(delay, policy.max_delay_seconds)


def _format_remaining_duration(seconds: float) -> str:
    total_seconds = max(0, int(round(seconds)))
    minutes, secs = divmod(total_seconds, 60)
    hours, minutes = divmod(minutes, 60)
    parts: list[str] = []
    if hours:
        parts.append(f"{hours}h")
    if minutes or hours:
        parts.append(f"{minutes}m")
    parts.append(f"{secs}s")
    return " ".join(parts)


def _parse_retry_after_seconds(response: requests.Response | None) -> float | None:
    if response is None:
        return None
    headers = getattr(response, "headers", None) or {}
    raw_value = headers.get("Retry-After")
    if raw_value is None:
        return None

    cleaned = str(raw_value).strip()
    if not cleaned:
        return None
    try:
        return max(0.0, float(cleaned))
    except ValueError:
        pass

    try:
        retry_at = parsedate_to_datetime(cleaned)
    except (TypeError, ValueError, IndexError, OverflowError):
        return None
    if retry_at.tzinfo is None:
        retry_at = retry_at.replace(tzinfo=timezone.utc)
    delta = (retry_at.astimezone(timezone.utc) - datetime.now(timezone.utc)).total_seconds()
    return max(0.0, delta)


def _retry_delay_for_exception(policy: RetryPolicy, attempt: int, exc: Exception | None) -> float:
    delay = _backoff_delay(policy, attempt)
    response = getattr(exc, "response", None)
    retry_after = _parse_retry_after_seconds(response)
    if retry_after is None:
        return delay
    return min(max(delay, retry_after), policy.max_delay_seconds)


def _perform_request(
    session: requests.Session,
    method: str,
    url: str,
    request_kwargs: dict[str, Any],
) -> requests.Response:
    return cast(requests.Response, session.request(method, url, **request_kwargs))


def _ensure_response(response: Any) -> requests.Response:
    return cast(requests.Response, response)


def request_with_retry(
    session: requests.Session,
    method: str,
    url: str,
    *,
    policy: RetryPolicy | None = None,
    breaker: CircuitBreaker | None = DEFAULT_CIRCUIT_BREAKER,
    retry_response: Callable[[requests.Response], bool] | None = None,
    before_attempt: Callable[[], None] | None = None,
    **request_kwargs: Any,
) -> requests.Response:
    """Effectue une requête HTTP avec retry exponentiel + circuit breaker.

    - 4xx (hors :data:`RETRYABLE_HTTP_STATUS`) : pas de retry, l'exception
      ``HTTPError`` est levée immédiatement.
    - 5xx, timeouts, erreurs réseau : retry selon ``policy``.
    - Le circuit breaker est interrogé *avant* chaque tentative et alimenté
      par les succès / échecs.
    - ``retry_response`` qualifie une erreur fournisseur particulière (ex. le
      HTTP 400 Quota Violation de Tradier), sans rendre tous les 400 retryables.
    """
    pol = policy or RetryPolicy()
    request_kwargs.setdefault("timeout", pol.timeout_seconds)
    host = _extract_host(url)

    last_exc: Exception | None = None
    for attempt in range(1, pol.max_attempts + 1):
        if breaker is not None:
            breaker.check(host)
        if before_attempt is not None:
            before_attempt()
        try:
            response: requests.Response = _ensure_response(_perform_request(session, method, url, request_kwargs))
            if response.status_code in RETRYABLE_HTTP_STATUS or (retry_response is not None and retry_response(response)):
                raise _RetryableHttpError(response)
            response.raise_for_status()
            if breaker is not None:
                breaker.record_success(host)
            return response
        except (requests.exceptions.Timeout, requests.exceptions.ConnectionError) as exc:
            last_exc = exc
        except _RetryableHttpError as exc:
            last_exc = exc.as_http_error()
        except requests.exceptions.HTTPError:
            # 4xx non transient : pas de retry.
            if breaker is not None:
                breaker.record_failure(host)
            raise

        if breaker is not None:
            breaker.record_failure(host)
        if attempt >= pol.max_attempts:
            break
        delay = _retry_delay_for_exception(pol, attempt, last_exc)
        LOGGER.warning(
            "HTTP retry | host=%s attempt=%d/%d sleep=%.2fs cause=%s",
            host, attempt, pol.max_attempts, delay, _redact_sensitive_text(str(last_exc)),
        )
        time.sleep(delay)

    assert last_exc is not None  # pragma: no cover
    raise last_exc


def _extract_host(url: str) -> str:
    try:
        from urllib.parse import urlparse
        return urlparse(url).netloc or url
    except Exception:  # pragma: no cover
        return url


def _redact_sensitive_text(text: str) -> str:
    cleaned = re.sub(
        r"(?i)([?&](?:api_token|token|api_key|apikey|key|secret)=)[^&\s)]+",
        r"\1***",
        str(text),
    )
    try:
        start = cleaned.find("http://")
        if start < 0:
            start = cleaned.find("https://")
        if start < 0:
            return cleaned
        end = cleaned.find(" ", start)
        url = cleaned[start:] if end < 0 else cleaned[start:end]
        parts = urlsplit(url)
        query_pairs = parse_qsl(parts.query, keep_blank_values=True)
        if not query_pairs:
            return cleaned
        redacted_pairs = [
            (k, "***" if k.lower() in SENSITIVE_QUERY_KEYS else v)
            for k, v in query_pairs
        ]
        redacted_url = urlunsplit((parts.scheme, parts.netloc, parts.path, urlencode(redacted_pairs), parts.fragment))
        return cleaned.replace(url, redacted_url)
    except Exception:  # pragma: no cover
        return cleaned


class _RetryableHttpError(Exception):
    def __init__(self, response: requests.Response) -> None:
        super().__init__(f"HTTP {response.status_code}")
        self.response = response

    def as_http_error(self) -> requests.exceptions.HTTPError:
        try:
            self.response.raise_for_status()
        except requests.exceptions.HTTPError as err:
            return err
        return requests.exceptions.HTTPError(  # pragma: no cover
            f"HTTP {self.response.status_code}", response=self.response
        )


__all__ = [
    "CircuitBreaker",
    "CircuitOpenError",
    "DEFAULT_CIRCUIT_BREAKER",
    "RetryPolicy",
    "RETRYABLE_HTTP_STATUS",
    "request_with_retry",
]

