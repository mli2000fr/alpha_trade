"""Lightweight reader shared by the PAPER pilot and its read-only dashboard."""
import hashlib
import json


def fingerprint(data):
    return hashlib.sha256(json.dumps(data, sort_keys=True, allow_nan=False).encode()).hexdigest()


def read_record(path):
    record = json.loads(path.read_bytes())
    if (record['sha256'] != fingerprint(record['data']) or path.stem != record['data']['day']
            or record['data']['version'] != 1):
        raise ValueError(f'Journal du pilote incohérent pour {path.name}')
    return record
