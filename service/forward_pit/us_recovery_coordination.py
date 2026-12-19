"""Unwired durable participant registry, not a recovery authorization.

Callers must cover every mutation and preserve uncertain participants before
this registry can contribute to a maintenance protocol.
"""
import re
import uuid

from sqlalchemy import text

_SCOPE = 'us_paper'


class CoordinationBusy(RuntimeError):
    pass


def _lock_scope(conn):
    return conn.execute(text('''SELECT maintenance_id, maintenance_invalidated, emergency_generation
        FROM us_recovery_coordination WHERE scope=:scope FOR UPDATE'''),
        {'scope': _SCOPE}).mappings().one()


def _token(value):
    if not isinstance(value, str) or not re.fullmatch(r'[0-9a-f]{32}', value):
        raise ValueError('Identifiant de coordination invalide.')
    return value


def register(engine, role):
    """Persist participation before work; crash never automatically clears it."""
    if not isinstance(role, str) or not re.fullmatch(r'[a-z_]{1,32}', role):
        raise ValueError('Role de coordination invalide.')
    participant_id = uuid.uuid4().hex
    with engine.begin() as conn:
        scope = _lock_scope(conn)
        if scope['maintenance_id'] is not None or scope['maintenance_invalidated']:
            raise CoordinationBusy('Maintenance en cours ou incertaine.')
        conn.execute(text('''INSERT INTO us_recovery_participants (participant_id,scope,role)
            VALUES (:participant,:scope,:role)'''),
            {'participant': participant_id, 'scope': _SCOPE, 'role': role})
    return participant_id


def register_emergency(engine):
    """Record an emergency and invalidate maintenance; never gates the emergency itself.

    This prototype is not wired to broker calls. If recording fails, a future
    caller must preserve protection and treat maintenance as unverifiable.
    """
    participant_id = uuid.uuid4().hex
    with engine.begin() as conn:
        _lock_scope(conn)
        conn.execute(text('''UPDATE us_recovery_coordination
            SET emergency_generation=emergency_generation+1,
                maintenance_invalidated=CASE WHEN maintenance_id IS NULL
                    THEN maintenance_invalidated ELSE TRUE END
            WHERE scope=:scope'''), {'scope': _SCOPE})
        conn.execute(text('''INSERT INTO us_recovery_participants (participant_id,scope,role)
            VALUES (:participant,:scope,'emergency')'''),
            {'participant': participant_id, 'scope': _SCOPE})
    return participant_id


def finish(engine, participant_id):
    """Remove a participant only after its complete activity is confirmed."""
    with engine.begin() as conn:
        _lock_scope(conn)
        result = conn.execute(text('''DELETE FROM us_recovery_participants
            WHERE scope=:scope AND participant_id=:participant'''),
            {'scope': _SCOPE, 'participant': _token(participant_id)})
        if result.rowcount != 1:
            raise ValueError('Participant absent ou deja termine.')


def begin_maintenance(engine):
    """Reserve an empty registry, without waiting for active participants."""
    maintenance_id = uuid.uuid4().hex
    with engine.begin() as conn:
        scope = _lock_scope(conn)
        if scope['maintenance_id'] is not None or scope['maintenance_invalidated']:
            raise CoordinationBusy('Maintenance en cours ou incertaine.')
        active = conn.execute(text('''SELECT COUNT(*) FROM us_recovery_participants
            WHERE scope=:scope'''), {'scope': _SCOPE}).scalar_one()
        if active:
            raise CoordinationBusy('Participants actifs ou non rapproches.')
        result = conn.execute(text('''UPDATE us_recovery_coordination SET maintenance_id=:owner
            WHERE scope=:scope AND maintenance_id IS NULL'''),
            {'owner': maintenance_id, 'scope': _SCOPE})
        if result.rowcount != 1:
            raise CoordinationBusy('Etat de coordination modifie.')
    return maintenance_id


def end_maintenance(engine, maintenance_id):
    """Release only an explicitly identified, confirmed maintenance."""
    with engine.begin() as conn:
        scope = _lock_scope(conn)
        if scope['maintenance_id'] != _token(maintenance_id):
            raise ValueError('Maintenance absente ou differente.')
        if scope['maintenance_invalidated']:
            raise CoordinationBusy('Maintenance invalidee par une urgence ; rapprochement requis.')
        result = conn.execute(text('''UPDATE us_recovery_coordination SET maintenance_id=NULL
            WHERE scope=:scope AND maintenance_id=:owner'''),
            {'scope': _SCOPE, 'owner': maintenance_id})
        if result.rowcount != 1:
            raise ValueError('Maintenance modifiee.')
