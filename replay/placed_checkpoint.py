"""The bounded PORT_ONLY checkpoint for one placed person's committed progress.

The guardian route needs exactly one thing persisted: the committed overrides a
closed conversation left behind (plus the identity that makes those bytes mean
something). Everything transient is rebuilt by a reader:

* no `view`/presentation caches/`LastAnswer`/`LastPhrase`/delivery ids/process
  ids/timing are persisted — a fresh process creates its own;
* only a CLOSED boundary may be saved (an active page has nothing stable to
  store and is refused instead of being partially written).

Reused conventions come from `replay/kotar_checkpoint.py`: strict unique-key
UTF-8 JSON, bounded size, strict field/type/range decoding, resource
fingerprints and an atomic replace on write. This file is a small, separate
profile because the Kotar schema represents a Hero/inventory/quest session that a
placed page does not have.
"""
from __future__ import annotations

import hashlib
import json
import os
import tempfile

SCHEMA = 1
PROFILE = 'calculated-placed-guardian-closed-progress-v1'
MAX_CHECKPOINT_BYTES = 262_144


class PlacedCheckpointError(ValueError):
    """The checkpoint is not a supported placed-progress document."""


def _fail_constant(value):
    raise PlacedCheckpointError('non-finite JSON constant %s' % value)


def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise PlacedCheckpointError('duplicate JSON key %r' % key)
        result[key] = value
    return result


def _json_loads(payload):
    if not isinstance(payload, bytes) or not payload:
        raise PlacedCheckpointError('checkpoint payload is empty')
    if len(payload) > MAX_CHECKPOINT_BYTES:
        raise PlacedCheckpointError('checkpoint size is outside the supported limit')
    try:
        text = payload.decode('utf-8', errors='strict')
        return json.loads(text, object_pairs_hook=_unique_object,
                          parse_constant=_fail_constant)
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise PlacedCheckpointError('checkpoint is not complete UTF-8 JSON') from error


def _keys(value, expected, context):
    if not isinstance(value, dict) or set(value) != set(expected):
        raise PlacedCheckpointError(
            '%s has missing or unsupported fields' % context)


def resource_fingerprints(resource_blobs):
    if not isinstance(resource_blobs, dict) or not resource_blobs:
        raise PlacedCheckpointError('checkpoint resource identity must be non-empty')
    result = {}
    for name, payload in resource_blobs.items():
        if (not isinstance(name, str) or not name or '\x00' in name
                or not isinstance(payload, bytes)):
            raise PlacedCheckpointError('invalid checkpoint resource identity entry')
        result[name] = hashlib.sha256(payload).hexdigest()
    return dict(sorted(result.items()))


def encode_checkpoint(identity, committed, resource_blobs):
    """Serialize one closed-boundary progress document.

    `identity` carries the level/target/area/seed; `committed` is the closed
    page's carried overrides. Everything else is reconstructible and is not
    written.
    """
    _keys(identity, ('level', 'target', 'area_key', 'seed'), 'identity')
    if (not isinstance(identity['level'], str) or not identity['level']
            or not isinstance(identity['target'], (list, tuple))
            or len(identity['target']) != 2
            or not all(isinstance(v, int) and v >= 0 for v in identity['target'])
            or not isinstance(identity['area_key'], str) or not identity['area_key']
            or not isinstance(identity['seed'], int) or identity['seed'] < 0):
        raise PlacedCheckpointError('identity values are unsupported')
    if not isinstance(committed, dict):
        raise PlacedCheckpointError('committed overrides must be an object')
    clean = {}
    for name, value in committed.items():
        if not isinstance(name, str) or not name or '\x00' in name:
            raise PlacedCheckpointError('committed override name is invalid')
        if not isinstance(value, (int, float)) or isinstance(value, bool):
            raise PlacedCheckpointError(
                'committed override %r is not a number' % name)
        clean[name] = float(value)
    document = {
        'schema': SCHEMA,
        'profile': PROFILE,
        'boundary': 'closed',
        'identity': {'level': identity['level'],
                     'target': [int(identity['target'][0]),
                                int(identity['target'][1])],
                     'area_key': identity['area_key'],
                     'seed': int(identity['seed'])},
        'committed': clean,
        'resource_sha256': resource_fingerprints(resource_blobs),
    }
    return json.dumps(document, sort_keys=True,
                      ensure_ascii=False).encode('utf-8')


def decode_checkpoint(payload, expected_identity, resource_blobs):
    """Decode and validate; raises `PlacedCheckpointError` on ANY divergence."""
    document = _json_loads(payload)
    _keys(document, ('schema', 'profile', 'boundary', 'identity',
                     'committed', 'resource_sha256'), 'checkpoint')
    if document['schema'] != SCHEMA:
        raise PlacedCheckpointError('checkpoint schema %r is not supported'
                                    % document['schema'])
    if document['profile'] != PROFILE:
        raise PlacedCheckpointError('checkpoint profile %r is not supported'
                                    % document['profile'])
    if document['boundary'] != 'closed':
        raise PlacedCheckpointError('checkpoint boundary %r is not supported'
                                    % document['boundary'])
    identity = document['identity']
    _keys(identity, ('level', 'target', 'area_key', 'seed'), 'identity')
    expected = {'level': expected_identity['level'],
                'target': [int(expected_identity['target'][0]),
                           int(expected_identity['target'][1])],
                'area_key': expected_identity['area_key'],
                'seed': int(expected_identity['seed'])}
    if identity != expected:
        raise PlacedCheckpointError(
            'checkpoint identity %r does not match this target %r'
            % (identity, expected))
    if document['resource_sha256'] != resource_fingerprints(resource_blobs):
        raise PlacedCheckpointError(
            'checkpoint resource identity does not match the configured sources')
    committed = document['committed']
    if not isinstance(committed, dict):
        raise PlacedCheckpointError('committed overrides must be an object')
    for name, value in committed.items():
        if not isinstance(name, str) or not name:
            raise PlacedCheckpointError('committed override name is invalid')
        if not isinstance(value, (int, float)) or isinstance(value, bool):
            raise PlacedCheckpointError(
                'committed override %r is not a number' % name)
    return {name: float(value) for name, value in committed.items()}


def save_checkpoint(path, identity, committed, resource_blobs):
    """Write atomically: a failure leaves any previous file untouched."""
    payload = encode_checkpoint(identity, committed, resource_blobs)
    directory = os.path.dirname(os.path.abspath(path))
    os.makedirs(directory, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix='.placed-checkpoint-', suffix='.tmp',
                                     dir=directory)
    try:
        with os.fdopen(fd, 'wb') as stream:
            stream.write(payload)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
    except BaseException:
        try:
            os.unlink(temporary)
        except FileNotFoundError:
            pass
        raise
    return len(payload)
