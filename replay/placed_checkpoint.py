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

from cs_dialogue import (RS_QUEST_ENABLE, RS_STAGE_COMPLETE, RS_STAGE_ENABLE,
                         RS_STORYLINE_ENABLE)

SCHEMA = 2
PROFILE = 'calculated-placed-guardian-closed-progress-v2'
OWNER_SCHEMA = 3
OWNER_PROFILE = 'calculated-placed-hero-owner-closed-progress-v1'
JOURNEY_SCHEMA = 5
COMPANION_SCHEMA = 8
COMPANION_PROFILE = 'companion'
JOURNEY_PROFILE = 'calculated-placed-hero-journey-closed-progress-v1'
P551_REQUEST_SCHEMA = 9
P551_REQUEST_PROFILE = 'calculated-placed-p551-request-closed-progress-v1'
SCALAR_RETURN_SCHEMA = 10
SCALAR_RETURN_PROFILE = 'calculated-placed-scalar-return-closed-progress-v1'
SCALAR_RETURN_POINT = {'level': 'l2_1', 'target': [233, 155],
                       'area_key': 'RL_5', 'seed': 12345}
SCALAR_RETURN_ENTRY = {
    'name': 'L2_1_e_L2_2_1', 'x': 49, 'y': 83, 'direction': 5,
    'source_level': 'l2_2_1', 'script_name': 'tg_exit_L2_1.scr',
    'target_level': 'L2_1'}
SCALAR_RETURN_COMMITTED = {'L23_alfey_povtor': 3.0}
JOINT_RETURN_SCHEMA = 11
WALKER_OWNER_SCHEMA = 12
WALKER_OWNER_PROFILE = 'calculated-placed-walker-owner-position-v1'
WALKER_COMPANION_SCHEMA = 13
WALKER_COMPANION_PROFILE = 'calculated-placed-walker-companion-position-v1'
JOINT_RETURN_PROFILE = 'calculated-placed-joint-scalar-order-return-v1'
JOINT_RETURN_POINT = {'level': 'l2_2_1', 'target': [110, 63],
                      'area_key': 'RL_5', 'seed': 12345}
JOINT_RETURN_ENTRY = {
    'name': 'L2_2_1_e_L2_1', 'x': 32, 'y': 94, 'direction': 7,
    'source_level': 'l2_1', 'script_name': 'tg_exit_L2_2_1.scr',
    'target_level': 'L2_2_1'}
JOINT_RETURN_COMMITTED = {'L23_alfey_povtor': 3.0}
JOINT_RETURN_PARTY = ('L2_1.P143_Zemfira',)
JOINT_RETURN_ORDERS = [{'person': 'L2_1.P143_Zemfira', 'policy_code': 0,
                        'state_flag': 1}]
JOINT_RETURN_ORDER_CHOICES = (
    [{'person': 'L2_1.P143_Zemfira', 'policy_code': 0, 'state_flag': 1}],
    [{'person': 'L2_1.P143_Zemfira', 'policy_code': 1, 'state_flag': 1}],
)
P551_COMMITTED = {'L11_Turbern_Capital_n3_GetMoney': 1.0}
P551_REQUESTS = (
    {'command_id': RS_QUEST_ENABLE, 'reference': 'L10_money',
     'stage_reference': 'hvarung'},
    {'command_id': RS_STAGE_ENABLE, 'reference': 'L10_money',
     'stage_reference': 'L10_money_1'},
)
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


_WALKER_KEYS = ('level', 'target', 'start', 'x', 'y', 'step')


def _walker_lattice(walker):
    """Walker coordinate lattice of a checkpoint document.

    Legacy documents (no 'lattice' key) store px positions on the
    historical 12px STEP lattice. New documents carry
    lattice='cell' and store canonical cell px positions (steps of
    PERSON_UNIT 12x9 from start). 'step' stays 12 (the x step) in
    both representations. An optional 'doors' snapshot (door name
    to 0/1 state, only states differing from SEF-initial) may ride
    along in either representation. Returns None (legacy) or 'cell'.
    """
    extra = ()
    if isinstance(walker, dict):
        extra = tuple(k for k in ('lattice', 'doors') if k in walker)
    _keys(walker, _WALKER_KEYS + extra, 'walker')
    lattice = walker.get('lattice')
    if lattice not in (None, 'cell'):
        raise PlacedCheckpointError('walker lattice is unsupported')
    # RE-C670 r4 leg 1: a present doors delta must be a nonempty map
    # of nonempty string names to exact int 0/1. Explicit null (or any
    # non-map) refuses here instead of normalizing to omission; only
    # an absent key means packaged defaults.
    if 'doors' in walker:
        doors = walker['doors']
        if not isinstance(doors, dict) or not doors or any(
                not isinstance(k, str) or not k
                or type(v) is not int
                or v not in (0, 1) for k, v in doors.items()):
            raise PlacedCheckpointError('walker doors snapshot is unsupported')
    return lattice


def _walker_on_lattice(x, y, start, lattice):
    if lattice == 'cell':
        return (x - start[0]) % 12 == 0 and (y - start[1]) % 9 == 0
    return (x - start[0]) % 12 == 0 and (y - start[1]) % 12 == 0


def _walker_lattice_tail(lattice, walker=None):
    tail = {}
    if lattice == 'cell':
        tail['lattice'] = 'cell'
    if walker is not None and walker.get('doors'):
        tail['doors'] = dict(walker['doors'])
    return tail


def walker_on_lattice(x, y, start, lattice):
    """Public lattice predicate for resume sites in consumers."""
    return _walker_on_lattice(x, y, start, lattice)


def canonical_walker_xy(walker):
    """Stored px position snapped onto the cell lattice.

    Legacy (12px STEP) positions convert start-relatively:
    cell deltas are preserved (floor division), residues of start
    are kept, so the result satisfies the 'cell' invariant against
    walker['start'] by construction. Cell documents pass through.
    Legacy positions that do NOT satisfy the old 12px lattice
    invariant are pinned boundary states (fixed constants of
    terminal profiles, never walked) and pass through unchanged.
    """
    x, y = walker['x'], walker['y']
    if walker.get('lattice') == 'cell':
        return x, y
    sx, sy = walker['start']
    if (x - sx) % 12 or (y - sy) % 12:
        return x, y
    return sx + ((x - sx) // 12) * 12, sy + ((y - sy) // 9) * 9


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


_SESSION_KEYS = ('day_night', 'days_from_beginning', 'dialog_enabled', 'seed')


def _digest(value):
    if not isinstance(value, str) or len(value) != 64:
        raise PlacedCheckpointError('evaluation digest must be a sha256 hex string')
    try:
        int(value, 16)
    except ValueError as exc:
        raise PlacedCheckpointError('evaluation digest is not hexadecimal') from exc
    return value


class _SessionBlock(dict):
    """A session block carrying whether it predates BT_INFO clock wiring.

    Checkpoints written before day_night/days derivation existed store
    the placeholder pair (day_night=1.0, days_from_beginning=None); the
    current derivation reads both from the configured save clock, so a
    retained legacy document can never match a fresh session on those
    two keys. The flag lets the comparison skip exactly that pair while
    every other session field still has to match.
    """

    legacy_unstamped = False


def _session_block(session_values):
    """The session values that change what the page says, bounded to numbers."""
    if not isinstance(session_values, dict):
        raise PlacedCheckpointError('session identity must be an object')
    if set(session_values) != set(_SESSION_KEYS):
        raise PlacedCheckpointError('session identity has unsupported fields')
    block = _SessionBlock()
    for key, value in session_values.items():
        if value is None:
            block[key] = None
        elif isinstance(value, (int, float)) and not isinstance(value, bool):
            block[key] = float(value)
        elif isinstance(value, dict):
            clean = {}
            for name, inner in value.items():
                if (not isinstance(name, int) and not isinstance(name, str)):
                    raise PlacedCheckpointError('session map key is invalid')
                if not isinstance(inner, (int, float)) or isinstance(inner, bool):
                    raise PlacedCheckpointError('session map value is not a number')
                clean[str(name)] = float(inner)
            block[key] = clean
        else:
            raise PlacedCheckpointError('session value %r is unsupported' % key)
    block.legacy_unstamped = (block.get('day_night') == 1.0
                              and block.get('days_from_beginning') is None)
    return block


def _same_number(left, right):
    if left is None or right is None:
        return left is right
    return abs(float(left) - float(right)) <= 1e-9


def _session_value_matches(stored, key, left, right):
    """Session comparison; a legacy-unstamped stored block waives the
    day_night/days_from_beginning pair it never recorded."""
    if (key in ('day_night', 'days_from_beginning')
            and getattr(stored, 'legacy_unstamped', False)):
        return True
    return _same_number(left, right)


def _resource_identity_matches(stored, resource_blobs):
    return stored == resource_fingerprints(resource_blobs)


def checkpoint_resources(payload):
    """Source selection hint only; the decoder still checks the entire map."""
    document = _json_loads(payload)
    resources = document.get('resource_sha256') if isinstance(document, dict) else None
    return resources if isinstance(resources, dict) else {}


def encode_checkpoint(identity, committed, resource_blobs, session_values,
                      evaluation_digest):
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
        'session': _session_block(session_values),
        'evaluation_sha256': _digest(evaluation_digest),
        'resource_sha256': resource_fingerprints(resource_blobs),
    }
    return json.dumps(document, sort_keys=True,
                      ensure_ascii=False).encode('utf-8')


def decode_checkpoint(payload, expected_identity, resource_blobs,
                      expected_session, evaluation_digest):
    """Decode and validate; raises `PlacedCheckpointError` on ANY divergence."""
    document = _json_loads(payload)
    _keys(document, ('schema', 'profile', 'boundary', 'identity',
                     'committed', 'session', 'evaluation_sha256',
                     'resource_sha256'), 'checkpoint')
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
    if document['evaluation_sha256'] != _digest(evaluation_digest):
        raise PlacedCheckpointError(
            'checkpoint evaluation snapshot does not match the configured '
            'packaged grants')
    stored_session = _session_block(document['session'])
    expected_block = _session_block(expected_session)
    for key in _SESSION_KEYS:
        left, right = stored_session[key], expected_block[key]
        if isinstance(left, dict) or isinstance(right, dict):
            if left != right:
                raise PlacedCheckpointError(
                    'checkpoint session %r does not match this session' % key)
        elif not _session_value_matches(stored_session, key, left, right):
            raise PlacedCheckpointError(
                'checkpoint session %r (%s) does not match this session (%s)'
                % (key, left, right))
    if not _resource_identity_matches(document['resource_sha256'], resource_blobs):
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


def _owner_identity_block(identity):
    _keys(identity, ('level', 'target', 'area_key', 'seed'), 'identity')
    if (not isinstance(identity['level'], str) or not identity['level']
            or not isinstance(identity['target'], (list, tuple))
            or len(identity['target']) != 2
            or not all(isinstance(v, int) and v >= 0 for v in identity['target'])
            or not isinstance(identity['area_key'], str) or not identity['area_key']
            or not isinstance(identity['seed'], int) or identity['seed'] < 0):
        raise PlacedCheckpointError('identity values are unsupported')
    return {'level': identity['level'],
            'target': [int(identity['target'][0]), int(identity['target'][1])],
            'area_key': identity['area_key'], 'seed': int(identity['seed'])}


def _p551_committed_block(committed):
    """The bounded P551 committed domain: empty, or the one authored scalar."""
    if not isinstance(committed, dict):
        raise PlacedCheckpointError('P551 committed overrides must be an object')
    if not committed:
        return {}
    if set(committed) != set(P551_COMMITTED):
        raise PlacedCheckpointError(
            'P551 committed overrides are not the authored state')
    for name, value in committed.items():
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise PlacedCheckpointError(
                'P551 committed override %r is not a number' % name)
        if float(value) != P551_COMMITTED[name]:
            raise PlacedCheckpointError(
                'P551 committed overrides are not the authored state')
    return {name: float(value) for name, value in committed.items()}


def _p551_requests_block(requests):
    """The bounded P551 request domain: empty, or the exact authored pair in order."""
    if isinstance(requests, str) or not isinstance(requests, (list, tuple)):
        raise PlacedCheckpointError('P551 requests must be a sequence')
    rows = []
    for request in requests:
        if not isinstance(request, dict):
            raise PlacedCheckpointError('a P551 request is not an object')
        if set(request) != {'command_id', 'reference', 'stage_reference'}:
            raise PlacedCheckpointError(
                'a P551 request must carry exactly command_id, reference and '
                'stage_reference')
        if (not isinstance(request['command_id'], int)
                or isinstance(request['command_id'], bool)):
            raise PlacedCheckpointError('P551 request command id is not an integer')
        if not isinstance(request['reference'], str) or not request['reference']:
            raise PlacedCheckpointError('P551 request reference is empty')
        if (not isinstance(request['stage_reference'], str)
                or not request['stage_reference']):
            raise PlacedCheckpointError('P551 request stage_reference is empty')
        rows.append({'command_id': request['command_id'],
                     'reference': request['reference'],
                     'stage_reference': request['stage_reference']})
    if not rows:
        return []
    if len(rows) != 2 or rows != list(P551_REQUESTS):
        raise PlacedCheckpointError(
            'P551 requests are not the exact authored two-request sequence')
    return rows


def _p551_coherent(committed, requests):
    if bool(committed) != bool(requests):
        raise PlacedCheckpointError(
            'P551 committed overrides and requests are not the same closed state')
    return True


def encode_p551_request_checkpoint(identity, committed, requests, resource_blobs,
                                   session_values, evaluation_digest):
    """Serialize the bounded P551 request-bearing closed state."""
    committed_block = _p551_committed_block(committed)
    requests_block = _p551_requests_block(requests)
    _p551_coherent(committed_block, requests_block)
    document = {
        'schema': P551_REQUEST_SCHEMA,
        'profile': P551_REQUEST_PROFILE,
        'boundary': 'closed',
        'identity': _owner_identity_block(identity),
        'committed': committed_block,
        'session': _session_block(session_values),
        'evaluation_sha256': _digest(evaluation_digest),
        'resource_sha256': resource_fingerprints(resource_blobs),
        'requests': requests_block,
    }
    return json.dumps(document, sort_keys=True, ensure_ascii=False).encode('utf-8')


def _decode_p551_document(payload, expected_identity, resource_blobs,
                          expected_session, evaluation_digest):
    """Strictly decode the P551 document; no live state moves."""
    document = _json_loads(payload)
    _keys(document, ('schema', 'profile', 'boundary', 'identity', 'committed',
                     'session', 'evaluation_sha256', 'resource_sha256',
                     'requests'), 'checkpoint')
    if document['schema'] != P551_REQUEST_SCHEMA:
        raise PlacedCheckpointError('checkpoint schema %r is not supported'
                                    % document['schema'])
    if document['profile'] != P551_REQUEST_PROFILE:
        raise PlacedCheckpointError('checkpoint profile %r is not supported'
                                    % document['profile'])
    if document['boundary'] != 'closed':
        raise PlacedCheckpointError('checkpoint boundary %r is not supported'
                                    % document['boundary'])
    if document['identity'] != _owner_identity_block(expected_identity):
        raise PlacedCheckpointError('checkpoint identity does not match this target')
    if document['evaluation_sha256'] != _digest(evaluation_digest):
        raise PlacedCheckpointError(
            'checkpoint evaluation snapshot does not match the configured packaged grants')
    if not _resource_identity_matches(document['resource_sha256'], resource_blobs):
        raise PlacedCheckpointError(
            'checkpoint resource identity does not match the configured sources')
    stored_session = _session_block(document['session'])
    expected_block = _session_block(expected_session)
    for key in _SESSION_KEYS:
        left, right = stored_session[key], expected_block[key]
        if isinstance(left, dict) or isinstance(right, dict):
            if left != right:
                raise PlacedCheckpointError(
                    'checkpoint session %r does not match this session' % key)
        elif not _session_value_matches(stored_session, key, left, right):
            raise PlacedCheckpointError(
                'checkpoint session %r does not match this session' % key)
    committed = _p551_committed_block(document['committed'])
    requests = _p551_requests_block(document['requests'])
    _p551_coherent(committed, requests)
    return document, committed, requests


def decode_p551_request_checkpoint(payload, expected_identity, resource_blobs,
                                   expected_session, evaluation_digest):
    """Decode the bounded P551 request-bearing state; no live state moves."""
    _document, committed, requests = _decode_p551_document(
        payload, expected_identity, resource_blobs, expected_session,
        evaluation_digest)
    return committed, requests


def decode_p551_request_checkpoint_info(payload, expected_identity,
                                        resource_blobs, expected_session,
                                        evaluation_digest):
    """Decode and return the strict P551 document plus its committed/requests."""
    return _decode_p551_document(
        payload, expected_identity, resource_blobs, expected_session,
        evaluation_digest)


def _owner_committed_block(committed):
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
    return clean


def _u32(value, context):
    if (not isinstance(value, int) or isinstance(value, bool)
            or value < 0 or value > 0xffffffff):
        raise PlacedCheckpointError('%s must be an unsigned 32-bit integer' % context)
    return value


def _owner_item_block(item, names, items_pak):
    from inventory import CurrentItem
    from item_catalog import parse_tag4_item_record

    if not isinstance(item, CurrentItem):
        raise PlacedCheckpointError('owner contains an unsupported item record')
    kind = _u32(item.kind, 'owner item kind')
    reference = _u32(item.item_reference, 'owner item reference')
    amount = _u32(item.amount, 'owner item amount')
    flags = _u32(item.raw_flags, 'owner item raw_flags')
    limit = _u32(item.stack_limit, 'owner item stack_limit')
    name = names.get(reference)
    if not name:
        raise PlacedCheckpointError(
            'owner item reference %d has no packaged technical name' % reference)
    try:
        template_bytes = items_pak.read(r'items\data\%d.itm' % reference)
        template = parse_tag4_item_record(template_bytes)
    except (KeyError, OSError, ValueError) as error:
        raise PlacedCheckpointError(
            'owner item template %d is unavailable' % reference) from error
    if (template['template_id'] != reference
            or tuple(template['unresolved_header']) != (kind, flags, limit)):
        raise PlacedCheckpointError(
            'owner item %d header does not match its packaged template' % reference)
    return {'kind_u32': kind, 'item_reference': reference,
            'amount': amount, 'raw_flags': flags, 'stack_limit': limit,
            'technical_name': name,
            'template_sha256': hashlib.sha256(template_bytes).hexdigest()}


def _owner_block(owner, items_pak, sdb_pak):
    from inventory import CurrentInventory, ScriptPersonOwnerBinding, technical_item_references

    if not isinstance(owner, ScriptPersonOwnerBinding):
        raise PlacedCheckpointError('owner must be an explicit Hero binding')
    if owner.person_name != 'Hero':
        raise PlacedCheckpointError('only the calculated Hero owner is supported')
    current = owner.current_owner
    if not isinstance(current, CurrentInventory):
        raise PlacedCheckpointError('owner has no supported current inventory')
    if (not isinstance(current.world_level, int)
            or isinstance(current.world_level, bool) or current.world_level < 0):
        raise PlacedCheckpointError('owner world level is unsupported')
    rng = _u32(current.rng_state_after_fill, 'owner RNG state')
    try:
        references = technical_item_references(
            sdb_pak.read(r'sdb\items\tech_names.sdb'))
    except (KeyError, OSError, ValueError) as error:
        raise PlacedCheckpointError('packaged technical item names are unavailable') from error
    names = {reference: name for name, reference in references.items()}
    if not current.items:
        raise PlacedCheckpointError('owner has no item rows to persist')
    return {'person_name': 'Hero', 'world_level': current.world_level,
            'rng_state_after_fill': rng,
            'items': [_owner_item_block(item, names, items_pak)
                      for item in current.items]}


def _decode_owner_block(block, items_pak, sdb_pak):
    from inventory import CurrentInventory, CurrentItem, ScriptPersonOwnerBinding, technical_item_references
    from item_catalog import parse_tag4_item_record

    _keys(block, ('person_name', 'world_level', 'rng_state_after_fill', 'items'),
          'owner')
    if block['person_name'] != 'Hero':
        raise PlacedCheckpointError('only the calculated Hero owner is supported')
    world_level = block['world_level']
    if (not isinstance(world_level, int) or isinstance(world_level, bool)
            or world_level < 0):
        raise PlacedCheckpointError('owner world level is unsupported')
    rng = _u32(block['rng_state_after_fill'], 'owner RNG state')
    if not isinstance(block['items'], list) or not block['items']:
        raise PlacedCheckpointError('owner item rows are missing')
    try:
        references = technical_item_references(
            sdb_pak.read(r'sdb\items\tech_names.sdb'))
    except (KeyError, OSError, ValueError) as error:
        raise PlacedCheckpointError('packaged technical item names are unavailable') from error
    names = {reference: name for name, reference in references.items()}
    items = []
    for row in block['items']:
        _keys(row, ('kind_u32', 'item_reference', 'amount', 'raw_flags',
                    'stack_limit', 'technical_name', 'template_sha256'), 'owner item')
        kind = _u32(row['kind_u32'], 'owner item kind')
        reference = _u32(row['item_reference'], 'owner item reference')
        amount = _u32(row['amount'], 'owner item amount')
        flags = _u32(row['raw_flags'], 'owner item raw_flags')
        limit = _u32(row['stack_limit'], 'owner item stack_limit')
        name = row['technical_name']
        if not isinstance(name, str) or not name or names.get(reference) != name:
            raise PlacedCheckpointError('owner item technical name is unsupported')
        digest = _digest(row['template_sha256'])
        try:
            template_bytes = items_pak.read(r'items\data\%d.itm' % reference)
            template = parse_tag4_item_record(template_bytes)
        except (KeyError, OSError, ValueError) as error:
            raise PlacedCheckpointError(
                'owner item template %d is unavailable' % reference) from error
        if (hashlib.sha256(template_bytes).hexdigest() != digest
                or template['template_id'] != reference
                or tuple(template['unresolved_header']) != (kind, flags, limit)):
            raise PlacedCheckpointError(
                'owner item %d does not match its packaged template' % reference)
        items.append(CurrentItem(kind, reference, amount, flags, limit))
    return ScriptPersonOwnerBinding(
        'Hero', CurrentInventory(tuple(items), world_level, rng))


def encode_owner_checkpoint(identity, committed, owner, resource_blobs,
                            session_values, evaluation_digest, items_pak, sdb_pak):
    """Serialize the supported calculated Hero-owner progress document."""
    document = {
        'schema': OWNER_SCHEMA,
        'profile': OWNER_PROFILE,
        'boundary': 'closed',
        'identity': _owner_identity_block(identity),
        'committed': _owner_committed_block(committed),
        'session': _session_block(session_values),
        'evaluation_sha256': _digest(evaluation_digest),
        'resource_sha256': resource_fingerprints(resource_blobs),
        'owner': _owner_block(owner, items_pak, sdb_pak),
    }
    return json.dumps(document, sort_keys=True,
                      ensure_ascii=False).encode('utf-8')


def _decode_owner_document(payload, expected_identity, resource_blobs,
                           expected_session, evaluation_digest, items_pak, sdb_pak):
    """Decode and validate the owner profile; return its document as decoded."""
    document = _json_loads(payload)
    _keys(document, ('schema', 'profile', 'boundary', 'identity', 'committed',
                     'session', 'evaluation_sha256', 'resource_sha256', 'owner'),
          'checkpoint')
    if document['schema'] != OWNER_SCHEMA:
        raise PlacedCheckpointError('checkpoint schema %r is not supported'
                                    % document['schema'])
    if document['profile'] != OWNER_PROFILE:
        raise PlacedCheckpointError('checkpoint profile %r is not supported'
                                    % document['profile'])
    if document['boundary'] != 'closed':
        raise PlacedCheckpointError('checkpoint boundary %r is not supported'
                                    % document['boundary'])
    if document['identity'] != _owner_identity_block(expected_identity):
        raise PlacedCheckpointError('checkpoint identity does not match this target')
    if document['evaluation_sha256'] != _digest(evaluation_digest):
        raise PlacedCheckpointError(
            'checkpoint evaluation snapshot does not match the configured packaged grants')
    if not _resource_identity_matches(document['resource_sha256'], resource_blobs):
        raise PlacedCheckpointError(
            'checkpoint resource identity does not match the configured sources')
    stored_session = _session_block(document['session'])
    expected_block = _session_block(expected_session)
    for key in _SESSION_KEYS:
        left, right = stored_session[key], expected_block[key]
        if isinstance(left, dict) or isinstance(right, dict):
            if left != right:
                raise PlacedCheckpointError(
                    'checkpoint session %r does not match this session' % key)
        elif not _session_value_matches(stored_session, key, left, right):
            raise PlacedCheckpointError(
                'checkpoint session %r does not match this session' % key)
    committed = document['committed']
    if not isinstance(committed, dict):
        raise PlacedCheckpointError('committed overrides must be an object')
    for name, value in committed.items():
        if not isinstance(name, str) or not name:
            raise PlacedCheckpointError('committed override name is invalid')
        if not isinstance(value, (int, float)) or isinstance(value, bool):
            raise PlacedCheckpointError('committed override %r is not a number' % name)
    owner = _decode_owner_block(document['owner'], items_pak, sdb_pak)
    return (document,
            {name: float(value) for name, value in committed.items()}, owner)


def read_owner_identity(payload):
    """Read the bounded identity of an owner document without installing state."""
    document = _json_loads(payload)
    _keys(document, ('schema', 'profile', 'boundary', 'identity', 'committed',
                     'session', 'evaluation_sha256', 'resource_sha256', 'owner'),
          'checkpoint')
    if document['schema'] != OWNER_SCHEMA:
        raise PlacedCheckpointError('checkpoint schema %r is not supported'
                                    % document['schema'])
    if document['profile'] != OWNER_PROFILE:
        raise PlacedCheckpointError('checkpoint profile %r is not supported'
                                    % document['profile'])
    if document['boundary'] != 'closed':
        raise PlacedCheckpointError('checkpoint boundary %r is not supported'
                                    % document['boundary'])
    return _owner_identity_block(document['identity'])


def decode_owner_checkpoint(payload, expected_identity, resource_blobs,
                            expected_session, evaluation_digest, items_pak, sdb_pak):
    """Decode the calculated-owner profile; no live state is touched here."""
    _document, committed, owner = _decode_owner_document(
        payload, expected_identity, resource_blobs, expected_session,
        evaluation_digest, items_pak, sdb_pak)
    return committed, owner


def decode_owner_checkpoint_info(payload, expected_identity, resource_blobs,
                                 expected_session, evaluation_digest, items_pak, sdb_pak):
    """Decode the owner profile and return the validated document as well.

    The document is the exact strict-decoded source of the same values that
    `decode_owner_checkpoint` installs; no second parser or permissive read is
    used. Inspection callers must not install the returned owner.
    """
    return _decode_owner_document(
        payload, expected_identity, resource_blobs, expected_session,
        evaluation_digest, items_pak, sdb_pak)

TRADE_PURCHASE_SCHEMA = 33
TRADE_PURCHASE_PROFILE = 'calculated-placed-trade-purchase-closed-progress-v1'


def _trade_requests_block(requests):
    if isinstance(requests, str) or not isinstance(requests, (list, tuple)):
        raise PlacedCheckpointError('trade requests must be a sequence')
    rows = []
    for request in requests:
        if not isinstance(request, dict):
            raise PlacedCheckpointError('a trade request is not an object')
        keys = set(request)
        if keys not in ({'command_id', 'reference'},
                        {'command_id', 'reference', 'stage_reference'}):
            raise PlacedCheckpointError(
                'a trade request has an unsupported field set')
        command_id = request['command_id']
        if not isinstance(command_id, int) or isinstance(command_id, bool):
            raise PlacedCheckpointError(
                'trade request command id is not an integer')
        reference = request['reference']
        if not isinstance(reference, str) or not reference:
            raise PlacedCheckpointError('trade request reference is empty')
        row = {'command_id': command_id, 'reference': reference}
        if 'stage_reference' in request:
            stage = request['stage_reference']
            if not isinstance(stage, str) or not stage:
                raise PlacedCheckpointError(
                    'trade request stage_reference is empty')
            row['stage_reference'] = stage
        rows.append(row)
    return rows


def _trade_market_block(market, receipt):
    from replay.trade_snapshot import TradeSnapshot, TradeSnapshotError

    def party_block(party):
        return {
            'owner_key': party.owner_key,
            'capacity': party.capacity,
            'inventory_instance_ids': list(party.inventory_ids),
            'wallet': {'instance_id': party.wallet_id,
                       'reference': party.wallet_reference,
                       'amount': party.money},
            'known_items': [{'instance_id': row.instance_id,
                             'reference': row.reference,
                             'amount': row.amount}
                            for row in party.known_records],
            'complete_inventory': party.complete_inventory,
        }

    try:
        instance_rows = []
        for item in market.instances:
            instance_rows.append({
                'instance_id': item.instance_id, 'reference': item.reference,
                'kind': item.kind, 'base_price': item.base_price,
                'raw_flags': item.raw_flags, 'amount': item.amount,
                'durability': item.durability,
                'modifier_count': item.modifier_count,
                'effects': [json.loads(effect) for effect in item.effects],
                'technical_name': item.technical_name,
            })
    except ValueError as exc:
        raise PlacedCheckpointError(
            'trade market effects are not JSON') from exc
    shaped = {
        'schema': 1,
        'merchant': {'person_id': market.merchant_person_id,
                     'position': list(market.merchant_position),
                     'inventory_reference': market.inventory_reference},
        'buyer': party_block(market.buyer),
        'seller': party_block(market.seller),
        'current_instances': instance_rows,
        'price_inputs': {'price_skill': market.price_skill,
                         'addon_mode': market.addon_mode,
                         'special_perks': market.special_perks},
        'source_artifacts': dict(market.provenance),
        'revision': market.revision,
    }
    try:
        _, clean_receipt = TradeSnapshot.from_post_purchase_dict(shaped, receipt)
    except TradeSnapshotError as exc:
        raise PlacedCheckpointError('trade market refused: %s' % exc) from exc
    return shaped, clean_receipt


def _check_trade_market_references(market, sdb_pak):
    """Join every market reference against the packaged technical names.

    The captured instance kind/flags are live container values, not template
    header bytes (the retained axe capture demonstrably differs), so only the
    reference/name join is checked here. Persisted Hero rows keep their own
    template-header validation in the owner codec.
    """
    from inventory import technical_item_references

    try:
        references = technical_item_references(
            sdb_pak.read(r'sdb\items\tech_names.sdb'))
    except (KeyError, OSError, ValueError) as error:
        raise PlacedCheckpointError(
            'packaged technical item names are unavailable') from error
    names = {reference: name for name, reference in references.items()}
    for party in (market.buyer, market.seller):
        for row in party.known_records:
            if names.get(row.reference) is None:
                raise PlacedCheckpointError(
                    'trade market reference %d has no packaged technical name'
                    % row.reference)
    for item in market.instances:
        if names.get(item.reference) != item.technical_name:
            raise PlacedCheckpointError(
                'trade market technical name is unsupported')


def encode_trade_purchase_checkpoint(identity, committed, owner, market, receipt,
                                     requests, resource_blobs, session_values,
                                     evaluation_digest, items_pak, sdb_pak):
    """Serialize the post-purchase Gryn document (owner, market, requests)."""
    _check_trade_market_references(market, sdb_pak)
    market_block, receipt_block = _trade_market_block(market, receipt)
    document = {
        'schema': TRADE_PURCHASE_SCHEMA,
        'profile': TRADE_PURCHASE_PROFILE,
        'boundary': 'closed',
        'identity': _owner_identity_block(identity),
        'committed': _owner_committed_block(committed),
        'session': _session_block(session_values),
        'evaluation_sha256': _digest(evaluation_digest),
        'resource_sha256': resource_fingerprints(resource_blobs),
        'owner': _owner_block(owner, items_pak, sdb_pak),
        'market': market_block,
        'receipt': receipt_block,
        'requests': _trade_requests_block(requests),
    }
    return json.dumps(document, sort_keys=True,
                      ensure_ascii=False).encode('utf-8')


def _decode_trade_purchase_document(payload, expected_identity, resource_blobs,
                                    expected_session, evaluation_digest,
                                    items_pak, sdb_pak):
    """Decode and validate the trade-purchase profile; return its document as decoded."""
    from replay.trade_snapshot import TradeSnapshot, TradeSnapshotError

    document = _json_loads(payload)
    _keys(document, ('schema', 'profile', 'boundary', 'identity', 'committed',
                     'session', 'evaluation_sha256', 'resource_sha256', 'owner',
                     'market', 'receipt', 'requests'),
          'checkpoint')
    if document['schema'] != TRADE_PURCHASE_SCHEMA:
        raise PlacedCheckpointError('checkpoint schema %r is not supported'
                                    % document['schema'])
    if document['profile'] != TRADE_PURCHASE_PROFILE:
        raise PlacedCheckpointError('checkpoint profile %r is not supported'
                                    % document['profile'])
    if document['boundary'] != 'closed':
        raise PlacedCheckpointError('checkpoint boundary %r is not supported'
                                    % document['boundary'])
    if document['identity'] != _owner_identity_block(expected_identity):
        raise PlacedCheckpointError('checkpoint identity does not match this target')
    if document['evaluation_sha256'] != _digest(evaluation_digest):
        raise PlacedCheckpointError(
            'checkpoint evaluation snapshot does not match the configured packaged grants')
    if not _resource_identity_matches(document['resource_sha256'], resource_blobs):
        raise PlacedCheckpointError(
            'checkpoint resource identity does not match the configured sources')
    stored_session = _session_block(document['session'])
    expected_block = _session_block(expected_session)
    for key in _SESSION_KEYS:
        left, right = stored_session[key], expected_block[key]
        if isinstance(left, dict) or isinstance(right, dict):
            if left != right:
                raise PlacedCheckpointError(
                    'checkpoint session %r does not match this session' % key)
        elif not _session_value_matches(stored_session, key, left, right):
            raise PlacedCheckpointError(
                'checkpoint session %r does not match this session' % key)
    committed = document['committed']
    if not isinstance(committed, dict):
        raise PlacedCheckpointError('committed overrides must be an object')
    for name, value in committed.items():
        if not isinstance(name, str) or not name:
            raise PlacedCheckpointError('committed override name is invalid')
        if not isinstance(value, (int, float)) or isinstance(value, bool):
            raise PlacedCheckpointError('committed override %r is not a number' % name)
    owner = _decode_owner_block(document['owner'], items_pak, sdb_pak)
    market_block = document['market']
    if not isinstance(market_block, dict):
        raise PlacedCheckpointError('trade market must be an object')
    expected_market_keys = {'schema', 'merchant', 'buyer', 'seller',
                            'current_instances', 'price_inputs',
                            'source_artifacts', 'revision'}
    if set(market_block) != expected_market_keys:
        raise PlacedCheckpointError('trade market has an unsupported field set')
    try:
        market, receipt = TradeSnapshot.from_post_purchase_dict(
            market_block, document['receipt'])
    except TradeSnapshotError as exc:
        raise PlacedCheckpointError('trade market refused: %s' % exc) from exc
    _check_trade_market_references(market, sdb_pak)
    # RE-C668 r2 (3007): a complete buyer inventory must reproduce the
    # decoded Hero owner exactly (reference+amount per row); a tampered
    # owner amount with an unchanged receipt no longer decodes.
    if market.buyer.complete_inventory:
        expected_rows = sorted(
            (row.reference, row.amount) for row in market.buyer.known_records)
        owner_rows = sorted(
            (item.item_reference, item.amount)
            for item in owner.current_owner.items)
        if expected_rows != owner_rows:
            raise PlacedCheckpointError(
                'trade buyer inventory does not match the Hero owner')
    requests = _trade_requests_block(document['requests'])
    return (document,
            {name: float(value) for name, value in committed.items()},
            owner, market, receipt, requests)


def read_trade_purchase_identity(payload):
    """Read the bounded identity of a trade-purchase document without installing state."""
    document = _json_loads(payload)
    _keys(document, ('schema', 'profile', 'boundary', 'identity', 'committed',
                     'session', 'evaluation_sha256', 'resource_sha256', 'owner',
                     'market', 'receipt', 'requests'),
          'checkpoint')
    if document['schema'] != TRADE_PURCHASE_SCHEMA:
        raise PlacedCheckpointError('checkpoint schema %r is not supported'
                                    % document['schema'])
    if document['profile'] != TRADE_PURCHASE_PROFILE:
        raise PlacedCheckpointError('checkpoint profile %r is not supported'
                                    % document['profile'])
    if document['boundary'] != 'closed':
        raise PlacedCheckpointError('checkpoint boundary %r is not supported'
                                    % document['boundary'])
    return _owner_identity_block(document['identity'])


def decode_trade_purchase_checkpoint(payload, expected_identity, resource_blobs,
                                     expected_session, evaluation_digest,
                                     items_pak, sdb_pak):
    """Decode the trade-purchase profile; no live state is touched here."""
    _document, committed, owner, market, receipt, requests = (
        _decode_trade_purchase_document(
            payload, expected_identity, resource_blobs, expected_session,
            evaluation_digest, items_pak, sdb_pak))
    return committed, owner, market, receipt, requests


def save_trade_purchase_checkpoint(path, identity, committed, owner, market,
                                   receipt, requests, resource_blobs,
                                   session_values, evaluation_digest,
                                   items_pak, sdb_pak):
    """Write the trade-purchase profile atomically."""
    path = resolve_path(path)
    payload = encode_trade_purchase_checkpoint(
        identity, committed, owner, market, receipt, requests, resource_blobs,
        session_values, evaluation_digest, items_pak, sdb_pak)
    return _atomic_write(path, payload)


WALK_TRADE_PURCHASE_SCHEMA = 34
WALK_TRADE_PURCHASE_PROFILE = 'calculated-placed-walk-trade-purchase-closed-progress-v1'

def _walk_trade_entry_block(entry):
    if entry is None:
        # Direct walk start without an exit handoff: no packaged entry;
        # the walker block's stored start carries the lattice origin.
        return None
    if not isinstance(entry, dict):
        raise PlacedCheckpointError('walk trade entry must be an object')
    _keys(entry, _ENTRY_KEYS, 'entry point')
    for name in ('name', 'source_level', 'script_name', 'target_level'):
        value = entry[name]
        if not isinstance(value, str) or not value or '\x00' in value:
            raise PlacedCheckpointError('entry point %s is invalid' % name)
    for name in ('x', 'y', 'direction'):
        _u32(entry[name], 'entry point ' + name)
    # The entry must be one exact packaged load-area edge carrying its
    # packaged points_entrance record (any merchant level, not only L1_2).
    from travel import _levels_pak, entry_point, load_exits
    levels_pak = _levels_pak()
    edges = [edge for edge in load_exits(levels_pak)[0]
             if edge.entry == entry['name']]
    if len(edges) != 1:
        raise PlacedCheckpointError(
            'walk trade entry is not a unique packaged entry')
    edge = edges[0]
    if (edge.source_level.casefold() != entry['source_level'].casefold()
            or edge.script_name != entry['script_name']
            or edge.target_level.casefold()
            != entry['target_level'].casefold()):
        raise PlacedCheckpointError(
            'walk trade entry does not match its packaged edge')
    record = entry_point(levels_pak, edge.target_level, edge.entry)
    if (record is None or record.x != entry['x'] or record.y != entry['y']
            or record.direction != entry['direction']):
        raise PlacedCheckpointError(
            'walk trade entry does not match its packaged record')
    return {'name': entry['name'], 'x': int(entry['x']), 'y': int(entry['y']),
            'direction': int(entry['direction']),
            'source_level': entry['source_level'],
            'script_name': entry['script_name'],
            'target_level': entry['target_level']}


def _walk_trade_walker_block(walker):
    from replay.trade_snapshot import MERCHANT_REGISTRY
    if not isinstance(walker, dict):
        raise PlacedCheckpointError('walk trade walker must be an object')
    lattice = _walker_lattice(walker)
    targets = {(entry['level'], tuple(entry['position']))
               for entry in MERCHANT_REGISTRY.values()}
    if not isinstance(walker['level'], str) \
            or (walker['level'], tuple(walker['target'])) not in targets \
            or not isinstance(walker['start'], (list, tuple)) \
            or len(walker['start']) != 2 \
            or not all(isinstance(v, int) and not isinstance(v, bool)
                       and v >= 0 for v in walker['start']):
        raise PlacedCheckpointError('walk trade walker identity is unsupported')
    x = _u32(walker['x'], 'walk trade walker x')
    y = _u32(walker['y'], 'walk trade walker y')
    if _u32(walker['step'], 'walk trade walker step') != 12:
        raise PlacedCheckpointError('walk trade walker step must be 12')
    start = [int(walker['start'][0]), int(walker['start'][1])]
    if not _walker_on_lattice(x, y, start, lattice):
        raise PlacedCheckpointError('walk trade walker is off the 12px lattice')
    return {'level': walker['level'], 'target': list(walker['target']),
            'start': start, 'x': x, 'y': y, 'step': 12, **_walker_lattice_tail(lattice, walker)}


def _walk_trade_base_payload(document):
    base = dict(document)
    base.pop('walker', None)
    base.pop('entry', None)
    base['schema'] = TRADE_PURCHASE_SCHEMA
    base['profile'] = TRADE_PURCHASE_PROFILE
    return json.dumps(base, sort_keys=True,
                      ensure_ascii=False).encode('utf-8')


def read_walk_trade_identity(payload):
    """Read the bounded identity of a walk trade document without installing state."""
    document = _json_loads(payload)
    if (document.get('schema') != WALK_TRADE_PURCHASE_SCHEMA
            or document.get('profile') != WALK_TRADE_PURCHASE_PROFILE):
        raise PlacedCheckpointError('checkpoint is not a walk trade document')
    _walk_trade_walker_block(document.get('walker'))
    _walk_trade_entry_block(document.get('entry'))
    return read_trade_purchase_identity(_walk_trade_base_payload(document))


def read_walk_trade_entry(payload):
    """Read the validated packaged entry block of a walk trade document."""
    document = _json_loads(payload)
    if (document.get('schema') != WALK_TRADE_PURCHASE_SCHEMA
            or document.get('profile') != WALK_TRADE_PURCHASE_PROFILE):
        raise PlacedCheckpointError('checkpoint is not a walk trade document')
    return _walk_trade_entry_block(document.get('entry'))


def encode_walk_trade_purchase_checkpoint(identity, committed, owner, market,
                                          receipt, requests, walker, entry,
                                          resource_blobs, session_values,
                                          evaluation_digest, items_pak, sdb_pak):
    """Trade-purchase document (schema 33) plus walker anchor and entry (schema 34)."""
    base = _json_loads(encode_trade_purchase_checkpoint(
        identity, committed, owner, market, receipt, requests, resource_blobs,
        session_values, evaluation_digest, items_pak, sdb_pak))
    base['schema'] = WALK_TRADE_PURCHASE_SCHEMA
    base['profile'] = WALK_TRADE_PURCHASE_PROFILE
    base['walker'] = _walk_trade_walker_block(walker)
    base['entry'] = _walk_trade_entry_block(entry)
    return json.dumps(base, sort_keys=True,
                      ensure_ascii=False).encode('utf-8')


def decode_walk_trade_purchase_checkpoint(payload, expected_identity,
                                          resource_blobs, expected_session,
                                          evaluation_digest, items_pak, sdb_pak):
    """Strict schema-34 decode; returns trade state plus the walker anchor."""
    document = _json_loads(payload)
    if (document.get('schema') != WALK_TRADE_PURCHASE_SCHEMA
            or document.get('profile') != WALK_TRADE_PURCHASE_PROFILE):
        raise PlacedCheckpointError('checkpoint is not a walk trade document')
    walker = _walk_trade_walker_block(document.get('walker'))
    entry = _walk_trade_entry_block(document.get('entry'))
    committed, owner, market, receipt, requests = (
        decode_trade_purchase_checkpoint(
            _walk_trade_base_payload(document), expected_identity,
            resource_blobs, expected_session, evaluation_digest,
            items_pak, sdb_pak))
    return committed, owner, market, receipt, requests, walker, entry


def save_walk_trade_checkpoint(path, identity, committed, owner, market,
                               receipt, requests, walker, entry,
                               resource_blobs, session_values,
                               evaluation_digest, items_pak, sdb_pak):
    """Write the walk trade-purchase profile atomically."""
    path = resolve_path(path)
    payload = encode_walk_trade_purchase_checkpoint(
        identity, committed, owner, market, receipt, requests, walker, entry,
        resource_blobs, session_values, evaluation_digest,
        items_pak, sdb_pak)
    return _atomic_write(path, payload)


WALK_TRADE_SPEAKER_SCHEMA = 35
WALK_TRADE_SPEAKER_PROFILE = 'calculated-placed-walk-trade-speaker-closed-progress-v1'


def _walk_trade_speaker_walker_block(walker):
    """Schema 35 walker: closed speaker target plus the market owner."""
    from replay.trade_snapshot import MERCHANT_REGISTRY
    if not isinstance(walker, dict):
        raise PlacedCheckpointError('walk trade speaker walker must be an object')
    _probe = {k: v for k, v in walker.items()
              if k not in ('merchant_person_id', 'merchant_position')}
    lattice = _walker_lattice(_probe)
    merchant_id = walker.get('merchant_person_id')
    merchant_position = walker.get('merchant_position')
    entry = None
    if isinstance(merchant_id, str) and merchant_id:
        for candidate in MERCHANT_REGISTRY.values():
            if (candidate['person_id'] == merchant_id
                    and isinstance(merchant_position, (list, tuple))
                    and tuple(candidate['position'])
                    == tuple(merchant_position)):
                entry = candidate
                break
    target = walker.get('target')
    if (entry is None or not isinstance(walker.get('level'), str)
            or entry['level'].casefold() != walker['level'].casefold()
            or not isinstance(target, (list, tuple)) or len(target) != 2
            or tuple(target) == tuple(entry['position'])
            or not isinstance(walker.get('start'), (list, tuple))
            or len(walker['start']) != 2
            or not all(isinstance(v, int) and not isinstance(v, bool)
                       and v >= 0 for v in walker['start'])):
        raise PlacedCheckpointError(
            'walk trade speaker walker identity is unsupported')
    target = [_u32(target[0], 'walk trade speaker target x'),
              _u32(target[1], 'walk trade speaker target y')]
    merchant_position = [
        _u32(merchant_position[0], 'walk trade speaker merchant x'),
        _u32(merchant_position[1], 'walk trade speaker merchant y')]
    x = _u32(walker['x'], 'walk trade speaker walker x')
    y = _u32(walker['y'], 'walk trade speaker walker y')
    if _u32(walker['step'], 'walk trade speaker walker step') != 12:
        raise PlacedCheckpointError('walk trade speaker walker step must be 12')
    start = [int(walker['start'][0]), int(walker['start'][1])]
    if not _walker_on_lattice(x, y, start, lattice):
        raise PlacedCheckpointError(
            'walk trade speaker walker is off the 12px lattice')
    return {'level': walker['level'], 'target': target,
            'merchant_person_id': merchant_id,
            'merchant_position': merchant_position,
            'start': start, 'x': x, 'y': y, 'step': 12,
            **_walker_lattice_tail(lattice, walker)}


def _walk_trade_speaker_base_payload(document):
    base = dict(document)
    base.pop('walker', None)
    base.pop('entry', None)
    base['schema'] = TRADE_PURCHASE_SCHEMA
    base['profile'] = TRADE_PURCHASE_PROFILE
    return json.dumps(base, sort_keys=True,
                      ensure_ascii=False).encode('utf-8')


def read_walk_trade_speaker_identity(payload):
    """Read the bounded schema-35 identity without installing state."""
    document = _json_loads(payload)
    if (document.get('schema') != WALK_TRADE_SPEAKER_SCHEMA
            or document.get('profile') != WALK_TRADE_SPEAKER_PROFILE):
        raise PlacedCheckpointError(
            'checkpoint is not a walk trade speaker document')
    _walk_trade_speaker_walker_block(document.get('walker'))
    _walk_trade_entry_block(document.get('entry'))
    return read_trade_purchase_identity(
        _walk_trade_speaker_base_payload(document))


def read_walk_trade_speaker_entry(payload):
    """Read the validated packaged entry block of a schema-35 document."""
    document = _json_loads(payload)
    if (document.get('schema') != WALK_TRADE_SPEAKER_SCHEMA
            or document.get('profile') != WALK_TRADE_SPEAKER_PROFILE):
        raise PlacedCheckpointError(
            'checkpoint is not a walk trade speaker document')
    return _walk_trade_entry_block(document.get('entry'))


def encode_walk_trade_speaker_checkpoint(identity, committed, owner, market,
                                         receipt, requests, walker, entry,
                                         resource_blobs, session_values,
                                         evaluation_digest, items_pak, sdb_pak):
    """Schema-33 base plus speaker walker anchor and entry (schema 35)."""
    base = _json_loads(encode_trade_purchase_checkpoint(
        identity, committed, owner, market, receipt, requests, resource_blobs,
        session_values, evaluation_digest, items_pak, sdb_pak))
    base['schema'] = WALK_TRADE_SPEAKER_SCHEMA
    base['profile'] = WALK_TRADE_SPEAKER_PROFILE
    base['walker'] = _walk_trade_speaker_walker_block(walker)
    base['entry'] = _walk_trade_entry_block(entry)
    return json.dumps(base, sort_keys=True,
                      ensure_ascii=False).encode('utf-8')


def decode_walk_trade_speaker_checkpoint(payload, expected_identity,
                                         resource_blobs, expected_session,
                                         evaluation_digest, items_pak, sdb_pak):
    """Strict schema-35 decode; returns trade state plus the walker anchor."""
    document = _json_loads(payload)
    if (document.get('schema') != WALK_TRADE_SPEAKER_SCHEMA
            or document.get('profile') != WALK_TRADE_SPEAKER_PROFILE):
        raise PlacedCheckpointError(
            'checkpoint is not a walk trade speaker document')
    walker = _walk_trade_speaker_walker_block(document.get('walker'))
    entry = _walk_trade_entry_block(document.get('entry'))
    committed, owner, market, receipt, requests = (
        decode_trade_purchase_checkpoint(
            _walk_trade_speaker_base_payload(document), expected_identity,
            resource_blobs, expected_session, evaluation_digest,
            items_pak, sdb_pak))
    return committed, owner, market, receipt, requests, walker, entry


def save_walk_trade_speaker_checkpoint(path, identity, committed, owner, market,
                                       receipt, requests, walker, entry,
                                       resource_blobs, session_values,
                                       evaluation_digest, items_pak, sdb_pak):
    """Write the walk trade-speaker profile atomically."""
    path = resolve_path(path)
    payload = encode_walk_trade_speaker_checkpoint(
        identity, committed, owner, market, receipt, requests, walker, entry,
        resource_blobs, session_values, evaluation_digest,
        items_pak, sdb_pak)
    return _atomic_write(path, payload)


_ENTRY_KEYS = ('name', 'x', 'y', 'direction', 'source_level', 'script_name',
               'target_level')


def _journey_entry_block(entry):
    """The packaged travel entry that placed the session at its current level."""
    _keys(entry, _ENTRY_KEYS, 'entry point')
    for name in ('name', 'source_level', 'script_name', 'target_level'):
        value = entry[name]
        if not isinstance(value, str) or not value or '\x00' in value:
            raise PlacedCheckpointError('entry point %s is invalid' % name)
    return {'name': entry['name'],
            'x': _u32(entry['x'], 'entry point x'),
            'y': _u32(entry['y'], 'entry point y'),
            'direction': _u32(entry['direction'], 'entry point direction'),
            'source_level': entry['source_level'],
            'script_name': entry['script_name'],
            'target_level': entry['target_level']}


def ordered_population(value):
    """Classify an ordered-journey roster: None unknown, () known empty, members known.

    One predicate for the writer and both readers, so the three-way meaning of
    a population cannot drift apart between them.
    """
    if value is None:
        return None
    return tuple(getattr(value, 'members', value))


def _journey_identity_block(identity):
    _keys(identity, ('level', 'target', 'area_key', 'seed', 'entry_point'),
          'identity')
    block = _owner_identity_block({key: identity[key] for key in
                                   ('level', 'target', 'area_key', 'seed')})
    block['entry_point'] = _journey_entry_block(identity['entry_point'])
    return block


def _party_block(members):
    """The live companion roster, as an ordered list of person resources."""
    if isinstance(members, str) or not isinstance(members, (list, tuple)):
        raise PlacedCheckpointError('party members must be a sequence')
    clean = []
    for member in members:
        if not isinstance(member, str) or not member or '\x00' in member:
            raise PlacedCheckpointError('party member is invalid')
        if member in clean:
            raise PlacedCheckpointError('party roster holds a duplicate member')
        clean.append(member)
    return clean


def _orders_block(orders):
    """The bounded stored companion orders: one row per person, sorted.

    A row is exactly {person, policy_code, state_flag}. Nothing else is carried,
    so the checkpoint cannot smuggle an unbounded actor blob, and the persons
    must be distinct because the native stores the pair on one person record.
    """
    if isinstance(orders, (str, bytes)) or not isinstance(orders, (list, tuple)):
        raise PlacedCheckpointError('companion orders must be a sequence')
    clean = []
    seen = set()
    for row in orders:
        if not isinstance(row, dict):
            raise PlacedCheckpointError('a companion order is not an object')
        if set(row) != {'person', 'policy_code', 'state_flag'}:
            raise PlacedCheckpointError(
                'a companion order must carry exactly person, policy_code and state_flag')
        person = row['person']
        if not isinstance(person, str) or not person or '\x00' in person:
            raise PlacedCheckpointError('a companion order person is invalid')
        if person in seen:
            raise PlacedCheckpointError('a companion order repeats a person')
        seen.add(person)
        for name in ('policy_code', 'state_flag'):
            value = row[name]
            if value is None:
                # Absent is DISTINCT from an explicit zero: the native stores
                # None when no flag was ever written for this person.
                continue
            if not isinstance(value, int) or isinstance(value, bool):
                raise PlacedCheckpointError(
                    'a companion order %s is not an integer or null' % name)
            if not 0 <= value <= 0xffffffff:
                raise PlacedCheckpointError(
                    'a companion order %s is outside the supported range' % name)
        if row['policy_code'] is None and row['state_flag'] is None:
            raise PlacedCheckpointError(
                'a companion order carries neither a policy code nor a state flag')
        clean.append({'person': person,
                      'policy_code': (None if row['policy_code'] is None
                                      else int(row['policy_code'])),
                      'state_flag': (None if row['state_flag'] is None
                                     else int(row['state_flag']))})
    clean.sort(key=lambda entry: entry['person'])
    return clean


def encode_companion_checkpoint(identity, committed, members, party_result,
                                resource_blobs, session_values,
                                evaluation_digest, orders=()):
    """Serialize the bounded companion progress: roster, result and closed writes."""
    if party_result is not None and not (
            isinstance(party_result, (int, float))
            and not isinstance(party_result, bool)):
        raise PlacedCheckpointError('party result is not a number')
    return json.dumps({
        'schema': COMPANION_SCHEMA,
        'profile': COMPANION_PROFILE,
        'boundary': 'closed',
        'identity': _owner_identity_block(identity),
        'committed': _owner_committed_block(committed),
        'session': _session_block(session_values),
        'evaluation_sha256': _digest(evaluation_digest),
        'resource_sha256': resource_fingerprints(resource_blobs),
        'party': _party_block(members),
        'party_result': (None if party_result is None else float(party_result)),
        'orders': _orders_block(orders),
    }, sort_keys=True, ensure_ascii=False).encode('utf-8')


def decode_companion_checkpoint(payload, expected_identity, admitted_members,
                                resource_blobs, expected_session,
                                evaluation_digest):
    """Decode the companion profile; only the supported roster states pass."""
    document = _json_loads(payload)
    _keys(document, ('schema', 'profile', 'boundary', 'identity', 'committed',
                     'session', 'evaluation_sha256', 'resource_sha256', 'party',
                     'party_result', 'orders'),
          'checkpoint')
    if document['schema'] != COMPANION_SCHEMA:
        raise PlacedCheckpointError('checkpoint schema %r is not supported'
                                    % document['schema'])
    if document['profile'] != COMPANION_PROFILE:
        raise PlacedCheckpointError('checkpoint profile %r is not supported'
                                    % document['profile'])
    if document['boundary'] != 'closed':
        raise PlacedCheckpointError('checkpoint boundary %r is not supported'
                                    % document['boundary'])
    if document['identity'] != _owner_identity_block(expected_identity):
        raise PlacedCheckpointError('checkpoint identity does not match this target')
    if document['evaluation_sha256'] != _digest(evaluation_digest):
        raise PlacedCheckpointError(
            'checkpoint evaluation snapshot does not match the configured packaged grants')
    if not _resource_identity_matches(document['resource_sha256'], resource_blobs):
        raise PlacedCheckpointError(
            'checkpoint resource identity does not match the configured sources')
    stored_session = _session_block(document['session'])
    expected_block = _session_block(expected_session)
    for key in _SESSION_KEYS:
        left, right = stored_session[key], expected_block[key]
        if isinstance(left, dict) or isinstance(right, dict):
            if left != right:
                raise PlacedCheckpointError(
                    'checkpoint session %r does not match this session' % key)
        elif not _session_value_matches(stored_session, key, left, right):
            raise PlacedCheckpointError(
                'checkpoint session %r does not match this session' % key)
    committed = document['committed']
    if not isinstance(committed, dict):
        raise PlacedCheckpointError('committed overrides must be an object')
    for name, value in committed.items():
        if not isinstance(name, str) or not name:
            raise PlacedCheckpointError('committed override name is invalid')
        if not isinstance(value, (int, float)) or isinstance(value, bool):
            raise PlacedCheckpointError('committed override %r is not a number' % name)
    members = _party_block(document['party'])
    admitted = list(admitted_members)
    if members not in (admitted, []):
        raise PlacedCheckpointError(
            'checkpoint party %r is not the admitted roster or its removal' % (members,))
    party_result = document['party_result']
    if party_result is not None and not (
            isinstance(party_result, (int, float))
            and not isinstance(party_result, bool)):
        raise PlacedCheckpointError('party result is not a number')
    # Coherent with the supported AUTHORED closed population: the removal
    # closes with 3.0 and the reunion with 2.0, and the two never swap.
    if party_result is not None and float(party_result) not in (2.0, 3.0):
        raise PlacedCheckpointError(
            'party result %r is not one of the supported authored closings'
            % party_result)
    if members == [] and party_result is not None and float(party_result) != 3.0:
        raise PlacedCheckpointError(
            'a removed roster cannot carry the reunion party result')
    if members and float(party_result or 0.0) == 3.0:
        raise PlacedCheckpointError(
            'an admitted roster cannot carry the removal party result')
    orders = _orders_block(document['orders'])
    for entry in orders:
        if entry['person'] not in admitted:
            raise PlacedCheckpointError(
                'a companion order names %r, which is not an admitted member'
                % entry['person'])
    return ({name: float(value) for name, value in committed.items()},
            tuple(members),
            None if party_result is None else float(party_result),
            tuple(dict(entry) for entry in orders))



def encode_walker_owner_checkpoint(identity, committed, owner, walker,
                                   resource_blobs, session_values,
                                   evaluation_digest, items_pak, sdb_pak):
    """Owner checkpoints plus the exact PORT_ONLY walker anchor (schema 12)."""
    base = json.loads(encode_owner_checkpoint(
        identity, committed, owner, resource_blobs, session_values,
        evaluation_digest, items_pak, sdb_pak).decode('utf-8'))
    base['schema'] = WALKER_OWNER_SCHEMA
    base['profile'] = WALKER_OWNER_PROFILE
    base['walker'] = _walker_block(walker)
    return json.dumps(base, sort_keys=True, ensure_ascii=False).encode('utf-8')


def _walker_block(walker):
    lattice = _walker_lattice(walker)
    for key in ('x', 'y', 'step'):
        if not isinstance(walker[key], int) or isinstance(walker[key], bool):
            raise PlacedCheckpointError('walker %s is not an integer' % key)
    if walker['step'] != 12:
        raise PlacedCheckpointError('walker step is not the supported 12px lattice')
    if (not isinstance(walker['level'], str) or not walker['level']
            or not isinstance(walker['target'], (list, tuple))
            or len(walker['target']) != 2
            or not all(isinstance(v, int) and not isinstance(v, bool)
                       and v >= 0 for v in walker['target'])
            or not isinstance(walker['start'], (list, tuple))
            or len(walker['start']) != 2
            or not all(isinstance(v, int) and not isinstance(v, bool)
                       and v >= 0 for v in walker['start'])):
        raise PlacedCheckpointError('walker identity values are unsupported')
    if walker['x'] < 0 or walker['y'] < 0:
        raise PlacedCheckpointError('walker position is outside the supported range')
    return {'level': walker['level'], 'target': [int(v) for v in walker['target']],
            'start': [int(v) for v in walker['start']],
            'x': walker['x'], 'y': walker['y'], 'step': 12, **_walker_lattice_tail(lattice, walker)}


def decode_walker_owner_checkpoint(payload, expected_identity, resource_blobs,
                                   expected_session, evaluation_digest,
                                   items_pak, sdb_pak):
    """Strict schema-12 decode; returns (committed, owner, walker)."""
    document = _json_loads(payload)
    _keys(document, ('schema', 'profile', 'boundary', 'identity', 'committed',
                     'session', 'evaluation_sha256', 'resource_sha256', 'owner',
                     'walker'), 'checkpoint')
    if document['schema'] != WALKER_OWNER_SCHEMA or document['profile'] != WALKER_OWNER_PROFILE:
        raise PlacedCheckpointError('checkpoint is not the walker owner profile')
    walker = _walker_block(document['walker'])
    owner_payload = {k: v for k, v in document.items() if k != 'walker'}
    owner_payload['schema'] = OWNER_SCHEMA
    owner_payload['profile'] = OWNER_PROFILE
    _doc, committed, owner = _decode_owner_document(
        json.dumps(owner_payload, sort_keys=True, ensure_ascii=False).encode('utf-8'),
        expected_identity, resource_blobs, expected_session, evaluation_digest,
        items_pak, sdb_pak)
    return committed, owner, walker



def read_walker_position(payload):
    """Read only the strict schema-12 walker identity block for context adoption."""
    document = _json_loads(payload)
    _keys(document, ('schema', 'profile', 'boundary', 'identity', 'committed',
                     'session', 'evaluation_sha256', 'resource_sha256', 'owner',
                     'walker'), 'checkpoint')
    if document['schema'] != WALKER_OWNER_SCHEMA or document['profile'] != WALKER_OWNER_PROFILE:
        raise PlacedCheckpointError('checkpoint is not the walker owner profile')
    return _walker_block(document['walker'])



def encode_walker_companion_checkpoint(identity, committed, members,
                                       party_result, walker, resource_blobs,
                                       session_values, evaluation_digest,
                                       orders=()):
    """Companion schema8 state plus the exact walker anchor (schema 13)."""
    base = json.loads(encode_companion_checkpoint(
        identity, committed, members, party_result, resource_blobs,
        session_values, evaluation_digest, orders=orders).decode('utf-8'))
    base['schema'] = WALKER_COMPANION_SCHEMA
    base['profile'] = WALKER_COMPANION_PROFILE
    base['walker'] = _walker_block(walker)
    return json.dumps(base, sort_keys=True, ensure_ascii=False).encode('utf-8')


def decode_walker_companion_checkpoint(payload, expected_identity,
                                       admitted_members, resource_blobs,
                                       expected_session, evaluation_digest):
    """Strict schema-13 decode; returns companion state plus walker."""
    document = _json_loads(payload)
    _keys(document, ('schema', 'profile', 'boundary', 'identity', 'committed',
                     'session', 'evaluation_sha256', 'resource_sha256', 'party',
                     'party_result', 'orders', 'walker'), 'checkpoint')
    if document['schema'] != WALKER_COMPANION_SCHEMA or document['profile'] != WALKER_COMPANION_PROFILE:
        raise PlacedCheckpointError('checkpoint is not the walker companion profile')
    walker = _walker_block(document['walker'])
    companion_payload = {k: v for k, v in document.items() if k != 'walker'}
    companion_payload['schema'] = COMPANION_SCHEMA
    companion_payload['profile'] = COMPANION_PROFILE
    committed, members, party_result, orders = decode_companion_checkpoint(
        json.dumps(companion_payload, sort_keys=True,
                   ensure_ascii=False).encode('utf-8'),
        expected_identity, admitted_members, resource_blobs,
        expected_session, evaluation_digest)
    return committed, members, party_result, orders, walker


def read_walker_companion_position(payload):
    document = _json_loads(payload)
    _keys(document, ('schema', 'profile', 'boundary', 'identity', 'committed',
                     'session', 'evaluation_sha256', 'resource_sha256', 'party',
                     'party_result', 'orders', 'walker'), 'checkpoint')
    if document['schema'] != WALKER_COMPANION_SCHEMA or document['profile'] != WALKER_COMPANION_PROFILE:
        raise PlacedCheckpointError('checkpoint is not the walker companion profile')
    return _walker_block(document['walker'])


def save_walker_companion_checkpoint(path, identity, committed, members,
                                     party_result, walker, resource_blobs,
                                     session_values, evaluation_digest,
                                     orders=()):
    payload = encode_walker_companion_checkpoint(
        identity, committed, members, party_result, walker, resource_blobs,
        session_values, evaluation_digest, orders=orders)
    return _atomic_write(resolve_path(path), payload)


def save_walker_owner_checkpoint(path, identity, committed, owner, walker,
                                 resource_blobs, session_values,
                                 evaluation_digest, items_pak, sdb_pak):
    payload = encode_walker_owner_checkpoint(
        identity, committed, owner, walker, resource_blobs, session_values,
        evaluation_digest, items_pak, sdb_pak)
    return _atomic_write(resolve_path(path), payload)
    return len(payload)


def save_companion_checkpoint(path, identity, committed, members, party_result,
                              resource_blobs, session_values,
                              evaluation_digest, orders=()):
    """Write atomically: a failure leaves any previous file untouched."""
    path = resolve_path(path)
    payload = encode_companion_checkpoint(identity, committed, members,
                                          party_result, resource_blobs,
                                          session_values, evaluation_digest,
                                          orders=orders)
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


def _script_owners_block(ledger, sdb_pak):
    """The ordered non-Hero item moves this run applied.

    A row is a packaged technical item name and a finite non-negative amount;
    the name must exist in the packaged table, so a document cannot invent one.
    """
    from inventory import technical_item_references

    if not isinstance(ledger, dict):
        raise PlacedCheckpointError('script owners must be an object')
    try:
        references = technical_item_references(
            sdb_pak.read(r'sdb\items\tech_names.sdb'))
    except (KeyError, OSError, ValueError) as error:
        raise PlacedCheckpointError(
            'packaged technical item names are unavailable') from error
    names = {name.upper(): name for name in references}
    block = {}
    for person, rows in ledger.items():
        if not isinstance(person, str) or not person or '\x00' in person:
            raise PlacedCheckpointError('script owner name is invalid')
        if person == 'Hero':
            raise PlacedCheckpointError(
                'the Hero owner has its own supported block')
        if not isinstance(rows, dict) or not rows:
            raise PlacedCheckpointError('script owner rows are missing')
        encoded = {}
        for reference, amount in rows.items():
            if not isinstance(reference, str) or not reference:
                raise PlacedCheckpointError('script owner item name is invalid')
            canonical = names.get(reference.upper())
            if canonical is None:
                raise PlacedCheckpointError(
                    'script owner item %r is not packaged' % reference)
            if canonical in encoded:
                raise PlacedCheckpointError(
                    'script owner item %r is duplicated' % canonical)
            if (not isinstance(amount, (int, float)) or isinstance(amount, bool)
                    or amount != int(amount) or amount < 0):
                raise PlacedCheckpointError(
                    'script owner amount is not a non-negative integer')
            encoded[canonical] = int(amount)
        block[person] = encoded
    return block


def _decode_script_owners_block(block, sdb_pak):
    return {person: dict(rows)
            for person, rows in _script_owners_block(block, sdb_pak).items()}


ORDERED_JOURNEY_SCHEMA = 6
# The one supported order-bearing journey: orders are authored at l2_2_1, the
# live owner is ABSENT at the destination, and the destination roster authority
# is unknown rather than empty. Absence is explicit in the document.
ORDERED_JOURNEY_PROFILE = 'calculated-placed-hero-ordered-journey-closed-progress-v2'


ORDERED_RETURN_SCHEMA = 7
# The supported RETURNED population: the same stored orders, now at the companion
# level with its admitted roster KNOWN. Membership is a recorded value here, not
# an unknown one, and the owner is still absent.
ORDERED_RETURN_PROFILE = 'calculated-placed-hero-ordered-return-closed-progress-v3'


def encode_ordered_return_checkpoint(identity, committed, resource_blobs,
                                     session_values, evaluation_digest, orders,
                                     party_members):
    """Serialize one closed RETURNED journey that holds stored orders and a roster."""
    document = {
        'schema': ORDERED_RETURN_SCHEMA,
        'profile': ORDERED_RETURN_PROFILE,
        'boundary': 'closed',
        'identity': _journey_identity_block(identity),
        'committed': _owner_committed_block(committed),
        'session': _session_block(session_values),
        'evaluation_sha256': _digest(evaluation_digest),
        'resource_sha256': resource_fingerprints(resource_blobs),
        'owner': None,
        'party': [str(member) for member in party_members],
        'orders': _orders_block(orders),
    }
    return json.dumps(document, sort_keys=True,
                      ensure_ascii=False).encode('utf-8')


def read_ordered_return_identity(payload):
    """Structural read of the ordered return identity; no resource comparison."""
    document = _json_loads(payload)
    _keys(document, ('schema', 'profile', 'boundary', 'identity', 'committed',
                     'session', 'evaluation_sha256', 'resource_sha256', 'owner',
                     'party', 'orders'), 'checkpoint')
    if document['schema'] != ORDERED_RETURN_SCHEMA:
        raise PlacedCheckpointError('checkpoint schema %r is not supported'
                                    % document['schema'])
    if document['profile'] != ORDERED_RETURN_PROFILE:
        raise PlacedCheckpointError('checkpoint profile %r is not supported'
                                    % document['profile'])
    if document['boundary'] != 'closed':
        raise PlacedCheckpointError('checkpoint boundary %r is not supported'
                                    % document['boundary'])
    return _journey_identity_block(document['identity'])


def decode_ordered_return_checkpoint(payload, expected_identity, admitted_members,
                                     resource_blobs, expected_session,
                                     evaluation_digest):
    """Decode the returned journey against the route AND the known roster."""
    document = _json_loads(payload)
    read_ordered_return_identity(payload)
    if document['identity'] != _journey_identity_block(expected_identity):
        raise PlacedCheckpointError(
            'checkpoint journey identity does not match the reconstructed route')
    if document['evaluation_sha256'] != _digest(evaluation_digest):
        raise PlacedCheckpointError(
            'checkpoint evaluation snapshot does not match the configured packaged grants')
    if not _resource_identity_matches(document['resource_sha256'], resource_blobs):
        raise PlacedCheckpointError(
            'checkpoint resource identity does not match the configured sources')
    stored_session = _session_block(document['session'])
    expected_block = _session_block(expected_session)
    for key in _SESSION_KEYS:
        left, right = stored_session[key], expected_block[key]
        if isinstance(left, dict) or isinstance(right, dict):
            if left != right:
                raise PlacedCheckpointError(
                    'checkpoint session %r does not match this session' % key)
        elif not _session_value_matches(stored_session, key, left, right):
            raise PlacedCheckpointError(
                'checkpoint session %r does not match this session' % key)
    if document['owner'] is not None:
        raise PlacedCheckpointError(
            'this checkpoint must record owner absence, not an owner')
    if document['committed']:
        raise PlacedCheckpointError(
            'the ordered return records the closed empty committed population')
    admitted = ordered_population(admitted_members) or ()
    if not admitted:
        raise PlacedCheckpointError(
            'the ordered return records the admitted roster and cannot remain '
            'representable without one')
    stored_party = document['party']
    if (not isinstance(stored_party, list)
            or any(not isinstance(member, str) for member in stored_party)):
        raise PlacedCheckpointError('the ordered return party is invalid')
    if tuple(stored_party) != admitted:
        raise PlacedCheckpointError(
            'the ordered return roster is not the admitted roster')
    committed = _owner_committed_block(document['committed'])
    orders = _orders_block(document['orders'])
    for row in orders:
        if row['person'] not in admitted:
            raise PlacedCheckpointError(
                'a stored order names a person who is not an admitted member')
    return committed, tuple(stored_party), orders


def save_ordered_return_checkpoint(path, identity, committed, resource_blobs,
                                   session_values, evaluation_digest, orders,
                                   admitted_members):
    """Write the ordered return profile atomically, after checking the roster."""
    admitted = () if admitted_members is None else tuple(admitted_members)
    if not admitted:
        raise PlacedCheckpointError('the ordered return requires an admitted roster')
    for row in orders:
        if row['person'] not in admitted:
            raise PlacedCheckpointError(
                'a stored order names a person who is not an admitted member')
    path = resolve_path(path)
    payload = encode_ordered_return_checkpoint(
        identity, committed, resource_blobs, session_values,
        evaluation_digest, orders, admitted)
    directory = os.path.dirname(os.path.abspath(path))
    os.makedirs(directory, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix='.placed-ordered-return-checkpoint-',
                                     suffix='.tmp', dir=directory)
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


def encode_ordered_journey_checkpoint(identity, committed, resource_blobs,
                                      session_values, evaluation_digest, orders):
    """Serialize one closed DESTINATION journey that still holds stored orders."""
    document = {
        'schema': ORDERED_JOURNEY_SCHEMA,
        'profile': ORDERED_JOURNEY_PROFILE,
        'boundary': 'closed',
        'identity': _journey_identity_block(identity),
        'committed': _owner_committed_block(committed),
        'session': _session_block(session_values),
        'evaluation_sha256': _digest(evaluation_digest),
        'resource_sha256': resource_fingerprints(resource_blobs),
        # Owner ABSENCE is a value, never a missing key and never an empty owner.
        'owner': None,
        'orders': _orders_block(orders),
    }
    return json.dumps(document, sort_keys=True,
                      ensure_ascii=False).encode('utf-8')


def decode_ordered_journey_checkpoint(payload, expected_identity, admitted_members,
                                      resource_blobs, expected_session,
                                      evaluation_digest):
    """Decode the ordered journey against the route context AND the order authority."""
    document = _json_loads(payload)
    _keys(document, ('schema', 'profile', 'boundary', 'identity', 'committed',
                     'session', 'evaluation_sha256', 'resource_sha256', 'owner',
                     'orders'), 'checkpoint')
    if document['schema'] != ORDERED_JOURNEY_SCHEMA:
        raise PlacedCheckpointError('checkpoint schema %r is not supported'
                                    % document['schema'])
    if document['profile'] != ORDERED_JOURNEY_PROFILE:
        raise PlacedCheckpointError('checkpoint profile %r is not supported'
                                    % document['profile'])
    if document['boundary'] != 'closed':
        raise PlacedCheckpointError('checkpoint boundary %r is not supported'
                                    % document['boundary'])
    if document['identity'] != _journey_identity_block(expected_identity):
        raise PlacedCheckpointError(
            'checkpoint journey identity does not match the reconstructed route')
    if document['evaluation_sha256'] != _digest(evaluation_digest):
        raise PlacedCheckpointError(
            'checkpoint evaluation snapshot does not match the configured packaged grants')
    if not _resource_identity_matches(document['resource_sha256'], resource_blobs):
        raise PlacedCheckpointError(
            'checkpoint resource identity does not match the configured sources')
    stored_session = _session_block(document['session'])
    expected_block = _session_block(expected_session)
    for key in _SESSION_KEYS:
        left, right = stored_session[key], expected_block[key]
        if isinstance(left, dict) or isinstance(right, dict):
            if left != right:
                raise PlacedCheckpointError(
                    'checkpoint session %r does not match this session' % key)
        elif not _session_value_matches(stored_session, key, left, right):
            raise PlacedCheckpointError(
                'checkpoint session %r does not match this session' % key)
    if document['owner'] is not None:
        raise PlacedCheckpointError(
            'this checkpoint must record owner absence, not an owner')
    if document['committed']:
        raise PlacedCheckpointError(
            'the ordered journey records the closed empty committed population')
    committed = _owner_committed_block(document['committed'])
    orders = _orders_block(document['orders'])
    # `admitted_members` is the ORDER AUTHORITY here, not a destination roster:
    # the journey form records an unknown roster and installs one. Its
    # known/unknown boundary is enforced on the writer side and by the return
    # form; refusing here would reject every legitimate journey load, because
    # the authority at the companion point always holds the admitted member.
    admitted = ordered_population(admitted_members) or ()
    for row in orders:
        if row['person'] not in admitted:
            raise PlacedCheckpointError(
                'a stored order names a person who is not an admitted member')
    return committed, orders


def _scalar_return_committed_block(committed):
    """The exact authored returned scalar; no arbitrary/no-owner widening."""
    if not isinstance(committed, dict):
        raise PlacedCheckpointError('scalar-return committed overrides must be an object')
    if set(committed) != set(SCALAR_RETURN_COMMITTED):
        raise PlacedCheckpointError(
            'scalar-return committed overrides are not the authored state')
    for name, value in committed.items():
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise PlacedCheckpointError(
                'scalar-return override %r is not a number' % name)
        if float(value) != SCALAR_RETURN_COMMITTED[name]:
            raise PlacedCheckpointError(
                'scalar-return committed overrides are not the authored state')
    return {name: float(value) for name, value in committed.items()}


def _scalar_return_identity_block(identity):
    block = _journey_identity_block(identity)
    expected = dict(SCALAR_RETURN_POINT)
    expected['entry_point'] = dict(SCALAR_RETURN_ENTRY)
    if block != expected:
        raise PlacedCheckpointError(
            'scalar-return identity is not the bounded returned P55 context')
    return block


def _joint_return_identity_block(identity):
    block = _journey_identity_block(identity)
    expected = dict(JOINT_RETURN_POINT)
    expected['entry_point'] = dict(JOINT_RETURN_ENTRY)
    if block != expected:
        raise PlacedCheckpointError(
            'joint scalar/order identity is not the bounded companion return')
    return block


def _joint_return_blocks(committed, party, orders):
    if _scalar_return_committed_block(committed) != JOINT_RETURN_COMMITTED:
        raise PlacedCheckpointError(
            'joint scalar/order committed overrides are not the authored state')
    members = _party_block(party)
    if tuple(members) != JOINT_RETURN_PARTY:
        raise PlacedCheckpointError(
            'joint scalar/order party is not the admitted Zemfira roster')
    clean_orders = _orders_block(orders)
    if clean_orders not in JOINT_RETURN_ORDER_CHOICES:
        raise PlacedCheckpointError(
            'joint scalar/order stored order is not code0/flag1 or code1/flag1 for Zemfira')
    return ({name: float(value) for name, value in JOINT_RETURN_COMMITTED.items()},
            members, clean_orders)


def read_joint_return_identity(payload):
    document = _json_loads(payload)
    _keys(document, ('schema', 'profile', 'boundary', 'identity', 'committed',
                     'session', 'evaluation_sha256', 'resource_sha256',
                     'owner', 'party', 'party_result', 'policy_result',
                     'orders', 'script_owners', 'quest_requests'),
          'checkpoint')
    if document['schema'] != JOINT_RETURN_SCHEMA:
        raise PlacedCheckpointError('checkpoint schema %r is not supported'
                                    % document['schema'])
    if document['profile'] != JOINT_RETURN_PROFILE:
        raise PlacedCheckpointError('checkpoint profile %r is not supported'
                                    % document['profile'])
    if document['boundary'] != 'closed':
        raise PlacedCheckpointError('checkpoint boundary %r is not supported'
                                    % document['boundary'])
    return _journey_identity_block(document['identity'])


def encode_joint_return_checkpoint(identity, committed, party, orders,
                                   resource_blobs, session_values,
                                   evaluation_digest):
    committed, members, clean_orders = _joint_return_blocks(
        committed, party, orders)
    document = {
        'schema': JOINT_RETURN_SCHEMA,
        'profile': JOINT_RETURN_PROFILE,
        'boundary': 'closed',
        'identity': _joint_return_identity_block(identity),
        'committed': committed,
        'session': _session_block(session_values),
        'evaluation_sha256': _digest(evaluation_digest),
        'resource_sha256': resource_fingerprints(resource_blobs),
        'owner': None,
        'party': members,
        'party_result': None,
        'policy_result': None,
        'orders': clean_orders,
        'script_owners': {},
        'quest_requests': [],
    }
    return json.dumps(document, sort_keys=True,
                      ensure_ascii=False).encode('utf-8')


def decode_joint_return_checkpoint(payload, expected_identity, resource_blobs,
                                   expected_session, evaluation_digest):
    document = _json_loads(payload)
    _keys(document, ('schema', 'profile', 'boundary', 'identity', 'committed',
                     'session', 'evaluation_sha256', 'resource_sha256',
                     'owner', 'party', 'party_result', 'policy_result',
                     'orders', 'script_owners', 'quest_requests'),
          'checkpoint')
    if document['schema'] != JOINT_RETURN_SCHEMA:
        raise PlacedCheckpointError('checkpoint schema %r is not supported'
                                    % document['schema'])
    if document['profile'] != JOINT_RETURN_PROFILE:
        raise PlacedCheckpointError('checkpoint profile %r is not supported'
                                    % document['profile'])
    if document['boundary'] != 'closed':
        raise PlacedCheckpointError('checkpoint boundary %r is not supported'
                                    % document['boundary'])
    if document['identity'] != _joint_return_identity_block(expected_identity):
        raise PlacedCheckpointError(
            'checkpoint joint identity does not match the reconstructed route')
    if document['evaluation_sha256'] != _digest(evaluation_digest):
        raise PlacedCheckpointError(
            'checkpoint evaluation snapshot does not match configured grants')
    if not _resource_identity_matches(document['resource_sha256'], resource_blobs):
        raise PlacedCheckpointError(
            'checkpoint resource identity does not match configured sources')
    stored_session = _session_block(document['session'])
    expected_block = _session_block(expected_session)
    for key in _SESSION_KEYS:
        left, right = stored_session[key], expected_block[key]
        if isinstance(left, dict) or isinstance(right, dict):
            if left != right:
                raise PlacedCheckpointError(
                    'checkpoint session %r does not match this session' % key)
        elif not _session_value_matches(stored_session, key, left, right):
            raise PlacedCheckpointError(
                'checkpoint session %r does not match this session' % key)
    if document['owner'] is not None:
        raise PlacedCheckpointError(
            'the joint scalar/order checkpoint must record owner absence')
    if document['party_result'] is not None or document['policy_result'] is not None:
        raise PlacedCheckpointError(
            'the joint scalar/order checkpoint cannot carry transient results')
    if document['script_owners'] != {}:
        raise PlacedCheckpointError(
            'the joint scalar/order checkpoint cannot carry script-person moves')
    if document['quest_requests'] != []:
        raise PlacedCheckpointError(
            'the joint scalar/order checkpoint cannot carry quest requests')
    committed, members, orders = _joint_return_blocks(
        document['committed'], document['party'], document['orders'])
    return committed, tuple(members), orders


def read_scalar_return_identity(payload):
    """Structural read of the scalar-return identity; no resource comparison."""
    document = _json_loads(payload)
    _keys(document, ('schema', 'profile', 'boundary', 'identity', 'committed',
                     'session', 'evaluation_sha256', 'resource_sha256',
                     'owner', 'party', 'party_result', 'policy_result',
                     'orders', 'quest_requests', 'script_owners'),
          'checkpoint')
    if document['schema'] != SCALAR_RETURN_SCHEMA:
        raise PlacedCheckpointError('checkpoint schema %r is not supported'
                                    % document['schema'])
    if document['profile'] != SCALAR_RETURN_PROFILE:
        raise PlacedCheckpointError('checkpoint profile %r is not supported'
                                    % document['profile'])
    if document['boundary'] != 'closed':
        raise PlacedCheckpointError('checkpoint boundary %r is not supported'
                                    % document['boundary'])
    return _journey_identity_block(document['identity'])


def encode_scalar_return_checkpoint(identity, committed, resource_blobs,
                                    session_values, evaluation_digest):
    document = {
        'schema': SCALAR_RETURN_SCHEMA,
        'profile': SCALAR_RETURN_PROFILE,
        'boundary': 'closed',
        'identity': _scalar_return_identity_block(identity),
        'committed': _scalar_return_committed_block(committed),
        'session': _session_block(session_values),
        'evaluation_sha256': _digest(evaluation_digest),
        'resource_sha256': resource_fingerprints(resource_blobs),
        'owner': None,
        'party': None,
        'party_result': None,
        'policy_result': None,
        'orders': [],
        'quest_requests': [],
        'script_owners': {},
    }
    return json.dumps(document, sort_keys=True,
                      ensure_ascii=False).encode('utf-8')


def decode_scalar_return_checkpoint(payload, expected_identity, resource_blobs,
                                    expected_session, evaluation_digest):
    document = _json_loads(payload)
    _keys(document, ('schema', 'profile', 'boundary', 'identity', 'committed',
                     'session', 'evaluation_sha256', 'resource_sha256',
                     'owner', 'party', 'party_result', 'policy_result',
                     'orders', 'quest_requests', 'script_owners'),
          'checkpoint')
    if document['schema'] != SCALAR_RETURN_SCHEMA:
        raise PlacedCheckpointError('checkpoint schema %r is not supported'
                                    % document['schema'])
    if document['profile'] != SCALAR_RETURN_PROFILE:
        raise PlacedCheckpointError('checkpoint profile %r is not supported'
                                    % document['profile'])
    if document['boundary'] != 'closed':
        raise PlacedCheckpointError('checkpoint boundary %r is not supported'
                                    % document['boundary'])
    if document['identity'] != _scalar_return_identity_block(expected_identity):
        raise PlacedCheckpointError(
            'checkpoint scalar-return identity does not match the reconstructed route')
    if document['evaluation_sha256'] != _digest(evaluation_digest):
        raise PlacedCheckpointError(
            'checkpoint evaluation snapshot does not match the configured packaged grants')
    if not _resource_identity_matches(document['resource_sha256'], resource_blobs):
        raise PlacedCheckpointError(
            'checkpoint resource identity does not match the configured sources')
    stored_session = _session_block(document['session'])
    expected_block = _session_block(expected_session)
    for key in _SESSION_KEYS:
        left, right = stored_session[key], expected_block[key]
        if isinstance(left, dict) or isinstance(right, dict):
            if left != right:
                raise PlacedCheckpointError(
                    'checkpoint session %r does not match this session' % key)
        elif not _session_value_matches(stored_session, key, left, right):
            raise PlacedCheckpointError(
                'checkpoint session %r does not match this session' % key)
    committed = _scalar_return_committed_block(document['committed'])
    if document['owner'] is not None:
        raise PlacedCheckpointError(
            'the scalar-return checkpoint must record owner absence')
    if document['party'] is not None:
        raise PlacedCheckpointError(
            'the scalar-return checkpoint must record unknown membership')
    if document['party_result'] is not None or document['policy_result'] is not None:
        raise PlacedCheckpointError(
            'the scalar-return checkpoint cannot carry a party/policy result')
    if document['orders'] != []:
        raise PlacedCheckpointError(
            'the scalar-return checkpoint cannot carry stored ally orders')
    if document['quest_requests'] != []:
        raise PlacedCheckpointError(
            'the scalar-return checkpoint cannot carry quest requests')
    if document['script_owners'] != {}:
        raise PlacedCheckpointError(
            'the scalar-return checkpoint cannot carry script-person item moves')
    return committed


def encode_journey_checkpoint(identity, committed, owner, resource_blobs,
                              session_values, evaluation_digest, items_pak, sdb_pak,
                              script_owners=None):
    """Serialize one closed destination journey document.

    The identity additionally carries the packaged travel entry, so a reader can
    reconstruct the bounded route instead of trusting a caller-selected level.
    """
    document = {
        'schema': JOURNEY_SCHEMA,
        'profile': JOURNEY_PROFILE,
        'boundary': 'closed',
        'identity': _journey_identity_block(identity),
        'committed': _owner_committed_block(committed),
        'session': _session_block(session_values),
        'evaluation_sha256': _digest(evaluation_digest),
        'resource_sha256': resource_fingerprints(resource_blobs),
        'owner': _owner_block(owner, items_pak, sdb_pak),
        'script_owners': _script_owners_block(script_owners or {}, sdb_pak),
    }
    return json.dumps(document, sort_keys=True,
                      ensure_ascii=False).encode('utf-8')


def read_payload(path):
    """Resolve, bound and return the raw checkpoint bytes."""
    path = resolve_path(path)
    with open(path, 'rb') as stream:
        payload = stream.read(MAX_CHECKPOINT_BYTES + 1)
    if len(payload) > MAX_CHECKPOINT_BYTES:
        raise PlacedCheckpointError('checkpoint exceeds the bounded size')
    return payload


def document_profile(payload):
    """The declared profile of a parsed checkpoint, before any profile decode."""
    document = _json_loads(payload)
    schema = document.get('schema')
    profile = document.get('profile')
    if not isinstance(schema, int) or isinstance(schema, bool) or not isinstance(profile, str):
        raise PlacedCheckpointError('checkpoint schema/profile is missing')
    return profile


def read_ordered_journey_identity(payload):
    """Structural read of the ordered journey identity; no resource comparison."""
    document = _json_loads(payload)
    _keys(document, ('schema', 'profile', 'boundary', 'identity', 'committed',
                     'session', 'evaluation_sha256', 'resource_sha256', 'owner',
                     'orders'), 'checkpoint')
    if document['schema'] != ORDERED_JOURNEY_SCHEMA:
        raise PlacedCheckpointError('checkpoint schema %r is not supported'
                                    % document['schema'])
    if document['profile'] != ORDERED_JOURNEY_PROFILE:
        raise PlacedCheckpointError('checkpoint profile %r is not supported'
                                    % document['profile'])
    if document['boundary'] != 'closed':
        raise PlacedCheckpointError('checkpoint boundary %r is not supported'
                                    % document['boundary'])
    return _journey_identity_block(document['identity'])


def read_journey_identity(payload):
    """Structural read of the journey identity; no resource comparison here."""
    document = _json_loads(payload)
    _keys(document, ('schema', 'profile', 'boundary', 'identity', 'committed',
                     'session', 'evaluation_sha256', 'resource_sha256', 'owner',
                     'script_owners'),
          'checkpoint')
    if document['schema'] != JOURNEY_SCHEMA:
        raise PlacedCheckpointError('checkpoint schema %r is not supported'
                                    % document['schema'])
    if document['profile'] != JOURNEY_PROFILE:
        raise PlacedCheckpointError('checkpoint profile %r is not supported'
                                    % document['profile'])
    if document['boundary'] != 'closed':
        raise PlacedCheckpointError('checkpoint boundary %r is not supported'
                                    % document['boundary'])
    return _journey_identity_block(document['identity'])


def decode_journey_checkpoint(payload, expected_identity, resource_blobs,
                              expected_session, evaluation_digest, items_pak, sdb_pak):
    """Decode the journey profile against the RECONSTRUCTED route context."""
    document = _json_loads(payload)
    _keys(document, ('schema', 'profile', 'boundary', 'identity', 'committed',
                     'session', 'evaluation_sha256', 'resource_sha256', 'owner',
                     'script_owners'),
          'checkpoint')
    if document['schema'] != JOURNEY_SCHEMA:
        raise PlacedCheckpointError('checkpoint schema %r is not supported'
                                    % document['schema'])
    if document['profile'] != JOURNEY_PROFILE:
        raise PlacedCheckpointError('checkpoint profile %r is not supported'
                                    % document['profile'])
    if document['boundary'] != 'closed':
        raise PlacedCheckpointError('checkpoint boundary %r is not supported'
                                    % document['boundary'])
    if document['identity'] != _journey_identity_block(expected_identity):
        raise PlacedCheckpointError(
            'checkpoint journey identity does not match the reconstructed route')
    if document['evaluation_sha256'] != _digest(evaluation_digest):
        raise PlacedCheckpointError(
            'checkpoint evaluation snapshot does not match the configured packaged grants')
    if not _resource_identity_matches(document['resource_sha256'], resource_blobs):
        raise PlacedCheckpointError(
            'checkpoint resource identity does not match the configured sources')
    stored_session = _session_block(document['session'])
    expected_block = _session_block(expected_session)
    for key in _SESSION_KEYS:
        left, right = stored_session[key], expected_block[key]
        if isinstance(left, dict) or isinstance(right, dict):
            if left != right:
                raise PlacedCheckpointError(
                    'checkpoint session %r does not match this session' % key)
        elif not _session_value_matches(stored_session, key, left, right):
            raise PlacedCheckpointError(
                'checkpoint session %r does not match this session' % key)
    committed = document['committed']
    if not isinstance(committed, dict):
        raise PlacedCheckpointError('committed overrides must be an object')
    for name, value in committed.items():
        if not isinstance(name, str) or not name:
            raise PlacedCheckpointError('committed override name is invalid')
        if not isinstance(value, (int, float)) or isinstance(value, bool):
            raise PlacedCheckpointError('committed override %r is not a number' % name)
    owner = _decode_owner_block(document['owner'], items_pak, sdb_pak)
    script_owners = _decode_script_owners_block(
        document['script_owners'], sdb_pak)
    return ({name: float(value) for name, value in committed.items()}, owner,
            script_owners)


def save_ordered_journey_checkpoint(path, identity, committed, resource_blobs,
                                    session_values, evaluation_digest, orders,
                                    admitted_members):
    """Write the ordered journey profile atomically, after checking order authority."""
    admitted = () if admitted_members is None else tuple(admitted_members)
    for row in orders:
        if row['person'] not in admitted:
            raise PlacedCheckpointError(
                'a stored order names a person who is not an admitted member')
    path = resolve_path(path)
    payload = encode_ordered_journey_checkpoint(
        identity, committed, resource_blobs, session_values,
        evaluation_digest, orders)
    directory = os.path.dirname(os.path.abspath(path))
    os.makedirs(directory, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix='.placed-ordered-journey-checkpoint-',
                                     suffix='.tmp', dir=directory)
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


def save_joint_return_checkpoint(path, identity, committed, party, orders,
                                  resource_blobs, session_values,
                                  evaluation_digest):
    path = resolve_path(path)
    payload = encode_joint_return_checkpoint(
        identity, committed, party, orders, resource_blobs, session_values,
        evaluation_digest)
    directory = os.path.dirname(os.path.abspath(path))
    os.makedirs(directory, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix='.placed-joint-return-checkpoint-',
                                     suffix='.tmp', dir=directory)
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


def save_scalar_return_checkpoint(path, identity, committed, resource_blobs,
                                  session_values, evaluation_digest):
    """Write the bounded scalar-return profile atomically."""
    path = resolve_path(path)
    payload = encode_scalar_return_checkpoint(
        identity, committed, resource_blobs, session_values, evaluation_digest)
    directory = os.path.dirname(os.path.abspath(path))
    os.makedirs(directory, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix='.placed-scalar-return-checkpoint-',
                                     suffix='.tmp', dir=directory)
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



FAREWELL_SCHEMA = 14
FAREWELL_PROFILE = 'calculated-placed-farewell-closed-progress-v1'
FAREWELL_POINT = {'level': 'l1_3', 'target': [284, 68],
                  'area_key': 'RL_5', 'seed': 12345}
FAREWELL_COMMITTED = {'Kotar_povtor': 1.0,
                      'L1_Svetlograd_s1_MainQuest': 1.0}
FAREWELL_ITEMS = ((18, 812, 1000, 3221225472, 100000000),
                  (25, 1019, 1, 40, 1))
FAREWELL_REQUESTS = (
    {'command_id': RS_STORYLINE_ENABLE, 'reference': 'road'},
    {'command_id': RS_STAGE_ENABLE, 'reference': 'road',
     'stage_reference': 'road_1'},
)
FAREWELL_ROOT = {
    'key': 482, 'value_word': 0, 'flag_word': 1, 'selector': 255,
    'date_words': [1124, 5, 11], 'children': [483],
    'completed_children': [], 'end_date_words': None,
}


def _farewell_requests_block(requests):
    if not isinstance(requests, (list, tuple)) or len(requests) != 2:
        raise PlacedCheckpointError(
            'the farewell checkpoint needs the exact two carried requests')
    rows = []
    for request in requests:
        if not isinstance(request, dict):
            raise PlacedCheckpointError('farewell request is not an object')
        _keys(request, tuple(FAREWELL_REQUESTS[0]) if request.get('command_id')
              == RS_STORYLINE_ENABLE else tuple(FAREWELL_REQUESTS[1]),
              'farewell request')
        rows.append(dict(request))
    if tuple(rows) != FAREWELL_REQUESTS:
        raise PlacedCheckpointError(
            'farewell requests are not the exact authored road pair')
    return [dict(row) for row in rows]


def _farewell_diary_block(diary):
    from quest_registration import DiaryRegistrations
    if not isinstance(diary, DiaryRegistrations) or len(diary.roots) != 1:
        raise PlacedCheckpointError(
            'the farewell checkpoint needs one calculated diary root')
    root = diary.roots[0]
    block = {
        'key': root.key, 'value_word': root.value_word,
        'flag_word': root.flag_word, 'selector': root.selector,
        'date_words': list(root.date_words),
        'children': list(root.children),
        'completed_children': list(root.completed_children),
        'end_date_words': (None if root.end_date_words is None
                           else list(root.end_date_words)),
    }
    if block != FAREWELL_ROOT:
        raise PlacedCheckpointError(
            'the calculated diary is not the exact farewell root/child state')
    return {'root': block, 'pending': []}


def _decode_farewell_diary_block(block):
    from quest_registration import DiaryRegistrations, RegisteredQuest
    _keys(block, ('root', 'pending'), 'farewell diary')
    if block['pending'] != []:
        raise PlacedCheckpointError('farewell diary pending requests must be empty')
    root = block['root']
    _keys(root, ('key', 'value_word', 'flag_word', 'selector', 'date_words',
                 'children', 'completed_children', 'end_date_words'),
          'farewell diary root')
    if root != FAREWELL_ROOT:
        raise PlacedCheckpointError(
            'farewell diary root is not the authored root/child state')
    decoded = RegisteredQuest(482, 0, 1, 255, (1124, 5, 11), (483,), (),
                              None)
    return DiaryRegistrations((decoded,))


def encode_farewell_checkpoint(identity, committed, owner, resource_blobs,
                               session_values, evaluation_digest, items_pak,
                               sdb_pak, requests, diary, script_owners=None):
    if _owner_identity_block(identity) != FAREWELL_POINT:
        raise PlacedCheckpointError(
            'the farewell checkpoint supports only l1_3 at [284, 68]')
    if _owner_committed_block(committed) != FAREWELL_COMMITTED:
        raise PlacedCheckpointError(
            'the farewell committed overrides are not the earned close state')
    if _script_owners_block(script_owners or {}, sdb_pak):
        raise PlacedCheckpointError(
            'the farewell checkpoint cannot carry script-person item moves')
    document = {
        'schema': FAREWELL_SCHEMA,
        'profile': FAREWELL_PROFILE,
        'boundary': 'closed',
        'identity': _owner_identity_block(identity),
        'committed': _owner_committed_block(committed),
        'session': _session_block(session_values),
        'evaluation_sha256': _digest(evaluation_digest),
        'resource_sha256': resource_fingerprints(resource_blobs),
        'owner': _owner_block(owner, items_pak, sdb_pak),
        'script_owners': _script_owners_block(script_owners or {}, sdb_pak),
        'requests': _farewell_requests_block(requests),
        'diary': _farewell_diary_block(diary),
    }
    return json.dumps(document, sort_keys=True,
                      ensure_ascii=False).encode('utf-8')


def read_farewell_identity(payload):
    document = _json_loads(payload)
    _keys(document, ('schema', 'profile', 'boundary', 'identity', 'committed',
                     'session', 'evaluation_sha256', 'resource_sha256', 'owner',
                     'script_owners', 'requests', 'diary'), 'checkpoint')
    if document['schema'] != FAREWELL_SCHEMA:
        raise PlacedCheckpointError('checkpoint schema %r is not supported'
                                    % document['schema'])
    if document['profile'] != FAREWELL_PROFILE:
        raise PlacedCheckpointError('checkpoint profile %r is not supported'
                                    % document['profile'])
    if document['boundary'] != 'closed':
        raise PlacedCheckpointError('checkpoint boundary %r is not supported'
                                    % document['boundary'])
    identity = _owner_identity_block(document['identity'])
    if identity != FAREWELL_POINT:
        raise PlacedCheckpointError(
            'farewell checkpoint identity is not l1_3 at [284, 68]')
    return identity


def _decode_farewell_document(payload, expected_identity, resource_blobs,
                              expected_session, evaluation_digest, items_pak,
                              sdb_pak):
    document = _json_loads(payload)
    _keys(document, ('schema', 'profile', 'boundary', 'identity', 'committed',
                     'session', 'evaluation_sha256', 'resource_sha256', 'owner',
                     'script_owners', 'requests', 'diary'), 'checkpoint')
    if document['schema'] != FAREWELL_SCHEMA:
        raise PlacedCheckpointError('checkpoint schema %r is not supported'
                                    % document['schema'])
    if document['profile'] != FAREWELL_PROFILE:
        raise PlacedCheckpointError('checkpoint profile %r is not supported'
                                    % document['profile'])
    if document['boundary'] != 'closed':
        raise PlacedCheckpointError('checkpoint boundary %r is not supported'
                                    % document['boundary'])
    if _owner_identity_block(document['identity']) != FAREWELL_POINT:
        raise PlacedCheckpointError('farewell checkpoint identity is unsupported')
    if _owner_identity_block(document['identity']) != _owner_identity_block(
            expected_identity):
        raise PlacedCheckpointError(
            'checkpoint farewell identity does not match the requested target')
    if document['evaluation_sha256'] != _digest(evaluation_digest):
        raise PlacedCheckpointError(
            'checkpoint evaluation snapshot does not match the configured packaged grants')
    if not _resource_identity_matches(document['resource_sha256'], resource_blobs):
        raise PlacedCheckpointError(
            'checkpoint resource identity does not match the configured sources')
    stored_session = _session_block(document['session'])
    expected_block = _session_block(expected_session)
    for key in _SESSION_KEYS:
        left, right = stored_session[key], expected_block[key]
        if isinstance(left, dict) or isinstance(right, dict):
            if left != right:
                raise PlacedCheckpointError(
                    'checkpoint session %r does not match this session' % key)
        elif not _session_value_matches(stored_session, key, left, right):
            raise PlacedCheckpointError(
                'checkpoint session %r does not match this session' % key)
    committed = _owner_committed_block(document['committed'])
    if committed != FAREWELL_COMMITTED:
        raise PlacedCheckpointError(
            'farewell committed overrides are not the earned close state')
    owner = _decode_owner_block(document['owner'], items_pak, sdb_pak)
    items = tuple((item.kind, item.item_reference, item.amount,
                   item.raw_flags, item.stack_limit)
                  for item in owner.current_owner.items)
    if items != FAREWELL_ITEMS:
        raise PlacedCheckpointError(
            'farewell Hero owner is not the exact earned bracelet state')
    script_owners = _decode_script_owners_block(
        document['script_owners'], sdb_pak)
    if script_owners:
        raise PlacedCheckpointError(
            'the farewell checkpoint cannot carry script-person item moves')
    requests = _farewell_requests_block(document['requests'])
    diary = _decode_farewell_diary_block(document['diary'])
    return document, committed, owner, script_owners, requests, diary


def decode_farewell_checkpoint(payload, expected_identity, resource_blobs,
                               expected_session, evaluation_digest, items_pak,
                               sdb_pak):
    _document, committed, owner, _script_owners, requests, diary = (
        _decode_farewell_document(
            payload, expected_identity, resource_blobs, expected_session,
            evaluation_digest, items_pak, sdb_pak))
    return committed, owner, requests, diary


def decode_farewell_checkpoint_info(payload, expected_identity, resource_blobs,
                                    expected_session, evaluation_digest,
                                    items_pak, sdb_pak):
    return _decode_farewell_document(
        payload, expected_identity, resource_blobs, expected_session,
        evaluation_digest, items_pak, sdb_pak)


def save_farewell_checkpoint(path, identity, committed, owner, resource_blobs,
                             session_values, evaluation_digest, items_pak,
                             sdb_pak, requests, diary, script_owners=None):
    path = resolve_path(path)
    payload = encode_farewell_checkpoint(
        identity, committed, owner, resource_blobs, session_values,
        evaluation_digest, items_pak, sdb_pak, requests, diary,
        script_owners=script_owners)
    directory = os.path.dirname(os.path.abspath(path))
    os.makedirs(directory, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix='.placed-farewell-checkpoint-',
                                     suffix='.tmp', dir=directory)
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



FAREWELL_WALK_SCHEMA = 15
FAREWELL_WALK_PROFILE = 'calculated-placed-farewell-walk-closed-progress-v1'


def _farewell_walker_block(walker):
    if not isinstance(walker, dict):
        raise PlacedCheckpointError('farewell walker must be an object')
    lattice = _walker_lattice(walker)
    if (walker['level'] != 'l1_3'
            or list(walker['target']) != [284, 68]
            or not isinstance(walker['start'], (list, tuple))
            or len(walker['start']) != 2
            or not all(isinstance(v, int) and not isinstance(v, bool)
                       and v >= 0 for v in walker['start'])):
        raise PlacedCheckpointError('farewell walker identity is unsupported')
    x = _u32(walker['x'], 'farewell walker x')
    y = _u32(walker['y'], 'farewell walker y')
    if _u32(walker['step'], 'farewell walker step') != 12:
        raise PlacedCheckpointError('farewell walker step must be 12')
    start = [int(walker['start'][0]), int(walker['start'][1])]
    if not _walker_on_lattice(x, y, start, lattice):
        raise PlacedCheckpointError('farewell walker is off the 12px lattice')
    return {'level': 'l1_3', 'target': [284, 68], 'start': start,
            'x': x, 'y': y, 'step': 12, **_walker_lattice_tail(lattice, walker)}


def _farewell_base_payload(document):
    base = dict(document)
    base.pop('walker', None)
    base['schema'] = FAREWELL_SCHEMA
    base['profile'] = FAREWELL_PROFILE
    return json.dumps(base, sort_keys=True,
                      ensure_ascii=False).encode('utf-8')


def read_farewell_walk_identity(payload):
    document = _json_loads(payload)
    if (document.get('schema') != FAREWELL_WALK_SCHEMA
            or document.get('profile') != FAREWELL_WALK_PROFILE):
        raise PlacedCheckpointError('checkpoint is not a farewell walker document')
    _farewell_walker_block(document.get('walker'))
    return read_farewell_identity(_farewell_base_payload(document))


def encode_farewell_walk_checkpoint(identity, committed, owner, walker,
                                    resource_blobs, session_values,
                                    evaluation_digest, items_pak, sdb_pak,
                                    requests, diary, script_owners=None):
    base = _json_loads(encode_farewell_checkpoint(
        identity, committed, owner, resource_blobs, session_values,
        evaluation_digest, items_pak, sdb_pak, requests, diary,
        script_owners=script_owners))
    base['schema'] = FAREWELL_WALK_SCHEMA
    base['profile'] = FAREWELL_WALK_PROFILE
    base['walker'] = _farewell_walker_block(walker)
    return json.dumps(base, sort_keys=True,
                      ensure_ascii=False).encode('utf-8')


def decode_farewell_walk_checkpoint(payload, expected_identity,
                                    resource_blobs, expected_session,
                                    evaluation_digest, items_pak, sdb_pak):
    document = _json_loads(payload)
    if (document.get('schema') != FAREWELL_WALK_SCHEMA
            or document.get('profile') != FAREWELL_WALK_PROFILE):
        raise PlacedCheckpointError('checkpoint is not a farewell walker document')
    walker = _farewell_walker_block(document.get('walker'))
    committed, owner, requests, diary = decode_farewell_checkpoint(
        _farewell_base_payload(document), expected_identity, resource_blobs,
        expected_session, evaluation_digest, items_pak, sdb_pak)
    return committed, owner, requests, diary, walker


def save_farewell_walk_checkpoint(path, identity, committed, owner, walker,
                                  resource_blobs, session_values,
                                  evaluation_digest, items_pak, sdb_pak,
                                  requests, diary, script_owners=None):
    path = resolve_path(path)
    payload = encode_farewell_walk_checkpoint(
        identity, committed, owner, walker, resource_blobs, session_values,
        evaluation_digest, items_pak, sdb_pak, requests, diary,
        script_owners=script_owners)
    directory = os.path.dirname(os.path.abspath(path))
    os.makedirs(directory, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix='.placed-farewell-walk-checkpoint-',
                                     suffix='.tmp', dir=directory)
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


def save_journey_checkpoint(path, identity, committed, owner, resource_blobs,
                            session_values, evaluation_digest, items_pak, sdb_pak,
                            script_owners=None):
    """Write the journey profile atomically."""
    path = resolve_path(path)
    payload = encode_journey_checkpoint(
        identity, committed, owner, resource_blobs, session_values,
        evaluation_digest, items_pak, sdb_pak, script_owners=script_owners)
    directory = os.path.dirname(os.path.abspath(path))
    os.makedirs(directory, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix='.placed-journey-checkpoint-',
                                     suffix='.tmp', dir=directory)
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


def save_owner_checkpoint(path, identity, committed, owner, resource_blobs,
                          session_values, evaluation_digest, items_pak, sdb_pak):
    """Write the calculated-owner profile atomically."""
    path = resolve_path(path)
    payload = encode_owner_checkpoint(
        identity, committed, owner, resource_blobs, session_values,
        evaluation_digest, items_pak, sdb_pak)
    directory = os.path.dirname(os.path.abspath(path))
    os.makedirs(directory, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix='.placed-owner-checkpoint-',
                                     suffix='.tmp', dir=directory)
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


def read_owner_checkpoint(path, identity, resource_blobs, session_values,
                          evaluation_digest, items_pak, sdb_pak):
    """Resolve, bound, decode and validate the calculated-owner profile."""
    path = resolve_path(path)
    with open(path, 'rb') as stream:
        payload = stream.read(MAX_CHECKPOINT_BYTES + 1)
    if len(payload) > MAX_CHECKPOINT_BYTES:
        raise PlacedCheckpointError('checkpoint exceeds the bounded size')
    return decode_owner_checkpoint(
        payload, identity, resource_blobs, session_values,
        evaluation_digest, items_pak, sdb_pak)


def resolve_path(path):
    """THE single path boundary for this profile.

    A checkpoint may only live inside the resolved project root and outside every
    immutable input root. Both writer and reader resolve here, so no caller can
    bypass the guard by using this module directly.
    """
    from replay import input_play as _input_play

    return _input_play._project_output_dir(path)


def read_checkpoint(path, identity, resource_blobs, session_values,
                    evaluation_digest):
    """Resolve, bound, decode: the reader's whole path handling lives here."""
    path = resolve_path(path)
    with open(path, 'rb') as stream:
        payload = stream.read(MAX_CHECKPOINT_BYTES + 1)
    if len(payload) > MAX_CHECKPOINT_BYTES:
        raise PlacedCheckpointError('checkpoint exceeds the bounded size')
    return decode_checkpoint(payload, identity, resource_blobs, session_values,
                             evaluation_digest)


def read_p551_request_checkpoint(path, identity, resource_blobs, session_values,
                                 evaluation_digest):
    """Resolve, bound, decode and validate the P551 request-bearing profile."""
    path = resolve_path(path)
    with open(path, 'rb') as stream:
        payload = stream.read(MAX_CHECKPOINT_BYTES + 1)
    if len(payload) > MAX_CHECKPOINT_BYTES:
        raise PlacedCheckpointError('checkpoint exceeds the bounded size')
    return decode_p551_request_checkpoint(
        payload, identity, resource_blobs, session_values, evaluation_digest)


def _atomic_write(path, payload):
    """Write one bounded payload atomically; a failure leaves the target alone."""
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


def save_checkpoint(path, identity, committed, resource_blobs, session_values,
                    evaluation_digest):
    """Write atomically: a failure leaves any previous file untouched."""
    path = resolve_path(path)
    payload = encode_checkpoint(identity, committed, resource_blobs,
                                session_values, evaluation_digest)
    return _atomic_write(path, payload)


def save_p551_request_checkpoint(path, identity, committed, requests,
                                 resource_blobs, session_values,
                                 evaluation_digest):
    """Write the bounded P551 request state atomically."""
    path = resolve_path(path)
    payload = encode_p551_request_checkpoint(
        identity, committed, requests, resource_blobs, session_values,
        evaluation_digest)
    return _atomic_write(path, payload)


JOURNEY_WALK_SCHEMA = 16
JOURNEY_WALK_PROFILE = 'calculated-placed-journey-walk-closed-progress-v1'
JOURNEY_WALK_DESTINATION = {'level': 'l1_2', 'target': [309, 51]}
# RE-C669 (3009): the same closed journey contract inside the L1_2_1
# town interior (no speaker near the landing), as its own bounded
# profile; schema-16 town documents are untouched.
JOURNEY_INTERIOR_SCHEMA = 36
JOURNEY_INTERIOR_PROFILE = 'calculated-placed-journey-interior-walk-closed-progress-v1'
JOURNEY_INTERIOR_DESTINATION = {'level': 'l1_2_1', 'target': [64, 76]}
JOURNEY_INTERIOR_ENTRY = {
    'name': 'L1_2_1_e_L1_2', 'x': 64, 'y': 76, 'direction': 1,
    'source_level': 'l1_2', 'script_name': 'tg_exit_L1_2_1.scr',
    'target_level': 'L1_2_1'}
# RE-C670 (3012): the same closed journey contract back in town via
# the L1_2_1 return entry (101,68), as its own bounded profile.
JOURNEY_RETURN_SCHEMA = 37
JOURNEY_RETURN_PROFILE = 'calculated-placed-journey-return-walk-closed-progress-v1'
JOURNEY_RETURN_DESTINATION = {'level': 'l1_2', 'target': [101, 68]}
JOURNEY_RETURN_ENTRY = {
    'name': 'L1_2_e_L1_2_1', 'x': 101, 'y': 68, 'direction': 5,
    'source_level': 'l1_2_1', 'script_name': 'tg_exit_L1_2.scr',
    'target_level': 'L1_2'}
JOURNEY_TOWN_ENTRY = {
    'name': 'L1_2_e_L1_3', 'x': 309, 'y': 51, 'direction': 3,
    'source_level': 'l1_3', 'script_name': 'tg_exit_L1_2.scr',
    'target_level': 'L1_2'}
JOURNEY_WALK_CONTINUATION = {'level': 'l1_2', 'target': [289, 59]}
# RE-C670 r2 (3013): one bounded answered-selection extension of the
# existing journey codec (no new schema). boundary "closed" (ordinary
# and legacy documents) carries no speaker_close field and means
# entry-only; boundary "speaker_closed" requires exactly this block
# on the exact schema-16/37 town routes only.
JOURNEY_SPEAKER_CLOSE = {'person_id': 'L0.P741_priest1',
                         'target': [289, 59], 'reply': 568}
JOURNEY_BOUNDARIES = ('closed', 'speaker_closed')
_JOURNEY_SPEAKER_ROUTES = (
    (JOURNEY_WALK_SCHEMA, JOURNEY_WALK_PROFILE, JOURNEY_WALK_DESTINATION),
    (JOURNEY_RETURN_SCHEMA, JOURNEY_RETURN_PROFILE,
     JOURNEY_RETURN_DESTINATION))


def _journey_speaker_close_block(document, schema, profile, destination):
    """Validate the boundary/speaker_close pairing of one journey doc.

    Returns a normalized copy of the close block, or None for an
    entry-only document. Exact keys and exact int types throughout:
    bool/float/str coercions and one-sided tag/field changes refuse.
    """
    boundary = document.get('boundary')
    if type(boundary) is not str or boundary not in JOURNEY_BOUNDARIES:
        raise PlacedCheckpointError(
            'checkpoint journey boundary is unsupported')
    has_field = 'speaker_close' in document
    if boundary == 'closed':
        if has_field:
            raise PlacedCheckpointError(
                'entry-only journey checkpoint carries a speaker_close')
        return None
    if not has_field:
        raise PlacedCheckpointError(
            'speaker_closed journey checkpoint lacks its speaker_close')
    if (schema, profile, destination) not in _JOURNEY_SPEAKER_ROUTES:
        raise PlacedCheckpointError(
            'speaker_close is unsupported on this journey route')
    block = document['speaker_close']
    _keys(block, ('person_id', 'target', 'reply'), 'speaker_close')
    if block['person_id'] != JOURNEY_SPEAKER_CLOSE['person_id']:
        raise PlacedCheckpointError('journey speaker_close person mismatch')
    target = block['target']
    if (not isinstance(target, list) or len(target) != 2
            or any(type(v) is not int for v in target)
            or target != JOURNEY_SPEAKER_CLOSE['target']):
        raise PlacedCheckpointError('journey speaker_close target mismatch')
    if type(block['reply']) is not int or block['reply'] != 568:
        raise PlacedCheckpointError('journey speaker_close reply mismatch')
    return {'person_id': JOURNEY_SPEAKER_CLOSE['person_id'],
            'target': list(JOURNEY_SPEAKER_CLOSE['target']), 'reply': 568}


def journey_trio(profile):
    """Decode/encode trio for a journey-walk document profile."""
    if profile == JOURNEY_INTERIOR_PROFILE:
        return {'destination': JOURNEY_INTERIOR_DESTINATION,
                'schema': JOURNEY_INTERIOR_SCHEMA, 'profile': profile}
    if profile == JOURNEY_RETURN_PROFILE:
        return {'destination': JOURNEY_RETURN_DESTINATION,
                'schema': JOURNEY_RETURN_SCHEMA, 'profile': profile}
    return {'destination': JOURNEY_WALK_DESTINATION,
            'schema': JOURNEY_WALK_SCHEMA, 'profile': JOURNEY_WALK_PROFILE}
RETURNED_COMMANDER_PROFILE = (
    'calculated-placed-returned-commander-walk-closed-progress-v1')
RETURNED_COMMANDER_POINT = {'level': 'l10_1', 'target': [210, 125],
                            'area_key': 'RL_5', 'seed': 12345}
RETURNED_COMMANDER_UNPAID_COMMITTED = (
    {'L12_Colonel_povtor': 1.0},
    {'L12_Colonel_povtor': 2.0},
)
RETURNED_COMMANDER_PAID_COMMITTED = {
    'L12_Colonel_povtor': 1.0, 'L13_female1_povtor': 1.0}
RETURNED_COMMANDER_UNPAID_ROWS = [(532, 1), (812, 1000)]
RETURNED_COMMANDER_PAID_ROWS = [(532, 1), (812, 995)]


def returned_commander_state(committed, owner, ledger):
    """Validate the one unpaid or the one observed paid returned state."""
    block = _owner_committed_block(committed)
    rows = sorted((item.item_reference, item.amount)
                  for item in owner.current_owner.items)
    ledger = dict(ledger or {})
    if rows == RETURNED_COMMANDER_UNPAID_ROWS:
        if ledger:
            raise PlacedCheckpointError(
                'unpaid returned commander carries a recipient ledger')
        if block not in RETURNED_COMMANDER_UNPAID_COMMITTED:
            raise PlacedCheckpointError(
                'unpaid returned-commander committed state is not scalar1 '
                'or scalar2')
        return block, {}
    if rows == RETURNED_COMMANDER_PAID_ROWS:
        _paid_l10_pair(owner, ledger)
        if block != RETURNED_COMMANDER_PAID_COMMITTED:
            raise PlacedCheckpointError(
                'paid returned-commander committed state is not the exact '
                'Colonel1 plus P551 map')
        return block, ledger
    raise PlacedCheckpointError(
        'returned-commander Hero owner is neither 812x1000+532x1 unpaid '
        'nor 812x995+532x1 paid')


def _journey_walker_block(walker, destination=JOURNEY_WALK_DESTINATION):
    if not isinstance(walker, dict):
        raise PlacedCheckpointError('journey walker must be an object')
    lattice = _walker_lattice(walker)
    if (str(walker['level']).casefold() != destination['level']
            or list(walker['target']) != destination['target']
            or not isinstance(walker['start'], (list, tuple))
            or len(walker['start']) != 2
            or not all(isinstance(v, int) and not isinstance(v, bool)
                       and v >= 0 for v in walker['start'])):
        raise PlacedCheckpointError('journey walker identity is unsupported')
    x = _u32(walker['x'], 'journey walker x')
    y = _u32(walker['y'], 'journey walker y')
    if _u32(walker['step'], 'journey walker step') != 12:
        raise PlacedCheckpointError('journey walker step must be 12')
    start = [int(walker['start'][0]), int(walker['start'][1])]
    if not _walker_on_lattice(x, y, start, lattice):
        raise PlacedCheckpointError('journey walker is off the 12px lattice')
    return {'level': destination['level'],
            'target': list(destination['target']),
            'start': start, 'x': x, 'y': y, 'step': 12, **_walker_lattice_tail(lattice, walker)}


def _returned_commander_walker_block(walker):
    if not isinstance(walker, dict):
        raise PlacedCheckpointError(
            'returned commander walker must be an object')
    lattice = _walker_lattice(walker)
    if (str(walker['level']).casefold() != 'l10_1'
            or list(walker['target']) != [210, 125]
            or not isinstance(walker['start'], (list, tuple))
            or len(walker['start']) != 2
            or not all(isinstance(v, int) and not isinstance(v, bool)
                       and v >= 0 for v in walker['start'])):
        raise PlacedCheckpointError(
            'returned commander walker identity is unsupported')
    x = _u32(walker['x'], 'returned commander walker x')
    y = _u32(walker['y'], 'returned commander walker y')
    if _u32(walker['step'], 'returned commander walker step') != 12:
        raise PlacedCheckpointError(
            'returned commander walker step must be 12')
    return {'level': 'l10_1', 'target': [210, 125],
            'start': [int(walker['start'][0]), int(walker['start'][1])],
            'x': x, 'y': y, 'step': 12, **_walker_lattice_tail(lattice, walker)}


def _journey_walk_origin_block(origin, point=FAREWELL_POINT):
    if not isinstance(origin, dict):
        raise PlacedCheckpointError('journey origin must be an object')
    _keys(origin, ('level', 'target', 'area_key', 'seed', 'start'), 'origin')
    block = _owner_identity_block({key: origin[key] for key in
                                   ('level', 'target', 'area_key', 'seed')})
    if block != point:
        raise PlacedCheckpointError(
            'the journey restart origin is not the authored point')
    if (not isinstance(origin['start'], (list, tuple))
            or len(origin['start']) != 2
            or not all(isinstance(v, int) and not isinstance(v, bool)
                       and v >= 0 for v in origin['start'])):
        raise PlacedCheckpointError('journey origin start is invalid')
    return {'level': block['level'], 'target': block['target'],
            'area_key': block['area_key'], 'seed': block['seed'],
            'start': [int(origin['start'][0]), int(origin['start'][1])]}


RETURNED_JOURNEY_SCHEMA = 19
RETURNED_JOURNEY_PROFILE = (
    'calculated-placed-returned-journey-walk-closed-progress-v1')
RETURNED_JOURNEY_ENTRY = {
    'name': 'L1_2_e_L1_1', 'x': 312, 'y': 302, 'direction': 1,
    'source_level': 'l1_1', 'script_name': 'tg_exit_L1_2.scr',
    'target_level': 'L1_2'}
RETURNED_JOURNEY_DESTINATION = {'level': 'l1_2', 'target': [312, 302]}
RETURNED_JOURNEY_COMMITTED = dict(FAREWELL_COMMITTED,
                                  CryindgGuard_povtor=3.0)


def _returned_journey_walker_block(walker):
    if not isinstance(walker, dict):
        raise PlacedCheckpointError('returned journey walker must be an object')
    lattice = _walker_lattice(walker)
    if (str(walker['level']).casefold() != 'l1_2'
            or list(walker['target']) != RETURNED_JOURNEY_DESTINATION['target']
            or not isinstance(walker['start'], (list, tuple))
            or len(walker['start']) != 2
            or not all(isinstance(v, int) and not isinstance(v, bool)
                       and v >= 0 for v in walker['start'])):
        raise PlacedCheckpointError(
            'returned journey walker identity is unsupported')
    x = _u32(walker['x'], 'returned journey walker x')
    y = _u32(walker['y'], 'returned journey walker y')
    if _u32(walker['step'], 'returned journey walker step') != 12:
        raise PlacedCheckpointError('returned journey walker step must be 12')
    return {'level': 'l1_2',
            'target': list(RETURNED_JOURNEY_DESTINATION['target']),
            'start': [int(walker['start'][0]), int(walker['start'][1])],
            'x': x, 'y': y, 'step': 12, **_walker_lattice_tail(lattice, walker)}


def _returned_journey_identity_block(identity):
    block = _journey_identity_block(identity)
    if (block['level'] != 'l1_2'
            or block['target'] != RETURNED_JOURNEY_DESTINATION['target']
            or block['entry_point'] != RETURNED_JOURNEY_ENTRY):
        raise PlacedCheckpointError(
            'returned journey identity is not the authored L1_2_e_L1_1 entry')
    return block


def encode_returned_journey_walk_checkpoint(
        identity, committed, owner, walker, origin, resource_blobs,
        session_values, evaluation_digest, items_pak, sdb_pak, requests,
        diary, script_owners=None):
    if _owner_committed_block(committed) != RETURNED_JOURNEY_COMMITTED:
        raise PlacedCheckpointError(
            'returned journey committed overrides are not the earned guardian state')
    items = tuple((item.kind, item.item_reference, item.amount,
                   item.raw_flags, item.stack_limit)
                  for item in owner.current_owner.items)
    if items != FAREWELL_ITEMS:
        raise PlacedCheckpointError(
            'returned journey owner rows are not the exact earned bracelet state')
    if _script_owners_block(script_owners or {}, sdb_pak):
        raise PlacedCheckpointError(
            'the returned journey checkpoint cannot carry script-person item moves')
    document = {
        'schema': RETURNED_JOURNEY_SCHEMA,
        'profile': RETURNED_JOURNEY_PROFILE,
        'boundary': 'closed',
        'identity': _returned_journey_identity_block(identity),
        'origin': _journey_walk_origin_block(origin),
        'committed': _owner_committed_block(committed),
        'session': _session_block(session_values),
        'evaluation_sha256': _digest(evaluation_digest),
        'resource_sha256': resource_fingerprints(resource_blobs),
        'owner': _owner_block(owner, items_pak, sdb_pak),
        'script_owners': _script_owners_block(script_owners or {}, sdb_pak),
        'requests': _farewell_requests_block(requests),
        'diary': _farewell_diary_block(diary),
        'walker': _returned_journey_walker_block(walker),
    }
    return json.dumps(document, sort_keys=True,
                      ensure_ascii=False).encode('utf-8')


def read_returned_journey_identity(payload):
    document = _json_loads(payload)
    _keys(document, ('schema', 'profile', 'boundary', 'identity', 'origin',
                     'committed', 'session', 'evaluation_sha256',
                     'resource_sha256', 'owner', 'script_owners', 'requests',
                     'diary', 'walker'), 'checkpoint')
    if (document['schema'] != RETURNED_JOURNEY_SCHEMA
            or document['profile'] != RETURNED_JOURNEY_PROFILE
            or document['boundary'] != 'closed'):
        raise PlacedCheckpointError(
            'checkpoint is not a returned journey walker document')
    return {'identity': _returned_journey_identity_block(document['identity']),
            'origin': _journey_walk_origin_block(document['origin']),
            'walker': _returned_journey_walker_block(document['walker'])}


def decode_returned_journey_checkpoint(
        payload, expected_identity, expected_origin, resource_blobs,
        expected_session, evaluation_digest, items_pak, sdb_pak):
    document = _json_loads(payload)
    _keys(document, ('schema', 'profile', 'boundary', 'identity', 'origin',
                     'committed', 'session', 'evaluation_sha256',
                     'resource_sha256', 'owner', 'script_owners', 'requests',
                     'diary', 'walker'), 'checkpoint')
    if (document['schema'] != RETURNED_JOURNEY_SCHEMA
            or document['profile'] != RETURNED_JOURNEY_PROFILE
            or document['boundary'] != 'closed'):
        raise PlacedCheckpointError(
            'checkpoint is not a returned journey walker document')
    if (document['identity']
            != _returned_journey_identity_block(expected_identity)):
        raise PlacedCheckpointError(
            'checkpoint returned journey identity does not match the route')
    if document['origin'] != _journey_walk_origin_block(expected_origin):
        raise PlacedCheckpointError(
            'checkpoint restart origin does not match this invocation')
    if document['evaluation_sha256'] != _digest(evaluation_digest):
        raise PlacedCheckpointError(
            'checkpoint evaluation snapshot does not match the configured packaged grants')
    if not _resource_identity_matches(document['resource_sha256'], resource_blobs):
        raise PlacedCheckpointError(
            'checkpoint resource identity does not match the configured sources')
    stored_session = _session_block(document['session'])
    expected = _session_block(expected_session)
    for key in _SESSION_KEYS:
        left, right = stored_session[key], expected[key]
        if isinstance(left, dict) or isinstance(right, dict):
            if left != right:
                raise PlacedCheckpointError(
                    'checkpoint session %r does not match this session' % key)
        elif not _session_value_matches(stored_session, key, left, right):
            raise PlacedCheckpointError(
                'checkpoint session %r does not match this session' % key)
    committed = _owner_committed_block(document['committed'])
    if committed != RETURNED_JOURNEY_COMMITTED:
        raise PlacedCheckpointError(
            'returned journey committed overrides are not the earned guardian state')
    owner = _decode_owner_block(document['owner'], items_pak, sdb_pak)
    items = tuple((item.kind, item.item_reference, item.amount,
                   item.raw_flags, item.stack_limit)
                  for item in owner.current_owner.items)
    if items != FAREWELL_ITEMS:
        raise PlacedCheckpointError(
            'returned journey Hero owner is not the exact earned bracelet state')
    script_owners = _decode_script_owners_block(
        document['script_owners'], sdb_pak)
    if script_owners:
        raise PlacedCheckpointError(
            'the returned journey checkpoint cannot carry script-person item moves')
    requests = _farewell_requests_block(document['requests'])
    diary = _decode_farewell_diary_block(document['diary'])
    walker = _returned_journey_walker_block(document['walker'])
    origin = _journey_walk_origin_block(document['origin'])
    return committed, owner, requests, diary, walker, origin


def save_returned_journey_walk_checkpoint(
        path, identity, committed, owner, walker, origin, resource_blobs,
        session_values, evaluation_digest, items_pak, sdb_pak, requests,
        diary, script_owners=None):
    path = resolve_path(path)
    payload = encode_returned_journey_walk_checkpoint(
        identity, committed, owner, walker, origin, resource_blobs,
        session_values, evaluation_digest, items_pak, sdb_pak, requests,
        diary, script_owners=script_owners)
    directory = os.path.dirname(os.path.abspath(path))
    os.makedirs(directory, exist_ok=True)
    fd, temporary = tempfile.mkstemp(
        prefix='.placed-returned-journey-checkpoint-', suffix='.tmp',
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


def encode_journey_walk_checkpoint(identity, committed, owner, walker, origin,
                                   resource_blobs, session_values,
                                   evaluation_digest, items_pak, sdb_pak,
                                   requests, diary, script_owners=None,
                                   destination=JOURNEY_WALK_DESTINATION,
                                   schema=JOURNEY_WALK_SCHEMA,
                                   profile=JOURNEY_WALK_PROFILE,
                                   speaker_close=None):
    close_block = None
    if speaker_close is not None:
        close_block = _journey_speaker_close_block(
            {'boundary': 'speaker_closed', 'speaker_close': speaker_close},
            schema, profile, destination)
    document = {
        'schema': schema,
        'profile': profile,
        'boundary': 'speaker_closed' if close_block is not None else 'closed',
        'identity': _journey_identity_block(identity),
        'origin': _journey_walk_origin_block(origin),
        'committed': _owner_committed_block(committed),
        'session': _session_block(session_values),
        'evaluation_sha256': _digest(evaluation_digest),
        'resource_sha256': resource_fingerprints(resource_blobs),
        'owner': _owner_block(owner, items_pak, sdb_pak),
        'script_owners': _script_owners_block(script_owners or {}, sdb_pak),
        'requests': _farewell_requests_block(requests),
        'diary': _farewell_diary_block(diary),
        'walker': _journey_walker_block(walker, destination),
    }
    if close_block is not None:
        document['speaker_close'] = close_block
    return json.dumps(document, sort_keys=True,
                      ensure_ascii=False).encode('utf-8')


def _journey_document_keys(document):
    _keys(document, ('schema', 'profile', 'boundary', 'identity', 'origin',
                     'committed', 'session', 'evaluation_sha256',
                     'resource_sha256', 'owner', 'script_owners', 'requests',
                     'diary', 'walker')
          + (('speaker_close',) if 'speaker_close' in document else ()),
          'checkpoint')


def read_journey_walk_identity(payload, schema=JOURNEY_WALK_SCHEMA,
                               profile=JOURNEY_WALK_PROFILE,
                               destination=JOURNEY_WALK_DESTINATION):
    document = _json_loads(payload)
    _journey_document_keys(document)
    if (document['schema'] != schema
            or document['profile'] != profile):
        raise PlacedCheckpointError('checkpoint is not a journey walker document')
    close_block = _journey_speaker_close_block(document, schema, profile,
                                               destination)
    return {'identity': _journey_identity_block(document['identity']),
            'origin': _journey_walk_origin_block(document['origin']),
            'speaker_close': close_block,
            'walker': _journey_walker_block(document['walker'], destination)}


def decode_journey_walk_checkpoint(payload, expected_identity,
                                   expected_origin, resource_blobs,
                                   expected_session, evaluation_digest,
                                   items_pak, sdb_pak,
                                   destination=JOURNEY_WALK_DESTINATION,
                                   schema=JOURNEY_WALK_SCHEMA,
                                   profile=JOURNEY_WALK_PROFILE):
    document = _json_loads(payload)
    _journey_document_keys(document)
    if (document['schema'] != schema
            or document['profile'] != profile):
        raise PlacedCheckpointError('checkpoint is not a journey walker document')
    close_block = _journey_speaker_close_block(document, schema, profile,
                                               destination)
    if document['identity'] != _journey_identity_block(expected_identity):
        raise PlacedCheckpointError(
            'checkpoint journey identity does not match the reconstructed route')
    # RE-C669 r2 (3011): the identity destination is bound to the
    # profile trio - a town document relabeled interior (or reverse)
    # cannot install under the other reader.
    _doc_identity = document['identity']
    if (str(_doc_identity['level']).casefold() != destination['level']
            or list(_doc_identity['target']) != list(destination['target'])):
        raise PlacedCheckpointError(
            'checkpoint journey identity destination does not match '
            'the checkpoint profile')
    if document['origin'] != _journey_walk_origin_block(expected_origin):
        raise PlacedCheckpointError(
            'checkpoint restart origin does not match this invocation')
    if document['evaluation_sha256'] != _digest(evaluation_digest):
        raise PlacedCheckpointError(
            'checkpoint evaluation snapshot does not match the configured packaged grants')
    if not _resource_identity_matches(document['resource_sha256'], resource_blobs):
        raise PlacedCheckpointError(
            'checkpoint resource identity does not match the configured sources')
    stored_session = _session_block(document['session'])
    expected_block = _session_block(expected_session)
    for key in _SESSION_KEYS:
        left, right = stored_session[key], expected_block[key]
        if isinstance(left, dict) or isinstance(right, dict):
            if left != right:
                raise PlacedCheckpointError(
                    'checkpoint session %r does not match this session' % key)
        elif not _session_value_matches(stored_session, key, left, right):
            raise PlacedCheckpointError(
                'checkpoint session %r does not match this session' % key)
    committed = _owner_committed_block(document['committed'])
    if committed != FAREWELL_COMMITTED:
        raise PlacedCheckpointError(
            'journey committed overrides are not the earned close state')
    owner = _decode_owner_block(document['owner'], items_pak, sdb_pak)
    items = tuple((item.kind, item.item_reference, item.amount,
                   item.raw_flags, item.stack_limit)
                  for item in owner.current_owner.items)
    if items != FAREWELL_ITEMS:
        raise PlacedCheckpointError(
            'journey Hero owner is not the exact earned bracelet state')
    script_owners = _decode_script_owners_block(
        document['script_owners'], sdb_pak)
    if script_owners:
        raise PlacedCheckpointError(
            'the journey checkpoint cannot carry script-person item moves')
    requests = _farewell_requests_block(document['requests'])
    diary = _decode_farewell_diary_block(document['diary'])
    walker = _journey_walker_block(document['walker'], destination)
    # RE-C670 r2: the validated close rides separately from the entry
    # identity/walker target; consumers install it only after success.
    walker['speaker_close'] = close_block
    origin = _journey_walk_origin_block(document['origin'])
    return committed, owner, requests, diary, walker, origin



def encode_returned_commander_checkpoint(identity, committed, owner, walker,
                                         origin, resource_blobs,
                                         session_values, evaluation_digest,
                                         items_pak, sdb_pak,
                                         script_owners=None):
    script_owners = _script_owners_block(script_owners or {}, sdb_pak)
    committed, script_owners = returned_commander_state(
        committed, owner, script_owners)
    document = {
        'schema': JOURNEY_WALK_SCHEMA,
        'profile': RETURNED_COMMANDER_PROFILE,
        'boundary': 'closed',
        'identity': _journey_identity_block(identity),
        'origin': _journey_walk_origin_block(origin,
                                             RETURNED_COMMANDER_POINT),
        'committed': _owner_committed_block(committed),
        'session': _session_block(session_values),
        'evaluation_sha256': _digest(evaluation_digest),
        'resource_sha256': resource_fingerprints(resource_blobs),
        'owner': _owner_block(owner, items_pak, sdb_pak),
        'script_owners': script_owners,
        'walker': _returned_commander_walker_block(walker),
    }
    return json.dumps(document, sort_keys=True,
                      ensure_ascii=False).encode('utf-8')


def read_returned_commander_identity(payload):
    document = _json_loads(payload)
    _keys(document, ('schema', 'profile', 'boundary', 'identity', 'origin',
                     'committed', 'session', 'evaluation_sha256',
                     'resource_sha256', 'owner', 'script_owners', 'walker'),
          'checkpoint')
    if (document['schema'] != JOURNEY_WALK_SCHEMA
            or document['profile'] != RETURNED_COMMANDER_PROFILE
            or document['boundary'] != 'closed'):
        raise PlacedCheckpointError(
            'checkpoint is not a returned commander document')
    return {'identity': _journey_identity_block(document['identity']),
            'origin': _journey_walk_origin_block(
                document['origin'], RETURNED_COMMANDER_POINT),
            'walker': _returned_commander_walker_block(
                document['walker'])}


def decode_returned_commander_checkpoint(payload, expected_identity,
                                         expected_origin, resource_blobs,
                                         expected_session, evaluation_digest,
                                         items_pak, sdb_pak):
    document = _json_loads(payload)
    _keys(document, ('schema', 'profile', 'boundary', 'identity', 'origin',
                     'committed', 'session', 'evaluation_sha256',
                     'resource_sha256', 'owner', 'script_owners', 'walker'),
          'checkpoint')
    if (document['schema'] != JOURNEY_WALK_SCHEMA
            or document['profile'] != RETURNED_COMMANDER_PROFILE
            or document['boundary'] != 'closed'):
        raise PlacedCheckpointError(
            'checkpoint is not a returned commander document')
    if document['identity'] != _journey_identity_block(expected_identity):
        raise PlacedCheckpointError(
            'checkpoint returned-commander identity does not match the route')
    if document['origin'] != _journey_walk_origin_block(
            expected_origin, RETURNED_COMMANDER_POINT):
        raise PlacedCheckpointError(
            'checkpoint returned-commander origin does not match this invocation')
    if document['evaluation_sha256'] != _digest(evaluation_digest):
        raise PlacedCheckpointError(
            'checkpoint evaluation snapshot does not match the packaged grants')
    if not _resource_identity_matches(document['resource_sha256'], resource_blobs):
        raise PlacedCheckpointError(
            'checkpoint resource identity does not match the configured sources')
    stored_session = _session_block(document['session'])
    expected_block = _session_block(expected_session)
    for key in _SESSION_KEYS:
        left, right = stored_session[key], expected_block[key]
        if isinstance(left, dict) or isinstance(right, dict):
            if left != right:
                raise PlacedCheckpointError(
                    'checkpoint session %r does not match this session' % key)
        elif not _session_value_matches(stored_session, key, left, right):
            raise PlacedCheckpointError(
                'checkpoint session %r does not match this session' % key)
    committed = _owner_committed_block(document['committed'])
    owner = _decode_owner_block(document['owner'], items_pak, sdb_pak)
    script_owners = _decode_script_owners_block(
        document['script_owners'], sdb_pak)
    committed, script_owners = returned_commander_state(
        committed, owner, script_owners)
    walker = _returned_commander_walker_block(document['walker'])
    origin = _journey_walk_origin_block(
        document['origin'], RETURNED_COMMANDER_POINT)
    return committed, owner, script_owners, walker, origin


def save_returned_commander_checkpoint(path, identity, committed, owner,
                                       walker, origin, resource_blobs,
                                       session_values, evaluation_digest,
                                       items_pak, sdb_pak,
                                       script_owners=None):
    path = resolve_path(path)
    payload = encode_returned_commander_checkpoint(
        identity, committed, owner, walker, origin, resource_blobs,
        session_values, evaluation_digest, items_pak, sdb_pak,
        script_owners=script_owners)
    directory = os.path.dirname(os.path.abspath(path))
    os.makedirs(directory, exist_ok=True)
    fd, temporary = tempfile.mkstemp(
        prefix='.placed-returned-commander-checkpoint-',
        suffix='.tmp', dir=directory)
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

def save_journey_walk_checkpoint(path, identity, committed, owner, walker,
                                 origin, resource_blobs, session_values,
                                 evaluation_digest, items_pak, sdb_pak,
                                 requests, diary, script_owners=None,
                                 destination=JOURNEY_WALK_DESTINATION,
                                 schema=JOURNEY_WALK_SCHEMA,
                                 profile=JOURNEY_WALK_PROFILE,
                                 speaker_close=None):
    path = resolve_path(path)
    payload = encode_journey_walk_checkpoint(
        identity, committed, owner, walker, origin, resource_blobs,
        session_values, evaluation_digest, items_pak, sdb_pak, requests,
        diary, script_owners=script_owners, destination=destination,
        schema=schema, profile=profile, speaker_close=speaker_close)
    directory = os.path.dirname(os.path.abspath(path))
    os.makedirs(directory, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix='.placed-journey-walk-checkpoint-',
                                     suffix='.tmp', dir=directory)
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


GUARDIAN_WALK_SCHEMA = 17
GUARDIAN_WALK_PROFILE = 'calculated-placed-guardian-walk-closed-progress-v1'
GUARDIAN_WALK_DESTINATION = {'level': 'l1_1', 'target': [38, 51]}
GUARDIAN_WALK_ENTRY = {
    'name': 'L1_1_e_L1_2', 'x': 36, 'y': 60, 'direction': 5,
    'source_level': 'l1_2', 'script_name': 'tg_exit_L1_1.scr',
    'target_level': 'L1_1'}
GUARDIAN_WALK_COMMITTED = dict(FAREWELL_COMMITTED,
                               CryindgGuard_povtor=3.0)


def _guardian_walker_block(walker):
    if not isinstance(walker, dict):
        raise PlacedCheckpointError('guardian walker must be an object')
    lattice = _walker_lattice(walker)
    if (str(walker['level']).casefold() != 'l1_1'
            or list(walker['target']) != GUARDIAN_WALK_DESTINATION['target']
            or not isinstance(walker['start'], (list, tuple))
            or len(walker['start']) != 2
            or not all(isinstance(v, int) and not isinstance(v, bool)
                       and v >= 0 for v in walker['start'])):
        raise PlacedCheckpointError('guardian walker identity is unsupported')
    x = _u32(walker['x'], 'guardian walker x')
    y = _u32(walker['y'], 'guardian walker y')
    if _u32(walker['step'], 'guardian walker step') != 12:
        raise PlacedCheckpointError('guardian walker step must be 12')
    start = [int(walker['start'][0]), int(walker['start'][1])]
    return {'level': 'l1_1',
            'target': list(GUARDIAN_WALK_DESTINATION['target']),
            'start': start, 'x': x, 'y': y, 'step': 12, **_walker_lattice_tail(lattice, walker)}


def encode_guardian_walk_checkpoint(identity, committed, owner, walker, origin,
                                    resource_blobs, session_values,
                                    evaluation_digest, items_pak, sdb_pak,
                                    requests, diary, script_owners=None):
    if _journey_identity_block(identity)['entry_point'] != GUARDIAN_WALK_ENTRY:
        raise PlacedCheckpointError(
            'guardian identity is not the packaged L1_1 entry')
    if _owner_committed_block(committed) != GUARDIAN_WALK_COMMITTED:
        raise PlacedCheckpointError(
            'guardian committed overrides are not the earned close state')
    document = {
        'schema': GUARDIAN_WALK_SCHEMA,
        'profile': GUARDIAN_WALK_PROFILE,
        'boundary': 'closed',
        'identity': _journey_identity_block(identity),
        'origin': _journey_walk_origin_block(origin),
        'committed': _owner_committed_block(committed),
        'session': _session_block(session_values),
        'evaluation_sha256': _digest(evaluation_digest),
        'resource_sha256': resource_fingerprints(resource_blobs),
        'owner': _owner_block(owner, items_pak, sdb_pak),
        'script_owners': _script_owners_block(script_owners or {}, sdb_pak),
        'requests': _farewell_requests_block(requests),
        'diary': _farewell_diary_block(diary),
        'walker': _guardian_walker_block(walker),
    }
    return json.dumps(document, sort_keys=True,
                      ensure_ascii=False).encode('utf-8')


def read_guardian_walk_identity(payload):
    document = _json_loads(payload)
    _keys(document, ('schema', 'profile', 'boundary', 'identity', 'origin',
                     'committed', 'session', 'evaluation_sha256',
                     'resource_sha256', 'owner', 'script_owners', 'requests',
                     'diary', 'walker'), 'checkpoint')
    if (document['schema'] != GUARDIAN_WALK_SCHEMA
            or document['profile'] != GUARDIAN_WALK_PROFILE
            or document['boundary'] != 'closed'):
        raise PlacedCheckpointError(
            'checkpoint is not a guardian walker document')
    return {'identity': _journey_identity_block(document['identity']),
            'origin': _journey_walk_origin_block(document['origin']),
            'walker': _guardian_walker_block(document['walker'])}


def decode_guardian_walk_checkpoint(payload, expected_identity,
                                    expected_origin, resource_blobs,
                                    expected_session, evaluation_digest,
                                    items_pak, sdb_pak):
    document = _json_loads(payload)
    _keys(document, ('schema', 'profile', 'boundary', 'identity', 'origin',
                     'committed', 'session', 'evaluation_sha256',
                     'resource_sha256', 'owner', 'script_owners', 'requests',
                     'diary', 'walker'), 'checkpoint')
    if (document['schema'] != GUARDIAN_WALK_SCHEMA
            or document['profile'] != GUARDIAN_WALK_PROFILE
            or document['boundary'] != 'closed'):
        raise PlacedCheckpointError(
            'checkpoint is not a guardian walker document')
    if document['identity'] != _journey_identity_block(expected_identity):
        raise PlacedCheckpointError(
            'checkpoint guardian identity does not match the reconstructed route')
    if document['origin'] != _journey_walk_origin_block(expected_origin):
        raise PlacedCheckpointError(
            'checkpoint restart origin does not match this invocation')
    if document['evaluation_sha256'] != _digest(evaluation_digest):
        raise PlacedCheckpointError(
            'checkpoint evaluation snapshot does not match the configured packaged grants')
    if not _resource_identity_matches(document['resource_sha256'], resource_blobs):
        raise PlacedCheckpointError(
            'checkpoint resource identity does not match the configured sources')
    stored_session = _session_block(document['session'])
    expected_block = _session_block(expected_session)
    for key in _SESSION_KEYS:
        left, right = stored_session[key], expected_block[key]
        if isinstance(left, dict) or isinstance(right, dict):
            if left != right:
                raise PlacedCheckpointError(
                    'checkpoint session %r does not match this session' % key)
        elif not _session_value_matches(stored_session, key, left, right):
            raise PlacedCheckpointError(
                'checkpoint session %r does not match this session' % key)
    committed = _owner_committed_block(document['committed'])
    if committed != GUARDIAN_WALK_COMMITTED:
        raise PlacedCheckpointError(
            'guardian committed overrides are not the earned close state')
    owner = _decode_owner_block(document['owner'], items_pak, sdb_pak)
    items = tuple((item.kind, item.item_reference, item.amount,
                   item.raw_flags, item.stack_limit)
                  for item in owner.current_owner.items)
    if items != FAREWELL_ITEMS:
        raise PlacedCheckpointError(
            'guardian Hero owner is not the exact earned bracelet state')
    script_owners = _decode_script_owners_block(
        document['script_owners'], sdb_pak)
    if script_owners:
        raise PlacedCheckpointError(
            'the guardian checkpoint cannot carry script-person item moves')
    requests = _farewell_requests_block(document['requests'])
    diary = _decode_farewell_diary_block(document['diary'])
    walker = _guardian_walker_block(document['walker'])
    origin = _journey_walk_origin_block(document['origin'])
    identity = _journey_identity_block(document['identity'])
    if identity['entry_point'] != GUARDIAN_WALK_ENTRY:
        raise PlacedCheckpointError(
            'guardian checkpoint entry is not the packaged L1_1 entry')
    return committed, owner, requests, diary, walker, origin


def save_guardian_walk_checkpoint(path, identity, committed, owner, walker,
                                  origin, resource_blobs, session_values,
                                  evaluation_digest, items_pak, sdb_pak,
                                  requests, diary, script_owners=None):
    path = resolve_path(path)
    payload = encode_guardian_walk_checkpoint(
        identity, committed, owner, walker, origin, resource_blobs,
        session_values, evaluation_digest, items_pak, sdb_pak, requests,
        diary, script_owners=script_owners)
    return _atomic_write(path, payload)


PAID_L10_SCHEMA = 18
PAID_L10_PROFILE = 'calculated-placed-paid-l10-journey-v1'
PAID_L10_ORIGIN = {'level': 'l10_1', 'target': [210, 125]}
PAID_L10_RECIPIENT = 'L10.P543_Anarchists_Agent'
PAID_L10_ITEM = 'MON_1_0_1'


def _paid_l10_origin_block(origin):
    if not isinstance(origin, dict):
        raise PlacedCheckpointError('paid origin must be an object')
    _keys(origin, ('level', 'target', 'area_key', 'seed', 'start'), 'origin')
    block = _owner_identity_block({key: origin[key] for key in
                                   ('level', 'target', 'area_key', 'seed')})
    if (block['level'].casefold() != PAID_L10_ORIGIN['level']
            or list(block['target']) != PAID_L10_ORIGIN['target']):
        raise PlacedCheckpointError('paid restart origin is not l10_1 commander')
    if (not isinstance(origin['start'], (list, tuple))
            or len(origin['start']) != 2
            or not all(isinstance(v, int) and not isinstance(v, bool) and v >= 0
                       for v in origin['start'])):
        raise PlacedCheckpointError('paid origin start is invalid')
    return {'level': block['level'], 'target': block['target'],
            'area_key': block['area_key'], 'seed': block['seed'],
            'start': [int(origin['start'][0]), int(origin['start'][1])]}


def _paid_l10_walker_block(walker):
    if not isinstance(walker, dict):
        raise PlacedCheckpointError('paid walker must be an object')
    lattice = _walker_lattice(walker)
    if (str(walker['level']).casefold() != 'l10_2'
            or not isinstance(walker['target'], (list, tuple))
            or len(walker['target']) != 2
            or not all(isinstance(v, int) and not isinstance(v, bool) and v >= 0
                       for v in walker['target'])
            or not isinstance(walker['start'], (list, tuple))
            or len(walker['start']) != 2
            or not all(isinstance(v, int) and not isinstance(v, bool) and v >= 0
                       for v in walker['start'])):
        raise PlacedCheckpointError('paid walker identity is unsupported')
    x = _u32(walker['x'], 'paid walker x')
    y = _u32(walker['y'], 'paid walker y')
    if _u32(walker['step'], 'paid walker step') != 12:
        raise PlacedCheckpointError('paid walker step must be 12')
    return {'level': 'l10_2', 'target': [int(walker['target'][0]),
                                         int(walker['target'][1])],
            'start': [int(walker['start'][0]), int(walker['start'][1])],
            'x': x, 'y': y, 'step': 12, **_walker_lattice_tail(lattice, walker)}


def _paid_l10_pair(owner, ledger):
    rows = [(item.item_reference, item.amount)
            for item in owner.current_owner.items]
    if sorted(rows) != sorted([(812, 995), (532, 1)]):
        raise PlacedCheckpointError(
            'paid Hero owner is not exactly 812=995 and 532=1')
    if set(ledger) != {PAID_L10_RECIPIENT}:
        raise PlacedCheckpointError('paid recipient ledger has unsupported persons')
    rows = ledger.get(PAID_L10_RECIPIENT) or {}
    if set(rows) != {PAID_L10_ITEM} or int(rows.get(PAID_L10_ITEM)) != 5:
        raise PlacedCheckpointError('paid recipient is not MON_1_0_1=5')


def encode_paid_l10_checkpoint(identity, committed, owner, script_owners,
                               walker, origin, session_values, items_pak,
                               sdb_pak, resource_blobs, evaluation_digest):
    _paid_l10_pair(owner, script_owners)
    document = {
        'schema': PAID_L10_SCHEMA,
        'profile': PAID_L10_PROFILE,
        'boundary': 'closed',
        'identity': _journey_identity_block(identity),
        'origin': _paid_l10_origin_block(origin),
        'committed': _owner_committed_block(committed),
        'session': _session_block(session_values),
        'evaluation_sha256': _digest(evaluation_digest),
        'resource_sha256': resource_fingerprints(resource_blobs),
        'owner': _owner_block(owner, items_pak, sdb_pak),
        'script_owners': _script_owners_block(script_owners, sdb_pak),
        'walker': _paid_l10_walker_block(walker),
    }
    return json.dumps(document, sort_keys=True,
                      ensure_ascii=False).encode('utf-8')


def read_paid_l10_identity(payload):
    document = _json_loads(payload)
    _keys(document, ('schema', 'profile', 'boundary', 'identity', 'origin',
                     'committed', 'session', 'evaluation_sha256',
                     'resource_sha256', 'owner', 'script_owners',
                     'walker'), 'checkpoint')
    if (document['schema'] != PAID_L10_SCHEMA
            or document['profile'] != PAID_L10_PROFILE
            or document['boundary'] != 'closed'):
        raise PlacedCheckpointError('checkpoint is not a paid l10 document')
    return {'identity': _journey_identity_block(document['identity']),
            'origin': _paid_l10_origin_block(document['origin']),
            'walker': _paid_l10_walker_block(document['walker'])}


def decode_paid_l10_checkpoint(payload, expected_identity, expected_origin,
                               expected_session, items_pak, sdb_pak,
                               resource_blobs, evaluation_digest):
    document = _json_loads(payload)
    _keys(document, ('schema', 'profile', 'boundary', 'identity', 'origin',
                     'committed', 'session', 'evaluation_sha256',
                     'resource_sha256', 'owner', 'script_owners',
                     'walker'), 'checkpoint')
    if (document['schema'] != PAID_L10_SCHEMA
            or document['profile'] != PAID_L10_PROFILE
            or document['boundary'] != 'closed'):
        raise PlacedCheckpointError('checkpoint is not a paid l10 document')
    if document['identity'] != _journey_identity_block(expected_identity):
        raise PlacedCheckpointError(
            'paid identity does not match the reconstructed route')
    if document['origin'] != _paid_l10_origin_block(expected_origin):
        raise PlacedCheckpointError(
            'paid restart origin does not match this invocation')
    if document['session'] != _session_block(expected_session):
        raise PlacedCheckpointError('paid session values do not match')
    if document['evaluation_sha256'] != _digest(evaluation_digest):
        raise PlacedCheckpointError('paid evaluation identity does not match')
    if not _resource_identity_matches(document['resource_sha256'], resource_blobs):
        raise PlacedCheckpointError('paid resource identity does not match')
    owner = _decode_owner_block(document['owner'], items_pak, sdb_pak)
    ledger = _decode_script_owners_block(document['script_owners'], sdb_pak)
    _paid_l10_pair(owner, ledger)
    return {'committed': _owner_committed_block(document['committed']),
            'owner': owner, 'script_owners': ledger,
            'walker': _paid_l10_walker_block(document['walker']),
            'origin': _paid_l10_origin_block(document['origin'])}


def save_paid_l10_checkpoint(path, identity, committed, owner, script_owners,
                             walker, origin, session_values, items_pak, sdb_pak,
                             resource_blobs, evaluation_digest):
    path = resolve_path(path)
    payload = encode_paid_l10_checkpoint(
        identity, committed, owner, script_owners, walker, origin,
        session_values, items_pak, sdb_pak, resource_blobs,
        evaluation_digest)
    return _atomic_write(path, payload)


L10_5_WALK_SCHEMA = 20
L10_5_WALK_PROFILE = 'calculated-placed-l10_5-commander-walk-closed-progress-v1'
L10_5_ENTRY = {
    'name': 'L10_5_e_L10_1', 'x': 90, 'y': 126, 'direction': 0,
    'source_level': 'l10_1', 'script_name': 'tg_exit_L10_5.scr',
    'target_level': 'L10_5'}
L10_5_DESTINATION = {'level': 'l10_5', 'target': [90, 126]}
L10_5_ORIGIN = {'level': 'l10_1', 'target': [210, 125],
                'area_key': 'RL_5', 'seed': 12345}
L10_5_COMMITTED = {'L12_Colonel_povtor': 1.0,
                   'L13_female1_povtor': 1.0}


def _l10_5_identity_block(identity):
    block = _journey_identity_block(identity)
    entry = dict(block['entry_point'])
    if (entry.get('target_level', '').casefold() != 'l10_5'
            or entry.get('source_level', '').casefold() != 'l10_1'
            or entry.get('script_name') != 'tg_exit_L10_5.scr'
            or entry.get('name') != 'L10_5_e_L10_1'
            or entry.get('x') != 90 or entry.get('y') != 126
            or entry.get('direction') != 0
            or block.get('level', '').casefold() != 'l10_5'
            or block.get('target') != [90, 126]):
        raise PlacedCheckpointError(
            'l10_5 checkpoint identity is not the reached P551 visit')
    entry['target_level'] = 'L10_5'
    block['entry_point'] = entry
    return block


def _l10_5_origin_block(origin):
    block = _journey_walk_origin_block(origin, L10_5_ORIGIN)
    if block['level'].casefold() != 'l10_1' or block['target'] != [210, 125]:
        raise PlacedCheckpointError(
            'l10_5 checkpoint origin is not the Commander l10_1 start')
    return block


def _l10_5_walker_block(walker):
    """The reached P551 visit may stop off the l10_1-origin 12px lattice."""
    if not isinstance(walker, dict):
        raise PlacedCheckpointError('l10_5 walker must be an object')
    lattice = _walker_lattice(walker)
    if (str(walker['level']).casefold() != 'l10_5'
            or list(walker['target']) != [90, 126]
            or not isinstance(walker['start'], (list, tuple))
            or len(walker['start']) != 2
            or not all(isinstance(v, int) and not isinstance(v, bool)
                       and v >= 0 for v in walker['start'])):
        raise PlacedCheckpointError(
            'l10_5 walker identity is not the reached P551 destination')
    x = _u32(walker['x'], 'l10_5 walker x')
    y = _u32(walker['y'], 'l10_5 walker y')
    if _u32(walker['step'], 'l10_5 walker step') != 12:
        raise PlacedCheckpointError('l10_5 walker step must be 12')
    return {'level': 'l10_5', 'target': [90, 126],
            'start': [int(walker['start'][0]), int(walker['start'][1])],
            'x': x, 'y': y, 'step': 12, **_walker_lattice_tail(lattice, walker)}


def _l10_5_owner(owner):
    """Exactly one sword and one wallet row, in either order."""
    items = tuple((item.kind, item.item_reference, item.amount,
                   item.raw_flags, item.stack_limit)
                  for item in owner.current_owner.items)
    rows = sorted((item[1], item[2]) for item in items)
    if rows != [(532, 1), (812, 1000)]:
        raise PlacedCheckpointError(
            'l10_5 checkpoint owner must have exactly one 532x1 row and one '
            '812x1000 row')
    return items


def encode_l10_5_walk_checkpoint(identity, committed, owner, walker, origin,
                                 resource_blobs, session_values,
                                 evaluation_digest, items_pak, sdb_pak,
                                 script_owners=None):
    if _owner_committed_block(committed) != L10_5_COMMITTED:
        raise PlacedCheckpointError(
            'l10_5 committed state is not the closed P551 scalar pair')
    items = _l10_5_owner(owner)
    if _script_owners_block(script_owners or {}, sdb_pak):
        raise PlacedCheckpointError(
            'the l10_5 checkpoint cannot carry script-person item moves')
    document = {
        'schema': L10_5_WALK_SCHEMA,
        'profile': L10_5_WALK_PROFILE,
        'boundary': 'closed',
        'identity': _l10_5_identity_block(identity),
        'origin': _l10_5_origin_block(origin),
        'committed': _owner_committed_block(committed),
        'session': _session_block(session_values),
        'evaluation_sha256': _digest(evaluation_digest),
        'resource_sha256': resource_fingerprints(resource_blobs),
        'owner': _owner_block(owner, items_pak, sdb_pak),
        'script_owners': _script_owners_block(script_owners or {}, sdb_pak),
        'walker': _l10_5_walker_block(walker),
    }
    return json.dumps(document, sort_keys=True,
                      ensure_ascii=False).encode('utf-8')


def read_l10_5_walk_identity(payload):
    document = _json_loads(payload)
    _keys(document, ('schema', 'profile', 'boundary', 'identity', 'origin',
                     'committed', 'session', 'evaluation_sha256',
                     'resource_sha256', 'owner', 'script_owners', 'walker'),
          'checkpoint')
    if (document['schema'] != L10_5_WALK_SCHEMA
            or document['profile'] != L10_5_WALK_PROFILE
            or document['boundary'] != 'closed'):
        raise PlacedCheckpointError(
            'checkpoint is not an l10_5 P551 visit document')
    return {'identity': _l10_5_identity_block(document['identity']),
            'origin': _l10_5_origin_block(document['origin']),
            'walker': _l10_5_walker_block(document['walker'])}


def decode_l10_5_walk_checkpoint(payload, expected_identity, resource_blobs,
                                 expected_session, evaluation_digest,
                                 items_pak, sdb_pak):
    document = _json_loads(payload)
    _keys(document, ('schema', 'profile', 'boundary', 'identity', 'origin',
                     'committed', 'session', 'evaluation_sha256',
                     'resource_sha256', 'owner', 'script_owners', 'walker'),
          'checkpoint')
    if (document['schema'] != L10_5_WALK_SCHEMA
            or document['profile'] != L10_5_WALK_PROFILE
            or document['boundary'] != 'closed'):
        raise PlacedCheckpointError(
            'checkpoint is not an l10_5 P551 visit document')
    if document['identity'] != _l10_5_identity_block(expected_identity):
        raise PlacedCheckpointError(
            'l10_5 checkpoint identity does not match the authored edge')
    if document['evaluation_sha256'] != _digest(evaluation_digest):
        raise PlacedCheckpointError(
            'l10_5 evaluation snapshot does not match the packaged grants')
    if not _resource_identity_matches(document['resource_sha256'], resource_blobs):
        raise PlacedCheckpointError(
            'l10_5 resource identity does not match the configured sources')
    stored_session = _session_block(document['session'])
    expected_block = _session_block(expected_session)
    for key in _SESSION_KEYS:
        left, right = stored_session[key], expected_block[key]
        if isinstance(left, dict) or isinstance(right, dict):
            if left != right:
                raise PlacedCheckpointError(
                    'l10_5 session %r does not match this session' % key)
        elif not _session_value_matches(stored_session, key, left, right):
            raise PlacedCheckpointError(
                'l10_5 session %r does not match this session' % key)
    committed = _owner_committed_block(document['committed'])
    if committed != L10_5_COMMITTED:
        raise PlacedCheckpointError(
            'l10_5 committed state is not the closed P551 scalar pair')
    owner = _decode_owner_block(document['owner'], items_pak, sdb_pak)
    _l10_5_owner(owner)
    script_owners = _decode_script_owners_block(
        document['script_owners'], sdb_pak)
    if script_owners:
        raise PlacedCheckpointError(
            'the l10_5 checkpoint cannot carry script-person item moves')
    walker = _l10_5_walker_block(document['walker'])
    origin = _l10_5_origin_block(document['origin'])
    return committed, owner, walker, origin


def save_l10_5_walk_checkpoint(path, identity, committed, owner, walker,
                               origin, resource_blobs, session_values,
                               evaluation_digest, items_pak, sdb_pak,
                               script_owners=None):
    path = resolve_path(path)
    payload = encode_l10_5_walk_checkpoint(
        identity, committed, owner, walker, origin, resource_blobs,
        session_values, evaluation_digest, items_pak, sdb_pak,
        script_owners=script_owners)
    return _atomic_write(path, payload)


L21_2_WALK_SCHEMA = 21
L21_2_WALK_PROFILE = 'calculated-placed-l21_2-commander-walk-closed-progress-v1'
L21_2_ENTRY = {
    'name': 'L21_2_e_L10_5', 'x': 95, 'y': 338, 'direction': 0,
    'source_level': 'l10_5', 'script_name': 'tg_exit_L21_2.scr',
    'target_level': 'L21_2'}
L21_2_DESTINATION = {'level': 'l21_2', 'target': [95, 338]}
L21_2_COMMITTED = {'L12_Colonel_povtor': 1.0,
                   'L13_female1_povtor': 1.0}
L21_2_PAID_COMMITTED = {'L12_Colonel_povtor': 2.0,
                        'L13_female1_povtor': 1.0}
L21_2_UNPAID_ROWS = [(532, 1), (812, 1000)]
L21_2_PAID_ROWS = [(532, 1), (812, 995)]


def l21_2_walk_state(committed, owner, ledger):
    """Validate the earned unpaid cave or its observed paid continuation."""
    block = _owner_committed_block(committed)
    rows = sorted((item.item_reference, item.amount)
                  for item in owner.current_owner.items)
    ledger = dict(ledger or {})
    if rows == L21_2_UNPAID_ROWS:
        if ledger:
            raise PlacedCheckpointError(
                'unpaid l21_2 cave carries a recipient ledger')
        if block != L21_2_COMMITTED:
            raise PlacedCheckpointError(
                'l21_2 committed state is not the earned scalar pair')
        return block, {}
    if rows == L21_2_PAID_ROWS:
        _paid_l10_pair(owner, ledger)
        if block != L21_2_PAID_COMMITTED:
            raise PlacedCheckpointError(
                'paid l21_2 committed state is not Colonel2 plus the P551 '
                'scalar')
        return block, ledger
    raise PlacedCheckpointError(
        'l21_2 checkpoint owner is neither 812x1000+532x1 unpaid nor '
        '812x995+532x1 paid')


def _l21_2_identity_block(identity):
    block = _journey_identity_block(identity)
    entry = dict(block['entry_point'])
    if (entry.get('target_level', '').casefold() != 'l21_2'
            or entry.get('source_level', '').casefold() != 'l10_5'
            or entry.get('script_name') != 'tg_exit_L21_2.scr'
            or entry.get('name') != 'L21_2_e_L10_5'
            or entry.get('x') != 95 or entry.get('y') != 338
            or entry.get('direction') != 0
            or block.get('level', '').casefold() != 'l21_2'
            or block.get('target') != [95, 338]):
        raise PlacedCheckpointError(
            'l21_2 checkpoint identity is not the reached cave entry')
    entry['target_level'] = 'L21_2'
    block['entry_point'] = entry
    return block


def _l21_2_origin_block(origin):
    block = _journey_walk_origin_block(origin, L10_5_ORIGIN)
    if block['level'].casefold() != 'l10_1' or block['target'] != [210, 125]:
        raise PlacedCheckpointError(
            'l21_2 checkpoint origin is not the Commander l10_1 start')
    return block


def _l21_2_walker_block(walker):
    if not isinstance(walker, dict):
        raise PlacedCheckpointError('l21_2 walker must be an object')
    lattice = _walker_lattice(walker)
    if (str(walker['level']).casefold() != 'l21_2'
            or list(walker['target']) != [95, 338]
            or not isinstance(walker['start'], (list, tuple))
            or len(walker['start']) != 2
            or not all(isinstance(v, int) and not isinstance(v, bool)
                       and v >= 0 for v in walker['start'])):
        raise PlacedCheckpointError(
            'l21_2 walker identity is not the cave destination')
    x = _u32(walker['x'], 'l21_2 walker x')
    y = _u32(walker['y'], 'l21_2 walker y')
    if _u32(walker['step'], 'l21_2 walker step') != 12:
        raise PlacedCheckpointError('l21_2 walker step must be 12')
    return {'level': 'l21_2', 'target': [95, 338],
            'start': [int(walker['start'][0]), int(walker['start'][1])],
            'x': x, 'y': y, 'step': 12, **_walker_lattice_tail(lattice, walker)}


def _l21_2_owner(owner):
    items = tuple((item.kind, item.item_reference, item.amount,
                   item.raw_flags, item.stack_limit)
                  for item in owner.current_owner.items)
    rows = sorted((item[1], item[2]) for item in items)
    if rows != [(532, 1), (812, 1000)]:
        raise PlacedCheckpointError(
            'l21_2 checkpoint owner must have exactly one 532x1 row and one '
            '812x1000 row')
    return items


def encode_l21_2_walk_checkpoint(identity, committed, owner, walker, origin,
                                 resource_blobs, session_values,
                                 evaluation_digest, items_pak, sdb_pak,
                                 script_owners=None):
    script_owners = _script_owners_block(script_owners or {}, sdb_pak)
    committed, script_owners = l21_2_walk_state(
        committed, owner, script_owners)
    document = {
        'schema': L21_2_WALK_SCHEMA,
        'profile': L21_2_WALK_PROFILE,
        'boundary': 'closed',
        'identity': _l21_2_identity_block(identity),
        'origin': _l21_2_origin_block(origin),
        'committed': _owner_committed_block(committed),
        'session': _session_block(session_values),
        'evaluation_sha256': _digest(evaluation_digest),
        'resource_sha256': resource_fingerprints(resource_blobs),
        'owner': _owner_block(owner, items_pak, sdb_pak),
        'script_owners': script_owners,
        'walker': _l21_2_walker_block(walker),
    }
    return json.dumps(document, sort_keys=True,
                      ensure_ascii=False).encode('utf-8')


def read_l21_2_walk_identity(payload):
    document = _json_loads(payload)
    _keys(document, ('schema', 'profile', 'boundary', 'identity', 'origin',
                     'committed', 'session', 'evaluation_sha256',
                     'resource_sha256', 'owner', 'script_owners', 'walker'),
          'checkpoint')
    if (document['schema'] != L21_2_WALK_SCHEMA
            or document['profile'] != L21_2_WALK_PROFILE
            or document['boundary'] != 'closed'):
        raise PlacedCheckpointError(
            'checkpoint is not an l21_2 cave visit document')
    return {'identity': _l21_2_identity_block(document['identity']),
            'origin': _l21_2_origin_block(document['origin']),
            'walker': _l21_2_walker_block(document['walker'])}


def decode_l21_2_walk_checkpoint(payload, expected_identity, resource_blobs,
                                 expected_session, evaluation_digest,
                                 items_pak, sdb_pak):
    document = _json_loads(payload)
    _keys(document, ('schema', 'profile', 'boundary', 'identity', 'origin',
                     'committed', 'session', 'evaluation_sha256',
                     'resource_sha256', 'owner', 'script_owners', 'walker'),
          'checkpoint')
    if (document['schema'] != L21_2_WALK_SCHEMA
            or document['profile'] != L21_2_WALK_PROFILE
            or document['boundary'] != 'closed'):
        raise PlacedCheckpointError(
            'checkpoint is not an l21_2 cave visit document')
    if document['identity'] != _l21_2_identity_block(expected_identity):
        raise PlacedCheckpointError(
            'l21_2 checkpoint identity does not match the authored cave edge')
    _l21_2_origin_block(document['origin'])
    if document['evaluation_sha256'] != _digest(evaluation_digest):
        raise PlacedCheckpointError(
            'l21_2 evaluation snapshot does not match the packaged grants')
    if not _resource_identity_matches(document['resource_sha256'], resource_blobs):
        raise PlacedCheckpointError(
            'l21_2 resource identity does not match the configured sources')
    stored_session = _session_block(document['session'])
    expected_block = _session_block(expected_session)
    for key in _SESSION_KEYS:
        left, right = stored_session[key], expected_block[key]
        if isinstance(left, dict) or isinstance(right, dict):
            if left != right:
                raise PlacedCheckpointError(
                    'l21_2 session %r does not match this session' % key)
        elif not _session_value_matches(stored_session, key, left, right):
            raise PlacedCheckpointError(
                'l21_2 session %r does not match this session' % key)
    committed = _owner_committed_block(document['committed'])
    owner = _decode_owner_block(document['owner'], items_pak, sdb_pak)
    script_owners = _decode_script_owners_block(
        document['script_owners'], sdb_pak)
    committed, script_owners = l21_2_walk_state(
        committed, owner, script_owners)
    walker = _l21_2_walker_block(document['walker'])
    origin = _l21_2_origin_block(document['origin'])
    return committed, owner, script_owners, walker, origin


def save_l21_2_walk_checkpoint(path, identity, committed, owner, walker,
                               origin, resource_blobs, session_values,
                               evaluation_digest, items_pak, sdb_pak,
                               script_owners=None):
    path = resolve_path(path)
    payload = encode_l21_2_walk_checkpoint(
        identity, committed, owner, walker, origin, resource_blobs,
        session_values, evaluation_digest, items_pak, sdb_pak,
        script_owners=script_owners)
    return _atomic_write(path, payload)


CAVE_RETURN_WALK_SCHEMA = 22
CAVE_RETURN_WALK_PROFILE = (
    'calculated-placed-cave-returned-commander-walk-closed-progress-v1')
CAVE_RETURN_ENTRY = {
    'name': 'L10_1_e_L10_5', 'x': 14, 'y': 142, 'direction': 6,
    'source_level': 'l10_5', 'script_name': 'tg_exit_L10_1.scr',
    'target_level': 'L10_1'}
CAVE_RETURN_DESTINATION = {'level': 'l10_1', 'target': [210, 125]}
CAVE_RETURN_COMMITTED = {'L12_Colonel_povtor': 2.0,
                         'L13_female1_povtor': 1.0}
CAVE_RETURN_COMMITTED_STATES = (
    CAVE_RETURN_COMMITTED,
    {'L12_Colonel_povtor': 1.0, 'L13_female1_povtor': 1.0},
)


def cave_return_committed_state(committed):
    """Return the exact sourced cave-side Commander state or refuse it."""
    block = _owner_committed_block(committed)
    if block not in CAVE_RETURN_COMMITTED_STATES:
        raise PlacedCheckpointError(
            'cave-return committed state is not Colonel1 or 2 plus the '
            'P551 scalar')
    return block


def is_cave_return_committed(committed):
    try:
        cave_return_committed_state(committed)
    except PlacedCheckpointError:
        return False
    return True


CAVE_RETURN_UNPAID_ROWS = [(532, 1), (812, 1000)]
CAVE_RETURN_PAID_ROWS = [(532, 1), (812, 995)]


def cave_return_walk_state(committed, owner, ledger):
    """Validate the unpaid or paid cave-side Commander return phases."""
    block = cave_return_committed_state(committed)
    rows = sorted((item.item_reference, item.amount)
                  for item in owner.current_owner.items)
    ledger = dict(ledger or {})
    if rows == CAVE_RETURN_UNPAID_ROWS:
        if ledger:
            raise PlacedCheckpointError(
                'unpaid cave-return state carries a recipient ledger')
        return block, {}
    if rows == CAVE_RETURN_PAID_ROWS:
        _paid_l10_pair(owner, ledger)
        return block, ledger
    raise PlacedCheckpointError(
        'cave-return owner is neither 812x1000+532x1 unpaid nor '
        '812x995+532x1 paid')


def _cave_return_identity_block(identity):
    block = _journey_identity_block(identity)
    entry = dict(block['entry_point'])
    if (entry.get('target_level', '').casefold() != 'l10_1'
            or entry.get('source_level', '').casefold() != 'l10_5'
            or entry.get('script_name') != 'tg_exit_L10_1.scr'
            or entry.get('name') != 'L10_1_e_L10_5'
            or entry.get('x') != 14 or entry.get('y') != 142
            or entry.get('direction') != 6
            or block.get('level', '').casefold() != 'l10_1'
            or block.get('target') != [210, 125]):
        raise PlacedCheckpointError(
            'cave-return checkpoint identity is not the reached Commander state')
    entry['target_level'] = 'L10_1'
    block['entry_point'] = entry
    return block


def _cave_return_origin_block(origin):
    block = _journey_walk_origin_block(origin, L10_5_ORIGIN)
    if block['level'].casefold() != 'l10_1' or block['target'] != [210, 125]:
        raise PlacedCheckpointError(
            'cave-return origin is not the Commander l10_1 start')
    return block


def _cave_return_walker_block(walker):
    if not isinstance(walker, dict):
        raise PlacedCheckpointError('cave-return walker must be an object')
    lattice = _walker_lattice(walker)
    if (str(walker['level']).casefold() != 'l10_1'
            or list(walker['target']) != [210, 125]
            or not isinstance(walker['start'], (list, tuple))
            or len(walker['start']) != 2
            or not all(isinstance(v, int) and not isinstance(v, bool)
                       and v >= 0 for v in walker['start'])):
        raise PlacedCheckpointError(
            'cave-return walker identity is not the Commander destination')
    x = _u32(walker['x'], 'cave-return walker x')
    y = _u32(walker['y'], 'cave-return walker y')
    if _u32(walker['step'], 'cave-return walker step') != 12:
        raise PlacedCheckpointError('cave-return walker step must be 12')
    return {'level': 'l10_1', 'target': [210, 125],
            'start': [int(walker['start'][0]), int(walker['start'][1])],
            'x': x, 'y': y, 'step': 12, **_walker_lattice_tail(lattice, walker)}


def _cave_return_owner(owner):
    items = tuple((item.kind, item.item_reference, item.amount,
                   item.raw_flags, item.stack_limit)
                  for item in owner.current_owner.items)
    rows = sorted((item[1], item[2]) for item in items)
    if rows != [(532, 1), (812, 1000)]:
        raise PlacedCheckpointError(
            'cave-return owner must have exactly one 532x1 row and one '
            '812x1000 row')
    return items


def encode_cave_return_walk_checkpoint(identity, committed, owner, walker,
                                       origin, resource_blobs, session_values,
                                       evaluation_digest, items_pak, sdb_pak,
                                       script_owners=None):
    script_owners = _script_owners_block(script_owners or {}, sdb_pak)
    committed, script_owners = cave_return_walk_state(
        committed, owner, script_owners)
    document = {
        'schema': CAVE_RETURN_WALK_SCHEMA,
        'profile': CAVE_RETURN_WALK_PROFILE,
        'boundary': 'closed',
        'identity': _cave_return_identity_block(identity),
        'origin': _cave_return_origin_block(origin),
        'committed': _owner_committed_block(committed),
        'session': _session_block(session_values),
        'evaluation_sha256': _digest(evaluation_digest),
        'resource_sha256': resource_fingerprints(resource_blobs),
        'owner': _owner_block(owner, items_pak, sdb_pak),
        'script_owners': script_owners,
        'walker': _cave_return_walker_block(walker),
    }
    return json.dumps(document, sort_keys=True,
                      ensure_ascii=False).encode('utf-8')


def read_cave_return_walk_identity(payload):
    document = _json_loads(payload)
    _keys(document, ('schema', 'profile', 'boundary', 'identity', 'origin',
                     'committed', 'session', 'evaluation_sha256',
                     'resource_sha256', 'owner', 'script_owners', 'walker'),
          'checkpoint')
    if (document['schema'] != CAVE_RETURN_WALK_SCHEMA
            or document['profile'] != CAVE_RETURN_WALK_PROFILE
            or document['boundary'] != 'closed'):
        raise PlacedCheckpointError(
            'checkpoint is not a cave-returned Commander document')
    return {'identity': _cave_return_identity_block(document['identity']),
            'origin': _cave_return_origin_block(document['origin']),
            'walker': _cave_return_walker_block(document['walker'])}


def decode_cave_return_walk_checkpoint(payload, expected_identity,
                                       resource_blobs, expected_session,
                                       evaluation_digest, items_pak, sdb_pak,
                                       paid_resource_blobs=None):
    document = _json_loads(payload)
    _keys(document, ('schema', 'profile', 'boundary', 'identity', 'origin',
                     'committed', 'session', 'evaluation_sha256',
                     'resource_sha256', 'owner', 'script_owners', 'walker'),
          'checkpoint')
    if (document['schema'] != CAVE_RETURN_WALK_SCHEMA
            or document['profile'] != CAVE_RETURN_WALK_PROFILE
            or document['boundary'] != 'closed'):
        raise PlacedCheckpointError(
            'checkpoint is not a cave-returned Commander document')
    if document['identity'] != _cave_return_identity_block(expected_identity):
        raise PlacedCheckpointError(
            'cave-return identity does not match the authored return')
    _cave_return_origin_block(document['origin'])
    if document['evaluation_sha256'] != _digest(evaluation_digest):
        raise PlacedCheckpointError(
            'cave-return evaluation snapshot does not match the packaged grants')
    stored_session = _session_block(document['session'])
    expected_block = _session_block(expected_session)
    for key in _SESSION_KEYS:
        left, right = stored_session[key], expected_block[key]
        if isinstance(left, dict) or isinstance(right, dict):
            if left != right:
                raise PlacedCheckpointError(
                    'cave-return session %r does not match this session' % key)
        elif not _session_value_matches(stored_session, key, left, right):
            raise PlacedCheckpointError(
                'cave-return session %r does not match this session' % key)
    committed = cave_return_committed_state(document['committed'])
    owner = _decode_owner_block(document['owner'], items_pak, sdb_pak)
    script_owners = _decode_script_owners_block(
        document['script_owners'], sdb_pak)
    committed, script_owners = cave_return_walk_state(
        committed, owner, script_owners)
    expected_resources = (paid_resource_blobs if script_owners
                          else resource_blobs)
    if expected_resources is None or not _resource_identity_matches(
            document['resource_sha256'], expected_resources):
        raise PlacedCheckpointError(
            'cave-return resource identity does not match the configured sources')
    walker = _cave_return_walker_block(document['walker'])
    origin = _cave_return_origin_block(document['origin'])
    return committed, owner, script_owners, walker, origin


def save_cave_return_walk_checkpoint(path, identity, committed, owner, walker,
                                     origin, resource_blobs, session_values,
                                     evaluation_digest, items_pak, sdb_pak,
                                     script_owners=None):
    path = resolve_path(path)
    payload = encode_cave_return_walk_checkpoint(
        identity, committed, owner, walker, origin, resource_blobs,
        session_values, evaluation_digest, items_pak, sdb_pak,
        script_owners=script_owners)
    return _atomic_write(path, payload)


PALACE_CAVE_WALK_SCHEMA = 23
PALACE_CAVE_WALK_PROFILE = (
    'calculated-placed-palace-cave-request-walk-closed-progress-v1')
PALACE_CAVE_ENTRY = {
    'name': 'L21_2_e_L10_2_1', 'x': 325, 'y': 322, 'direction': 0,
    'source_level': 'l10_2_1', 'script_name': 'tg_exit_L21_2.scr',
    'target_level': 'L21_2'}
PALACE_CAVE_DESTINATION = {'level': 'l21_2', 'target': [325, 322]}
PALACE_CAVE_COMMITTED = {
    'L06_MarvCapital_s1_GetAmulet': 41.0,
    'L12_Colonel_povtor': 2.0,
    'L13_female1_povtor': 1.0,
}
PALACE_CAVE_REQUESTS = (
    {'command_id': RS_STAGE_ENABLE, 'reference': 'never',
     'stage_reference': 'never_8'},
    {'command_id': RS_STAGE_COMPLETE, 'reference': 'never',
     'stage_reference': 'never_7'},
)


def palace_cave_committed_block(committed):
    block = _owner_committed_block(committed)
    if block != PALACE_CAVE_COMMITTED:
        raise PlacedCheckpointError(
            'palace cave committed state is not the exact pre-L11 earned '
            'palace progress')
    return block


def _palace_cave_requests_block(requests):
    if isinstance(requests, str) or not isinstance(requests, (list, tuple)):
        raise PlacedCheckpointError('palace cave requests must be a sequence')
    rows = []
    for request in requests:
        if not isinstance(request, dict):
            raise PlacedCheckpointError('a palace cave request is not an object')
        if set(request) != {'command_id', 'reference', 'stage_reference'}:
            raise PlacedCheckpointError(
                'a palace cave request must carry exactly command_id, '
                'reference and stage_reference')
        if (not isinstance(request['command_id'], int)
                or isinstance(request['command_id'], bool)):
            raise PlacedCheckpointError(
                'palace cave request command id is not an integer')
        if (not isinstance(request['reference'], str)
                or not request['reference']):
            raise PlacedCheckpointError(
                'palace cave request reference is empty')
        if (not isinstance(request['stage_reference'], str)
                or not request['stage_reference']):
            raise PlacedCheckpointError(
                'palace cave request stage_reference is empty')
        rows.append({'command_id': request['command_id'],
                     'reference': request['reference'],
                     'stage_reference': request['stage_reference']})
    if rows != list(PALACE_CAVE_REQUESTS):
        raise PlacedCheckpointError(
            'palace cave requests are not the exact ordered P251 pair')
    return rows


def palace_cave_walk_state(committed, owner, ledger, requests):
    block = palace_cave_committed_block(committed)
    rows = _palace_cave_requests_block(requests)
    _paid_l10_pair(owner, ledger)
    return block, rows, dict(ledger or {})


def _palace_cave_identity_block(identity):
    block = _journey_identity_block(identity)
    entry = dict(block['entry_point'])
    if (entry.get('target_level', '').casefold() != 'l21_2'
            or entry.get('source_level', '').casefold() != 'l10_2_1'
            or entry.get('script_name') != 'tg_exit_L21_2.scr'
            or entry.get('name') != 'L21_2_e_L10_2_1'
            or entry.get('x') != 325 or entry.get('y') != 322
            or entry.get('direction') != 0
            or block.get('level', '').casefold() != 'l21_2'
            or block.get('target') != [325, 322]):
        raise PlacedCheckpointError(
            'palace cave checkpoint identity is not the reached cave entry')
    entry['target_level'] = 'L21_2'
    block['entry_point'] = entry
    return block


def _palace_cave_origin_block(origin):
    block = _journey_walk_origin_block(origin, L10_5_ORIGIN)
    if block['level'].casefold() != 'l10_1' or block['target'] != [210, 125]:
        raise PlacedCheckpointError(
            'palace cave checkpoint origin is not the Commander l10_1 start')
    return block


def _palace_cave_walker_block(walker):
    if not isinstance(walker, dict):
        raise PlacedCheckpointError('palace cave walker must be an object')
    lattice = _walker_lattice(walker)
    if (str(walker['level']).casefold() != 'l21_2'
            or list(walker['target']) != [325, 322]
            or not isinstance(walker['start'], (list, tuple))
            or len(walker['start']) != 2
            or not all(isinstance(v, int) and not isinstance(v, bool)
                       and v >= 0 for v in walker['start'])):
        raise PlacedCheckpointError(
            'palace cave walker identity is not the cave destination')
    x = _u32(walker['x'], 'palace cave walker x')
    y = _u32(walker['y'], 'palace cave walker y')
    if _u32(walker['step'], 'palace cave walker step') != 12:
        raise PlacedCheckpointError('palace cave walker step must be 12')
    return {'level': 'l21_2', 'target': [325, 322],
            'start': [int(walker['start'][0]), int(walker['start'][1])],
            'x': x, 'y': y, 'step': 12, **_walker_lattice_tail(lattice, walker)}


def encode_palace_cave_walk_checkpoint(identity, committed, owner, walker,
                                       origin, requests, resource_blobs,
                                       session_values, evaluation_digest,
                                       items_pak, sdb_pak, script_owners=None):
    script_owners = _script_owners_block(script_owners or {}, sdb_pak)
    if not isinstance(committed, dict):
        raise PlacedCheckpointError('committed overrides must be an object')
    committed_block, request_block, script_owners = palace_cave_walk_state(
        committed, owner, script_owners, requests)
    document = {
        'schema': PALACE_CAVE_WALK_SCHEMA,
        'profile': PALACE_CAVE_WALK_PROFILE,
        'boundary': 'closed',
        'identity': _palace_cave_identity_block(identity),
        'origin': _palace_cave_origin_block(origin),
        'committed': committed_block,
        'session': _session_block(session_values),
        'evaluation_sha256': _digest(evaluation_digest),
        'resource_sha256': resource_fingerprints(resource_blobs),
        'owner': _owner_block(owner, items_pak, sdb_pak),
        'script_owners': script_owners,
        'requests': request_block,
        'walker': _palace_cave_walker_block(walker),
    }
    return json.dumps(document, sort_keys=True,
                      ensure_ascii=False).encode('utf-8')


def read_palace_cave_walk_identity(payload):
    document = _json_loads(payload)
    _keys(document, ('schema', 'profile', 'boundary', 'identity', 'origin',
                     'committed', 'session', 'evaluation_sha256',
                     'resource_sha256', 'owner', 'script_owners', 'requests',
                     'walker'), 'checkpoint')
    if (document['schema'] != PALACE_CAVE_WALK_SCHEMA
            or document['profile'] != PALACE_CAVE_WALK_PROFILE
            or document['boundary'] != 'closed'):
        raise PlacedCheckpointError(
            'checkpoint is not a palace cave request document')
    return {'identity': _palace_cave_identity_block(document['identity']),
            'origin': _palace_cave_origin_block(document['origin']),
            'walker': _palace_cave_walker_block(document['walker'])}


def decode_palace_cave_walk_checkpoint(payload, expected_identity,
                                       resource_blobs, expected_session,
                                       evaluation_digest, items_pak, sdb_pak):
    document = _json_loads(payload)
    _keys(document, ('schema', 'profile', 'boundary', 'identity', 'origin',
                     'committed', 'session', 'evaluation_sha256',
                     'resource_sha256', 'owner', 'script_owners', 'requests',
                     'walker'), 'checkpoint')
    if (document['schema'] != PALACE_CAVE_WALK_SCHEMA
            or document['profile'] != PALACE_CAVE_WALK_PROFILE
            or document['boundary'] != 'closed'):
        raise PlacedCheckpointError(
            'checkpoint is not a palace cave request document')
    if document['identity'] != _palace_cave_identity_block(expected_identity):
        raise PlacedCheckpointError(
            'palace cave identity does not match the authored cave edge')
    _palace_cave_origin_block(document['origin'])
    if document['evaluation_sha256'] != _digest(evaluation_digest):
        raise PlacedCheckpointError(
            'palace cave evaluation snapshot does not match the packaged grants')
    if not _resource_identity_matches(document['resource_sha256'], resource_blobs):
        raise PlacedCheckpointError(
            'palace cave resource identity does not match the configured sources')
    stored_session = _session_block(document['session'])
    expected_block = _session_block(expected_session)
    for key in _SESSION_KEYS:
        left, right = stored_session[key], expected_block[key]
        if isinstance(left, dict) or isinstance(right, dict):
            if left != right:
                raise PlacedCheckpointError(
                    'palace cave session %r does not match this session' % key)
        elif not _session_value_matches(stored_session, key, left, right):
            raise PlacedCheckpointError(
                'palace cave session %r does not match this session' % key)
    committed = _owner_committed_block(document['committed'])
    owner = _decode_owner_block(document['owner'], items_pak, sdb_pak)
    script_owners = _decode_script_owners_block(
        document['script_owners'], sdb_pak)
    committed, requests, script_owners = palace_cave_walk_state(
        committed, owner, script_owners, document['requests'])
    walker = _palace_cave_walker_block(document['walker'])
    origin = _palace_cave_origin_block(document['origin'])
    return committed, owner, script_owners, requests, walker, origin


def save_palace_cave_walk_checkpoint(path, identity, committed, owner, walker,
                                     origin, requests, resource_blobs,
                                     session_values, evaluation_digest,
                                     items_pak, sdb_pak, script_owners=None):
    path = resolve_path(path)
    payload = encode_palace_cave_walk_checkpoint(
        identity, committed, owner, walker, origin, requests, resource_blobs,
        session_values, evaluation_digest, items_pak, sdb_pak,
        script_owners=script_owners)
    return _atomic_write(path, payload)


# A closed Commander boundary after the earned reply 7651.  Schema23 cannot
# carry this state: it binds the cave entry, Colonel2 and Restart-lattice XY.
COMMANDER_CLOSE_SCHEMA = 25
COMMANDER_CLOSE_PROFILE = (
    'calculated-placed-commander-close-request-walk-v1')
COMMANDER_COMMITTED = {
    'L06_MarvCapital_s1_GetAmulet': 41.0,
    'L12_Colonel_povtor': 1.0,
    'L13_female1_povtor': 1.0,
}
COMMANDER_CLOSE_ENTRY = {
    'name': 'L10_1_e_L10_5', 'x': 14, 'y': 142, 'direction': 6,
    'source_level': 'l10_5', 'script_name': 'tg_exit_L10_1.scr',
    'target_level': 'L10_1'}
COMMANDER_CLOSE_DESTINATION = {'level': 'l10_1', 'target': [14, 142]}
COMMANDER_CLOSE_WALKER = {
    'start': [2400, 1125], 'x': 2454, 'y': 1183, 'step': 12}
# Legacy (void-lattice) pinned endpoint, accepted on load and
# normalized to the current constant above.
COMMANDER_CLOSE_WALKER_LEGACY_Y = 1186


def commander_close_committed_block(committed):
    block = _owner_committed_block(committed)
    if block != COMMANDER_COMMITTED:
        raise PlacedCheckpointError(
            'commander close committed state is not the exact post-7651 map')
    return block


def commander_close_state(committed, owner, ledger, requests):
    block = commander_close_committed_block(committed)
    rows = _palace_cave_requests_block(requests)
    _paid_l10_pair(owner, ledger)
    return block, rows, dict(ledger or {})


def _commander_close_identity_block(identity):
    block = _journey_identity_block(identity)
    entry = dict(block['entry_point'])
    if (entry.get('target_level', '').casefold() != 'l10_1'
            or entry.get('source_level', '').casefold() != 'l10_5'
            or entry.get('script_name') != 'tg_exit_L10_1.scr'
            or entry.get('name') != 'L10_1_e_L10_5'
            or entry.get('x') != 14 or entry.get('y') != 142
            or entry.get('direction') != 6
            or block.get('level', '').casefold() != 'l10_1'
            or block.get('target') != [14, 142]):
        raise PlacedCheckpointError(
            'commander close identity is not the reached capital entry')
    entry['target_level'] = 'L10_1'
    block['entry_point'] = entry
    return block


def _commander_close_walker_block(walker):
    if not isinstance(walker, dict):
        raise PlacedCheckpointError('commander close walker must be an object')
    lattice = _walker_lattice(walker)
    if (str(walker['level']).casefold() != 'l10_1'
            or list(walker['target']) != [14, 142]
            or list(walker['start']) != COMMANDER_CLOSE_WALKER['start']
            or _u32(walker['x'], 'walker x') != COMMANDER_CLOSE_WALKER['x']
            or _u32(walker['y'], 'walker y') not in (
                COMMANDER_CLOSE_WALKER['y'],
                COMMANDER_CLOSE_WALKER_LEGACY_Y)
            or _u32(walker['step'], 'walker step') != 12):
        raise PlacedCheckpointError(
            'commander close walker is not the earned post-7651 boundary')
    return dict(COMMANDER_CLOSE_DESTINATION,
                start=list(COMMANDER_CLOSE_WALKER['start']),
                x=COMMANDER_CLOSE_WALKER['x'],
                y=COMMANDER_CLOSE_WALKER['y'], step=12)


def _commander_close_origin_block(origin):
    block = _journey_walk_origin_block(origin, L10_5_ORIGIN)
    if block['level'].casefold() != 'l10_1' or block['target'] != [210, 125]:
        raise PlacedCheckpointError(
            'commander close origin is not the Commander l10_1 start')
    return block


def encode_commander_close_checkpoint(
        identity, committed, owner, walker, origin, requests, resource_blobs,
        session_values, evaluation_digest, items_pak, sdb_pak,
        script_owners=None, calculated_quests=None):
    script_owners = _script_owners_block(script_owners or {}, sdb_pak)
    if not isinstance(committed, dict):
        raise PlacedCheckpointError('committed overrides must be an object')
    block, request_block, script_owners = commander_close_state(
        committed, owner, script_owners, requests)
    origin_block = _commander_close_origin_block(origin)
    walker_block = _commander_close_walker_block(walker)
    if (origin_block.get('start') != COMMANDER_CLOSE_WALKER['start']
            or walker_block['start'] != COMMANDER_CLOSE_WALKER['start']):
        raise PlacedCheckpointError(
            'commander close origin and walker must share the earned Restart')
    document = {
        'schema': COMMANDER_CLOSE_SCHEMA,
        'profile': COMMANDER_CLOSE_PROFILE,
        'boundary': 'closed',
        'identity': _commander_close_identity_block(identity),
        'origin': _commander_close_origin_block(origin),
        'committed': block,
        'session': _session_block(session_values),
        'evaluation_sha256': _digest(evaluation_digest),
        'resource_sha256': resource_fingerprints(resource_blobs),
        'owner': _owner_block(owner, items_pak, sdb_pak),
        'script_owners': script_owners,
        'requests': request_block,
        'walker': _commander_close_walker_block(walker),
    }
    return _encode_commander_document(document, calculated_quests)


def _commander_close_document(payload):
    document = _json_loads(payload)
    expected = ('schema', 'profile', 'boundary', 'identity', 'origin',
                'committed', 'session', 'evaluation_sha256',
                'resource_sha256', 'owner', 'script_owners', 'requests', 'walker')
    _validate_commander_fields(document, expected)
    if (document['schema'] != COMMANDER_CLOSE_SCHEMA
            or document['profile'] != COMMANDER_CLOSE_PROFILE
            or document['boundary'] != 'closed'):
        raise PlacedCheckpointError(
            'checkpoint is not a commander close request document')
    return document


def read_commander_close_identity(payload):
    document = _commander_close_document(payload)
    return {'identity': _commander_close_identity_block(document['identity']),
            'origin': _commander_close_origin_block(document['origin']),
            'calculated_quests': document.get('calculated_quests'),
            'walker': _commander_close_walker_block(document['walker'])}


def decode_commander_close_checkpoint(
        payload, expected_identity, resource_blobs, expected_session,
        evaluation_digest, items_pak, sdb_pak):
    document = _commander_close_document(payload)
    if document['identity'] != _commander_close_identity_block(expected_identity):
        raise PlacedCheckpointError(
            'commander close identity does not match the earned capital entry')
    origin = _commander_close_origin_block(document['origin'])
    walker = _commander_close_walker_block(document['walker'])
    if (origin.get('start') != COMMANDER_CLOSE_WALKER['start']
            or walker['start'] != COMMANDER_CLOSE_WALKER['start']):
        raise PlacedCheckpointError(
            'commander close origin and walker must share the earned Restart')
    if document['evaluation_sha256'] != _digest(evaluation_digest):
        raise PlacedCheckpointError(
            'commander close evaluation snapshot does not match packaged grants')
    if not _resource_identity_matches(document['resource_sha256'], resource_blobs):
        raise PlacedCheckpointError(
            'commander close resource identity does not match configured sources')
    stored_session = _session_block(document['session'])
    expected_block = _session_block(expected_session)
    for key in _SESSION_KEYS:
        left, right = stored_session[key], expected_block[key]
        if isinstance(left, dict) or isinstance(right, dict):
            if left != right:
                raise PlacedCheckpointError(
                    'commander close session %r does not match' % key)
        elif not _session_value_matches(stored_session, key, left, right):
            raise PlacedCheckpointError(
                'commander close session %r does not match' % key)
    committed = _owner_committed_block(document['committed'])
    owner = _decode_owner_block(document['owner'], items_pak, sdb_pak)
    script_owners = _decode_script_owners_block(
        document['script_owners'], sdb_pak)
    committed, requests, script_owners = commander_close_state(
        committed, owner, script_owners, document['requests'])
    walker = _commander_close_walker_block(document['walker'])
    origin = _commander_close_origin_block(document['origin'])
    return committed, owner, script_owners, requests, walker, origin


def save_commander_close_checkpoint(
        path, identity, committed, owner, walker, origin, requests,
        resource_blobs, session_values, evaluation_digest, items_pak, sdb_pak,
        script_owners=None, calculated_quests=None):
    path = resolve_path(path)
    payload = encode_commander_close_checkpoint(
        identity, committed, owner, walker, origin, requests, resource_blobs,
        session_values, evaluation_digest, items_pak, sdb_pak,
        script_owners=script_owners, calculated_quests=calculated_quests)
    return _atomic_write(path, payload)

# A closed, nonwalking repaid P552 visit at l10_2.  Neither schema5 (no
# ordered requests) nor schema9 (no paid owner/ledger/entry) can carry this
# state, so it has one exact bounded profile shared by writer and readers.
DEBT_REPAID_SCHEMA = 24
DEBT_REPAID_PROFILE = 'calculated-placed-debt-repaid-closed-progress-v1'
DEBT_REPAID_POINT = {'level': 'l10_2', 'target': [247, 129],
                     'area_key': 'RL_5', 'seed': 12345}
DEBT_REPAID_ENTRY = {
    'name': 'L10_2_e_L10_1_4', 'x': 44, 'y': 154, 'direction': 5,
    'source_level': 'l10_1_4', 'script_name': 'tg_exit_L10_2.scr',
    'target_level': 'L10_2'}
DEBT_REPAID_COMMITTED = {
    'L11_Turbern_Capital_n3_GetMoney': 1.0,
    'L11_Kredit_man_povtor': 3.0}
DEBT_REPAID_OWNER_ROWS = ((812, 1495), (532, 1))
DEBT_REPAID_RECIPIENT = 'L10.P543_Anarchists_Agent'
DEBT_REPAID_ITEM = 'MON_1_0_1'


def _debt_repaid_state(owner, script_owners, committed, requests):
    rows = sorted((item.item_reference, item.amount)
                  for item in owner.current_owner.items)
    if rows != sorted(DEBT_REPAID_OWNER_ROWS):
        raise PlacedCheckpointError(
            'repaid Hero owner is not exactly 812=1495 and 532=1')
    if set(script_owners) != {DEBT_REPAID_RECIPIENT}:
        raise PlacedCheckpointError('repaid ledger has unsupported persons')
    ledger = script_owners.get(DEBT_REPAID_RECIPIENT) or {}
    if set(ledger) != {DEBT_REPAID_ITEM}:
        raise PlacedCheckpointError('repaid P543 recipient is unsupported')
    try:
        amount = int(ledger[DEBT_REPAID_ITEM])
    except (TypeError, ValueError):
        raise PlacedCheckpointError('repaid P543 amount is invalid')
    if amount != 5:
        raise PlacedCheckpointError('repaid P543 recipient is not MON_1_0_1=5')
    canonical = _owner_committed_block(committed)
    if canonical != DEBT_REPAID_COMMITTED:
        raise PlacedCheckpointError('repaid committed scalars are not the authored pair')
    canonical_requests = _p551_requests_block(requests)
    if canonical_requests != list(P551_REQUESTS):
        raise PlacedCheckpointError('repaid requests are not the authored pair')
    return canonical, canonical_requests


def encode_debt_repaid_checkpoint(identity, committed, owner, script_owners,
                                  requests, resource_blobs, session_values,
                                  evaluation_digest, items_pak, sdb_pak):
    committed, requests = _debt_repaid_state(
        owner, script_owners, committed, requests)
    document = {
        'schema': DEBT_REPAID_SCHEMA,
        'profile': DEBT_REPAID_PROFILE,
        'boundary': 'closed',
        'identity': _journey_identity_block(identity),
        'committed': committed,
        'session': _session_block(session_values),
        'evaluation_sha256': _digest(evaluation_digest),
        'resource_sha256': resource_fingerprints(resource_blobs),
        'owner': _owner_block(owner, items_pak, sdb_pak),
        'script_owners': _script_owners_block(script_owners, sdb_pak),
        'requests': requests,
    }
    return json.dumps(document, sort_keys=True,
                      ensure_ascii=False).encode('utf-8')


def read_debt_repaid_identity(payload):
    document = _json_loads(payload)
    _keys(document, ('schema', 'profile', 'boundary', 'identity', 'committed',
                     'session', 'evaluation_sha256', 'resource_sha256',
                     'owner', 'script_owners', 'requests'), 'checkpoint')
    if (document['schema'] != DEBT_REPAID_SCHEMA
            or document['profile'] != DEBT_REPAID_PROFILE
            or document['boundary'] != 'closed'):
        raise PlacedCheckpointError('checkpoint is not a repaid debt document')
    identity = _journey_identity_block(document['identity'])
    if (identity['level'].casefold() != DEBT_REPAID_POINT['level']
            or list(identity['target']) != DEBT_REPAID_POINT['target']
            or identity['area_key'] != DEBT_REPAID_POINT['area_key']
            or identity['seed'] != DEBT_REPAID_POINT['seed']
            or identity['entry_point'] != _journey_entry_block(DEBT_REPAID_ENTRY)):
        raise PlacedCheckpointError('repaid identity is not the authored P552 visit')
    return {'identity': identity}


def decode_debt_repaid_checkpoint(payload, expected_identity, resource_blobs,
                                  expected_session, evaluation_digest,
                                  items_pak, sdb_pak):
    document = _json_loads(payload)
    _keys(document, ('schema', 'profile', 'boundary', 'identity', 'committed',
                     'session', 'evaluation_sha256', 'resource_sha256',
                     'owner', 'script_owners', 'requests'), 'checkpoint')
    if (document['schema'] != DEBT_REPAID_SCHEMA
            or document['profile'] != DEBT_REPAID_PROFILE
            or document['boundary'] != 'closed'):
        raise PlacedCheckpointError('checkpoint is not a repaid debt document')
    if document['identity'] != _journey_identity_block(expected_identity):
        raise PlacedCheckpointError(
            'repaid identity does not match the reconstructed P552 visit')
    if document['evaluation_sha256'] != _digest(evaluation_digest):
        raise PlacedCheckpointError(
            'repaid evaluation snapshot does not match the packaged grants')
    if not _resource_identity_matches(document['resource_sha256'], resource_blobs):
        raise PlacedCheckpointError(
            'repaid resource identity does not match the configured sources')
    stored_session = _session_block(document['session'])
    expected_block = _session_block(expected_session)
    for key in _SESSION_KEYS:
        left, right = stored_session[key], expected_block[key]
        if isinstance(left, dict) or isinstance(right, dict):
            if left != right:
                raise PlacedCheckpointError(
                    'repaid session %r does not match this session' % key)
        elif not _session_value_matches(stored_session, key, left, right):
            raise PlacedCheckpointError(
                'repaid session %r does not match this session' % key)
    owner = _decode_owner_block(document['owner'], items_pak, sdb_pak)
    ledger = _decode_script_owners_block(document['script_owners'], sdb_pak)
    committed, requests = _debt_repaid_state(
        owner, ledger, document['committed'], document['requests'])
    return {'committed': committed, 'owner': owner, 'script_owners': ledger,
            'requests': requests}


def save_debt_repaid_checkpoint(path, identity, committed, owner, script_owners,
                                requests, resource_blobs, session_values,
                                evaluation_digest, items_pak, sdb_pak):
    path = resolve_path(path)
    payload = encode_debt_repaid_checkpoint(
        identity, committed, owner, script_owners, requests, resource_blobs,
        session_values, evaluation_digest, items_pak, sdb_pak)
    return _atomic_write(path, payload)


# The closed palace-cave state after the second P251 audience and reply 12873.
# Schema23 rejects L11_Turbern_King_povtor=2; schema25 binds the earlier
# Colonel1 Commander boundary. Neither can carry this state.
POST_AUDIENCE_SCHEMA = 27
POST_AUDIENCE_PROFILE = 'calculated-placed-palace-cave-post-audience-v1'
POST_AUDIENCE_COMMITTED = {
    'L06_MarvCapital_s1_GetAmulet': 41.0,
    'L11_Turbern_King_povtor': 2.0,
    'L12_Colonel_povtor': 2.0,
    'L13_female1_povtor': 1.0,
}


def _post_audience_committed_block(committed):
    block = _owner_committed_block(committed)
    if block != POST_AUDIENCE_COMMITTED:
        raise PlacedCheckpointError(
            'post-audience committed state is not the exact closed P251 '
            'palace progress')
    return block


def _post_audience_state(committed, owner, ledger, requests):
    block = _post_audience_committed_block(committed)
    rows = _palace_cave_requests_block(requests)
    _paid_l10_pair(owner, ledger)
    return block, rows, dict(ledger or {})


def encode_post_audience_checkpoint(identity, committed, owner, walker,
                                    origin, requests, resource_blobs,
                                    session_values, evaluation_digest,
                                    items_pak, sdb_pak, script_owners=None):
    script_owners = _script_owners_block(script_owners or {}, sdb_pak)
    if not isinstance(committed, dict):
        raise PlacedCheckpointError('committed overrides must be an object')
    committed_block, request_block, script_owners = _post_audience_state(
        committed, owner, script_owners, requests)
    document = {
        'schema': POST_AUDIENCE_SCHEMA,
        'profile': POST_AUDIENCE_PROFILE,
        'boundary': 'closed',
        'identity': _palace_cave_identity_block(identity),
        'origin': _palace_cave_origin_block(origin),
        'committed': committed_block,
        'session': _session_block(session_values),
        'evaluation_sha256': _digest(evaluation_digest),
        'resource_sha256': resource_fingerprints(resource_blobs),
        'owner': _owner_block(owner, items_pak, sdb_pak),
        'script_owners': script_owners,
        'requests': request_block,
        'walker': _palace_cave_walker_block(walker),
    }
    return json.dumps(document, sort_keys=True,
                      ensure_ascii=False).encode('utf-8')


def _post_audience_document(payload):
    document = _json_loads(payload)
    _keys(document, ('schema', 'profile', 'boundary', 'identity', 'origin',
                     'committed', 'session', 'evaluation_sha256',
                     'resource_sha256', 'owner', 'script_owners', 'requests',
                     'walker'), 'checkpoint')
    if (document['schema'] != POST_AUDIENCE_SCHEMA
            or document['profile'] != POST_AUDIENCE_PROFILE
            or document['boundary'] != 'closed'):
        raise PlacedCheckpointError(
            'checkpoint is not a post-audience palace cave document')
    return document


def read_post_audience_identity(payload):
    document = _post_audience_document(payload)
    return {'identity': _palace_cave_identity_block(document['identity']),
            'origin': _palace_cave_origin_block(document['origin']),
            'walker': _palace_cave_walker_block(document['walker'])}


def decode_post_audience_checkpoint(payload, expected_identity,
                                    resource_blobs, expected_session,
                                    evaluation_digest, items_pak, sdb_pak):
    document = _post_audience_document(payload)
    if document['identity'] != _palace_cave_identity_block(expected_identity):
        raise PlacedCheckpointError(
            'post-audience identity does not match the authored cave edge')
    _palace_cave_origin_block(document['origin'])
    if document['evaluation_sha256'] != _digest(evaluation_digest):
        raise PlacedCheckpointError(
            'post-audience evaluation snapshot does not match packaged grants')
    if not _resource_identity_matches(document['resource_sha256'], resource_blobs):
        raise PlacedCheckpointError(
            'post-audience resource identity does not match configured sources')
    stored_session = _session_block(document['session'])
    expected_block = _session_block(expected_session)
    for key in _SESSION_KEYS:
        left, right = stored_session[key], expected_block[key]
        if isinstance(left, dict) or isinstance(right, dict):
            if left != right:
                raise PlacedCheckpointError(
                    'post-audience session %r does not match this session' % key)
        elif not _session_value_matches(stored_session, key, left, right):
            raise PlacedCheckpointError(
                'post-audience session %r does not match this session' % key)
    committed = _post_audience_committed_block(document['committed'])
    owner = _decode_owner_block(document['owner'], items_pak, sdb_pak)
    script_owners = _decode_script_owners_block(
        document['script_owners'], sdb_pak)
    committed, requests, script_owners = _post_audience_state(
        committed, owner, script_owners, document['requests'])
    walker = _palace_cave_walker_block(document['walker'])
    origin = _palace_cave_origin_block(document['origin'])
    return committed, owner, script_owners, requests, walker, origin


def save_post_audience_checkpoint(path, identity, committed, owner, walker,
                                  origin, requests, resource_blobs,
                                  session_values, evaluation_digest,
                                  items_pak, sdb_pak, script_owners=None):
    path = resolve_path(path)
    payload = encode_post_audience_checkpoint(
        identity, committed, owner, walker, origin, requests, resource_blobs,
        session_values, evaluation_digest, items_pak, sdb_pak,
        script_owners=script_owners)
    return _atomic_write(path, payload)

# The exact post-second-audience Commander close after reply 7651.  Schema25
# rejects L11=2, schema27 binds the cave identity and L12=2, and schema26
# records a different reward branch; none can carry this boundary.
POST_7651_SCHEMA = 29
POST_7651_PROFILE = 'calculated-placed-commander-post-7651-close-v1'
POST_7651_COMMITTED = {
    'L06_MarvCapital_s1_GetAmulet': 41.0,
    'L11_Turbern_King_povtor': 2.0,
    'L12_Colonel_povtor': 1.0,
    'L13_female1_povtor': 1.0,
}


def _post_7651_committed_block(committed):
    block = _owner_committed_block(committed)
    if block != POST_7651_COMMITTED:
        raise PlacedCheckpointError(
            'post-7651 committed state is not the exact second-audience map')
    return block


def post_7651_state(committed, owner, ledger, requests):
    block = _post_7651_committed_block(committed)
    rows = _palace_cave_requests_block(requests)
    _paid_l10_pair(owner, ledger)
    return block, rows, dict(ledger or {})


def _post_7651_document(payload):
    document = _json_loads(payload)
    _keys(document, ('schema', 'profile', 'boundary', 'identity', 'origin',
                     'committed', 'session', 'evaluation_sha256',
                     'resource_sha256', 'owner', 'script_owners', 'requests',
                     'walker'), 'checkpoint')
    if (document['schema'] != POST_7651_SCHEMA
            or document['profile'] != POST_7651_PROFILE
            or document['boundary'] != 'closed'):
        raise PlacedCheckpointError(
            'checkpoint is not a post-7651 Commander close document')
    return document


def encode_post_7651_checkpoint(identity, committed, owner, walker, origin,
                                requests, resource_blobs, session_values,
                                evaluation_digest, items_pak, sdb_pak,
                                script_owners=None):
    script_owners = _script_owners_block(script_owners or {}, sdb_pak)
    if not isinstance(committed, dict):
        raise PlacedCheckpointError('committed overrides must be an object')
    block, request_block, script_owners = post_7651_state(
        committed, owner, script_owners, requests)
    origin_block = _commander_close_origin_block(origin)
    walker_block = _commander_close_walker_block(walker)
    if (origin_block.get('start') != COMMANDER_CLOSE_WALKER['start']
            or walker_block['start'] != COMMANDER_CLOSE_WALKER['start']):
        raise PlacedCheckpointError(
            'post-7651 origin and walker must share the earned Restart')
    document = {
        'schema': POST_7651_SCHEMA,
        'profile': POST_7651_PROFILE,
        'boundary': 'closed',
        'identity': _commander_close_identity_block(identity),
        'origin': origin_block,
        'committed': block,
        'session': _session_block(session_values),
        'evaluation_sha256': _digest(evaluation_digest),
        'resource_sha256': resource_fingerprints(resource_blobs),
        'owner': _owner_block(owner, items_pak, sdb_pak),
        'script_owners': script_owners,
        'requests': request_block,
        'walker': walker_block,
    }
    return json.dumps(document, sort_keys=True,
                      ensure_ascii=False).encode('utf-8')


def read_post_7651_identity(payload):
    document = _post_7651_document(payload)
    return {'identity': _commander_close_identity_block(document['identity']),
            'origin': _commander_close_origin_block(document['origin']),
            'walker': _commander_close_walker_block(document['walker'])}


def decode_post_7651_checkpoint(payload, expected_identity, resource_blobs,
                                expected_session, evaluation_digest,
                                items_pak, sdb_pak):
    document = _post_7651_document(payload)
    if document['identity'] != _commander_close_identity_block(expected_identity):
        raise PlacedCheckpointError(
            'post-7651 identity does not match the earned capital entry')
    origin = _commander_close_origin_block(document['origin'])
    walker = _commander_close_walker_block(document['walker'])
    if (origin.get('start') != COMMANDER_CLOSE_WALKER['start']
            or walker['start'] != COMMANDER_CLOSE_WALKER['start']):
        raise PlacedCheckpointError(
            'post-7651 origin and walker must share the earned Restart')
    if document['evaluation_sha256'] != _digest(evaluation_digest):
        raise PlacedCheckpointError(
            'post-7651 evaluation snapshot does not match packaged grants')
    if not _resource_identity_matches(document['resource_sha256'], resource_blobs):
        raise PlacedCheckpointError(
            'post-7651 resource identity does not match configured sources')
    stored_session = _session_block(document['session'])
    expected_block = _session_block(expected_session)
    for key in _SESSION_KEYS:
        left, right = stored_session[key], expected_block[key]
        if isinstance(left, dict) or isinstance(right, dict):
            if left != right:
                raise PlacedCheckpointError(
                    'post-7651 session %r does not match this session' % key)
        elif not _session_value_matches(stored_session, key, left, right):
            raise PlacedCheckpointError(
                'post-7651 session %r does not match this session' % key)
    committed = _post_7651_committed_block(document['committed'])
    owner = _decode_owner_block(document['owner'], items_pak, sdb_pak)
    script_owners = _decode_script_owners_block(
        document['script_owners'], sdb_pak)
    committed, requests, script_owners = post_7651_state(
        committed, owner, script_owners, document['requests'])
    return committed, owner, script_owners, requests, walker, origin


def save_post_7651_checkpoint(path, identity, committed, owner, walker, origin,
                              requests, resource_blobs, session_values,
                              evaluation_digest, items_pak, sdb_pak,
                              script_owners=None):
    path = resolve_path(path)
    payload = encode_post_7651_checkpoint(
        identity, committed, owner, walker, origin, requests, resource_blobs,
        session_values, evaluation_digest, items_pak, sdb_pak,
        script_owners=script_owners)
    return _atomic_write(path, payload)


# Closed Commander reward branches after reply 7646 at page 8390.  Schema25
# freezes owner 532=1 and has no branch field, so neither earned sword branch
# can be persisted by it without inventing a second grant.
POST_8390_SCHEMA = 26
POST_8390_PROFILE = 'calculated-placed-commander-post-8390-reward-v1'
POST_8390_BRANCHES = (7634, 7635)
POST_8390_TERMINAL = {7637: 7634, 4526: 7635}


def _post_8390_terminal_reply(reply):
    if reply is None:
        return None
    if not isinstance(reply, int) or isinstance(reply, bool) \
            or reply not in POST_8390_TERMINAL:
        raise PlacedCheckpointError(
            'post-8390 terminal reply is not 7637 or 4526')
    return reply

POST_8390_OWNER_ROWS = ((812, 995), (532, 2))


def _post_8390_branch(branch):
    if (not isinstance(branch, int) or isinstance(branch, bool)
            or branch not in POST_8390_BRANCHES):
        raise PlacedCheckpointError(
            'post-8390 branch is not the earned 7634 or 7635 reward')
    return branch


def post_8390_state(committed, owner, ledger, requests):
    try:
        block = _post_7651_committed_block(committed)
    except PlacedCheckpointError:
        block = commander_close_committed_block(committed)
    rows = sorted((item.item_reference, item.amount)
                  for item in owner.current_owner.items)
    if rows != sorted(POST_8390_OWNER_ROWS):
        raise PlacedCheckpointError(
            'post-8390 Hero owner is not exactly 812=995 and 532=2')
    if set(ledger) != {PAID_L10_RECIPIENT}:
        raise PlacedCheckpointError('post-8390 ledger has unsupported persons')
    recipient = ledger.get(PAID_L10_RECIPIENT) or {}
    if (set(recipient) != {PAID_L10_ITEM}
            or int(recipient.get(PAID_L10_ITEM)) != 5):
        raise PlacedCheckpointError(
            'post-8390 P543 recipient is not MON_1_0_1=5')
    return block, _palace_cave_requests_block(requests), dict(ledger)


def _cq_word(value, label):
    if (not isinstance(value, int) or isinstance(value, bool)
            or not 0 <= value <= 0xffffffff):
        raise PlacedCheckpointError(
            'calculated quest %s is not a bounded word' % label)
    return value


def _cq_key(value, label):
    if (not isinstance(value, int) or isinstance(value, bool)
            or not 0 <= value < 0x800):
        raise PlacedCheckpointError(
            'calculated quest %s is not a bounded key' % label)
    return value


def _cq_dates(value, label):
    if not isinstance(value, (list, tuple)) or len(value) != 3:
        raise PlacedCheckpointError(
            'calculated quest %s is not a date triple' % label)
    return tuple(_cq_word(word, label) for word in value)


def _calculated_quests_block(quests):
    """Bounded dict form of QuestRegistrations for Commander documents.

    Old documents without the key decode as None (no installed quests);
    the block is written only when roots or pending requests exist.
    """
    from quest_registration import QuestRegistrations
    if not isinstance(quests, QuestRegistrations):
        raise PlacedCheckpointError(
            'calculated quests are not a QuestRegistrations value')
    if len(quests.roots) > 256 or len(quests.pending) > 4096:
        raise PlacedCheckpointError(
            'calculated quest roots/pending exceed native capacity')
    roots = []
    for root in quests.roots:
        if len(root.children) > 15 or len(root.completed_children) > 15:
            raise PlacedCheckpointError(
                'calculated quest child block exceeds native capacity')
        roots.append({
            'key': _cq_key(root.key, 'root key'),
            'value_word': _cq_word(root.value_word, 'root value'),
            'flag_word': _cq_word(root.flag_word, 'root flag'),
            'selector': root.selector if 0 <= root.selector <= 0xff else
                        (_ for _ in ()).throw(PlacedCheckpointError(
                            'calculated quest selector out of range')),
            'date_words': list(_cq_dates(root.date_words, 'root dates')),
            'children': [_cq_key(c, 'child key') for c in root.children],
            'completed_children': [_cq_key(c, 'completed child key')
                                   for c in root.completed_children],
            'end_date_words': (None if root.end_date_words is None
                               else list(_cq_dates(
                                   root.end_date_words, 'root end dates'))),
        })
    pending = []
    for request in quests.pending:
        child = request.child_key
        if child != -1:
            child = _cq_key(child, 'pending child key')
        pending.append({
            'key': _cq_key(request.key, 'pending key'),
            'child_key': child,
            'value_word': _cq_word(request.value_word, 'pending value'),
            'flag_word': _cq_word(request.flag_word, 'pending flag'),
            'date_words': list(_cq_dates(request.date_words,
                                         'pending dates')),
            'end_date_words': (None if request.end_date_words is None
                               else list(_cq_dates(
                                   request.end_date_words,
                                   'pending end dates'))),
        })
    return {'roots': roots, 'pending': pending}


def _decode_calculated_quests_block(block):
    from quest_registration import (QuestRegistrations, QuestRequest,
                                     RegisteredQuest)
    _keys(block, ('roots', 'pending'), 'calculated quests')
    if (not isinstance(block['roots'], list)
            or not isinstance(block['pending'], list)
            or len(block['roots']) > 256 or len(block['pending']) > 4096):
        raise PlacedCheckpointError(
            'calculated quest roots/pending are malformed')
    roots = []
    for row in block['roots']:
        _keys(row, ('key', 'value_word', 'flag_word', 'selector',
                    'date_words', 'children', 'completed_children',
                    'end_date_words'), 'calculated quest root')
        if (not isinstance(row['selector'], int)
                or isinstance(row['selector'], bool)
                or not 0 <= row['selector'] <= 0xff
                or not isinstance(row['children'], list)
                or not isinstance(row['completed_children'], list)
                or len(row['children']) > 15
                or len(row['completed_children']) > 15):
            raise PlacedCheckpointError(
                'calculated quest root fields are malformed')
        roots.append(RegisteredQuest(
            _cq_key(row['key'], 'root key'),
            _cq_word(row['value_word'], 'root value'),
            _cq_word(row['flag_word'], 'root flag'),
            row['selector'],
            _cq_dates(row['date_words'], 'root dates'),
            tuple(_cq_key(c, 'child key') for c in row['children']),
            tuple(_cq_key(c, 'completed child key')
                  for c in row['completed_children']),
            (None if row['end_date_words'] is None
             else _cq_dates(row['end_date_words'], 'root end dates'))))
    pending = []
    for row in block['pending']:
        _keys(row, ('key', 'child_key', 'value_word', 'flag_word',
                    'date_words', 'end_date_words'),
              'calculated quest pending request')
        child = row['child_key']
        if child != -1:
            child = _cq_key(child, 'pending child key')
        pending.append(QuestRequest(
            _cq_key(row['key'], 'pending key'), child,
            _cq_word(row['value_word'], 'pending value'),
            _cq_word(row['flag_word'], 'pending flag'),
            _cq_dates(row['date_words'], 'pending dates'),
            (None if row['end_date_words'] is None
             else _cq_dates(row['end_date_words'], 'pending end dates'))))
    return QuestRegistrations(tuple(roots), tuple(pending))


def _validate_commander_fields(document, expected):
    if isinstance(document, dict) and 'calculated_quests' in document:
        expected += ('calculated_quests',)
        document['calculated_quests'] = _decode_calculated_quests_block(
            document['calculated_quests'])
    _keys(document, expected, 'checkpoint')


def _post_8390_document(payload):
    document = _json_loads(payload)
    expected = ('schema', 'profile', 'boundary', 'branch', 'identity',
                'origin', 'committed', 'session', 'evaluation_sha256',
                'resource_sha256', 'owner', 'script_owners', 'requests',
                'walker')
    terminal = document.get('terminal_reply')
    if 'terminal_reply' in document:
        expected += ('terminal_reply',)
    _validate_commander_fields(document, expected)
    if (document['schema'] != POST_8390_SCHEMA
            or document['profile'] != POST_8390_PROFILE):
        raise PlacedCheckpointError(
            'checkpoint is not a closed post-8390 reward document')
    if terminal is None:
        if document['boundary'] != 'closed':
            raise PlacedCheckpointError(
                'checkpoint is not a closed post-8390 reward document')
    else:
        if (document['boundary'] != 'terminal_closed'
                or _post_8390_terminal_reply(terminal) is None
                or POST_8390_TERMINAL[terminal] != document['branch']):
            raise PlacedCheckpointError(
                'post-8390 terminal boundary does not match its reward branch')
    _post_8390_branch(document['branch'])
    return document


def encode_post_8390_checkpoint(identity, branch, committed, owner, walker,
                                origin, requests, resource_blobs,
                                session_values, evaluation_digest, items_pak,
                                sdb_pak, script_owners=None,
                                terminal_reply=None, calculated_quests=None):
    script_owners = _script_owners_block(script_owners or {}, sdb_pak)
    if not isinstance(committed, dict):
        raise PlacedCheckpointError('committed overrides must be an object')
    block, request_block, script_owners = post_8390_state(
        committed, owner, script_owners, requests)
    origin_block = _commander_close_origin_block(origin)
    walker_block = _commander_close_walker_block(walker)
    if (origin_block.get('start') != COMMANDER_CLOSE_WALKER['start']
            or walker_block['start'] != COMMANDER_CLOSE_WALKER['start']):
        raise PlacedCheckpointError(
            'post-8390 origin and walker must share the earned Restart')
    terminal_reply = _post_8390_terminal_reply(terminal_reply)
    if (terminal_reply is not None
            and POST_8390_TERMINAL[terminal_reply] != branch):
        raise PlacedCheckpointError(
            'post-8390 terminal reply does not match its reward branch')
    document = {
        'schema': POST_8390_SCHEMA,
        'profile': POST_8390_PROFILE,
        'boundary': 'terminal_closed' if terminal_reply is not None
                    else 'closed',
        'terminal_reply': terminal_reply,
        'branch': _post_8390_branch(branch),
        'identity': _commander_close_identity_block(identity),
        'origin': origin_block,
        'committed': block,
        'session': _session_block(session_values),
        'evaluation_sha256': _digest(evaluation_digest),
        'resource_sha256': resource_fingerprints(resource_blobs),
        'owner': _owner_block(owner, items_pak, sdb_pak),
        'script_owners': script_owners,
        'requests': request_block,
        'walker': walker_block,
    }
    return _encode_commander_document(document, calculated_quests)


def _encode_commander_document(document, calculated_quests):
    if calculated_quests is not None:
        block = _calculated_quests_block(calculated_quests)
        if block['roots'] or block['pending']:
            document['calculated_quests'] = block
    return json.dumps(document, sort_keys=True,
                      ensure_ascii=False).encode('utf-8')


def read_post_8390_identity(payload):
    document = _post_8390_document(payload)
    return {
        'calculated_quests': document.get('calculated_quests'),
        'branch': document['branch'],
        'terminal_reply': document.get('terminal_reply'),
        'identity': _commander_close_identity_block(document['identity']),
        'origin': _commander_close_origin_block(document['origin']),
        'walker': _commander_close_walker_block(document['walker']),
    }


def decode_post_8390_checkpoint(payload, expected_branch, expected_identity,
                                resource_blobs, expected_session,
                                evaluation_digest, items_pak, sdb_pak):
    document = _post_8390_document(payload)
    terminal = _post_8390_terminal_reply(document.get('terminal_reply'))
    if (terminal is not None
            and POST_8390_TERMINAL[terminal] != document['branch']):
        raise PlacedCheckpointError(
            'post-8390 terminal reply does not match its reward branch')
    if document['branch'] != _post_8390_branch(expected_branch):
        raise PlacedCheckpointError(
            'post-8390 branch is not the expected earned reward')
    if document['identity'] != _commander_close_identity_block(expected_identity):
        raise PlacedCheckpointError(
            'post-8390 identity does not match the earned capital entry')
    origin = _commander_close_origin_block(document['origin'])
    walker = _commander_close_walker_block(document['walker'])
    if (origin.get('start') != COMMANDER_CLOSE_WALKER['start']
            or walker['start'] != COMMANDER_CLOSE_WALKER['start']):
        raise PlacedCheckpointError(
            'post-8390 origin and walker must share the earned Restart')
    if document['evaluation_sha256'] != _digest(evaluation_digest):
        raise PlacedCheckpointError(
            'post-8390 evaluation snapshot does not match packaged grants')
    if not _resource_identity_matches(document['resource_sha256'], resource_blobs):
        raise PlacedCheckpointError(
            'post-8390 resource identity does not match configured sources')
    stored_session = _session_block(document['session'])
    expected_block = _session_block(expected_session)
    for key in _SESSION_KEYS:
        left, right = stored_session[key], expected_block[key]
        if isinstance(left, dict) or isinstance(right, dict):
            if left != right:
                raise PlacedCheckpointError(
                    'post-8390 session %r does not match' % key)
        elif not _session_value_matches(stored_session, key, left, right):
            raise PlacedCheckpointError(
                'post-8390 session %r does not match' % key)
    try:
        committed = _post_7651_committed_block(document['committed'])
    except PlacedCheckpointError:
        committed = commander_close_committed_block(document['committed'])
    owner = _decode_owner_block(document['owner'], items_pak, sdb_pak)
    script_owners = _decode_script_owners_block(
        document['script_owners'], sdb_pak)
    committed, requests, script_owners = post_8390_state(
        committed, owner, script_owners, document['requests'])
    return (document['branch'], committed, owner, script_owners, requests,
            walker, origin)


def save_post_8390_checkpoint(path, identity, branch, committed, owner,
                              walker, origin, requests, resource_blobs,
                              session_values, evaluation_digest, items_pak,
                              sdb_pak, script_owners=None,
                              terminal_reply=None, calculated_quests=None):
    path = resolve_path(path)
    payload = encode_post_8390_checkpoint(
        identity, branch, committed, owner, walker, origin, requests,
        resource_blobs, session_values, evaluation_digest, items_pak,
        sdb_pak, script_owners=script_owners, terminal_reply=terminal_reply,
        calculated_quests=calculated_quests)
    return _atomic_write(path, payload)
L33_P333_SCHEMA = 28
L33_P333_COMPOSED_SCHEMA = 30
L33_P333_CONTINUATION_SCHEMA = 31
L33_P333_PROFILE = 'calculated-placed-closed-l3-3-p333-v1'
L33_P333_COMMITTED = {'shantazhist_povtor': 3.0, 'result': 0.0}
L33_P333_COMPOSED_COMMITTED = {
    'podstrekatel_povtor': 3.0,
    'shantazhist_povtor': 3.0,
    'result': 0.0,
}
L33_P333_P344_CONTINUATION = {
    'person_id': 'L3_2.P344_Marvian_Podstrekatel',
    'dialogue_member': r'scripts\dialogs\l3_1\l3_2.p344_marvian_podstrekatel.d344.age.cs',
    'position': [110, 85],
    'context': {'LastPhrase': 16871.0, 'LastAnswer': 2803.0, 'item': 1.0},
    'armed': True,
}
L33_P333_WALKER = {
    'level': 'l3_3', 'target': [173, 152], 'start': [1890, 346],
    'x': 2070, 'y': 1390, 'step': 12,
}


def _l33_p333_identity_block(identity):
    block = _journey_identity_block(identity)
    entry = dict(block['entry_point'])
    if (entry.get('target_level', '').casefold() != 'l3_3'
            or entry.get('source_level', '').casefold() != 'l3_1'
            or entry.get('script_name') != 'tg_exit_L3_3.scr'
            or entry.get('name') != 'L3_3_e_L3_1'
            or entry.get('x') != 157 or entry.get('y') != 38
            or entry.get('direction') != 5
            or str(block.get('area_key', '')).casefold() != 'l3_1'
            or block.get('level', '').casefold() != 'l3_3'
            or block.get('target') != [173, 152]
            or _u32(block.get('seed'), 'seed') != 12345):
        raise PlacedCheckpointError(
            'schema28 identity is not the exact earned L3_3 P333 admission')
    entry['target_level'] = 'L3_3'
    block['entry_point'] = entry
    return block


_GOAL_CELLS_CACHE = {}


def _speaker_goal_cells(level, target_cell):
    """Cells within reach 6 whose nearest packaged person is the
    speaker at target_cell (same goal set the walk planner uses)."""
    key = (level, tuple(target_cell))
    cached = _GOAL_CELLS_CACHE.get(key)
    if cached is not None:
        return cached
    from automation.host_paths import resolve_host_path
    from dialogue_entry import DialogueEntryError
    from pak_reader import Pak
    from placed_dialogue import nearest_placed_person
    from sef_text import level_inhabitants
    base = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))
    rows = level_inhabitants(Pak(os.path.join(base, 'levels.pak')), level)
    matches = [r for r in rows if tuple(r[1]) == tuple(target_cell)]
    if len(matches) != 1:
        raise PlacedCheckpointError(
            'speaker goal lookup for %r is not unique' % (key,))
    target_row = matches[0]
    cells = set()
    for gx in range(target_cell[0] - 6, target_cell[0] + 7):
        for gy in range(target_cell[1] - 6, target_cell[1] + 7):
            try:
                row = nearest_placed_person(rows, (gx, gy), 6)
            except DialogueEntryError:
                continue
            if row is not None and row == target_row:
                cells.add((gx, gy))
    out = frozenset(cells)
    _GOAL_CELLS_CACHE[key] = out
    return out


def _walker_in_goal(xy, level, target_cell, legacy_pts):
    if tuple(xy) in legacy_pts:
        return True
    cell = (xy[0] // 12, xy[1] // 9)
    return cell in _speaker_goal_cells(level, target_cell)


def _l33_p333_walker_block(walker):
    if not isinstance(walker, dict):
        raise PlacedCheckpointError('schema28 walker must be an object')
    lattice = _walker_lattice(walker)
    if (str(walker['level']).casefold() != 'l3_3'
            or list(walker['target']) != [173, 152]
            or list(walker['start']) != L33_P333_WALKER['start']
            or not _walker_in_goal(
                (_u32(walker['x'], 'walker x'),
                 _u32(walker['y'], 'walker y')),
                'l3_3', [173, 152],
                ((L33_P333_WALKER['x'], L33_P333_WALKER['y']),
                 (2010, 1318)))  # + legacy void-lattice endpoint
            or _u32(walker['step'], 'walker step') != 12):
        raise PlacedCheckpointError(
            'schema28 walker is not the reached P333 footprint')
    return {'level': 'l3_3', 'target': [173, 152],
            'start': list(walker['start']),
            'x': _u32(walker['x'], 'walker x'),
            'y': _u32(walker['y'], 'walker y'), 'step': 12}


def _l33_p333_origin_block(origin):
    if not isinstance(origin, dict):
        raise PlacedCheckpointError('schema28 origin must be an object')
    _keys(origin, ('level', 'target', 'area_key', 'seed', 'start'), 'origin')
    block = _owner_identity_block({key: origin[key] for key in
                                   ('level', 'target', 'area_key', 'seed')})
    if (block['level'].casefold() != 'l3_1'
            or block['target'] != [194, 64]
            or str(block['area_key']).casefold() != 'l3_1'
            or _u32(block['seed'], 'origin seed') != 12345
            or list(origin['start']) != [2208, 576]):
        raise PlacedCheckpointError(
            'schema28 origin is not the exact L3_1 packaged walk origin')
    return {'level': block['level'], 'target': block['target'],
            'area_key': block['area_key'], 'seed': block['seed'],
            'start': [2208, 576]}


def _l33_p333_continuation_block(continuation):
    if not isinstance(continuation, dict) or continuation != L33_P333_P344_CONTINUATION:
        raise PlacedCheckpointError(
            'schema31 continuation is not the exact earned P344 context')
    return dict(L33_P333_P344_CONTINUATION,
                position=list(L33_P333_P344_CONTINUATION['position']),
                context=dict(L33_P333_P344_CONTINUATION['context']))


def _l33_p333_state(committed, owner, script_owners, requests,
                    continuation=None):
    block = _owner_committed_block(committed)
    if block == L33_P333_COMMITTED and continuation is None:
        schema = L33_P333_SCHEMA
    elif block == L33_P333_COMMITTED:
        raise PlacedCheckpointError(
            'schema31 continuation requires the composed P333 committed map')
    elif block == L33_P333_COMPOSED_COMMITTED:
        schema = (L33_P333_CONTINUATION_SCHEMA if continuation is not None
                  else L33_P333_COMPOSED_SCHEMA)
    else:
        raise PlacedCheckpointError(
            'schema28 committed state must be the exact closed P333 delta')
    if owner or script_owners or requests:
        raise PlacedCheckpointError(
            'schema28 refuses fabricated populations on the owner-free route')
    return block, [], {}, schema


def encode_l33_p333_checkpoint(identity, committed, owner, walker, origin,
                               requests, resource_blobs, session_values,
                               evaluation_digest, items_pak, sdb_pak,
                               script_owners=None, continuation=None):
    committed_block, request_block, script_owners, schema = _l33_p333_state(
        committed, owner, script_owners or {}, requests, continuation)
    document = {
        'schema': schema,
        'profile': L33_P333_PROFILE,
        'boundary': 'closed',
        'identity': _l33_p333_identity_block(identity),
        'origin': _l33_p333_origin_block(origin),
        'committed': committed_block,
        'session': _session_block(session_values),
        'evaluation_sha256': _digest(evaluation_digest),
        'resource_sha256': resource_fingerprints(resource_blobs),
        'owner': {},
        'script_owners': _script_owners_block(script_owners, sdb_pak),
        'requests': request_block,
        'walker': _l33_p333_walker_block(walker),
    }
    if continuation is not None:
        document['continuation'] = _l33_p333_continuation_block(continuation)
    return json.dumps(document, sort_keys=True,
                      ensure_ascii=False).encode('utf-8')


def _l33_p333_document(payload):
    document = _json_loads(payload)
    expected_keys = ['schema', 'profile', 'boundary', 'identity', 'origin',
                     'committed', 'session', 'evaluation_sha256',
                     'resource_sha256', 'owner', 'script_owners', 'requests',
                     'walker']
    if document.get('schema') == L33_P333_CONTINUATION_SCHEMA:
        expected_keys.append('continuation')
    _keys(document, tuple(expected_keys), 'checkpoint')
    if (document['schema'] not in (L33_P333_SCHEMA,
                                   L33_P333_COMPOSED_SCHEMA,
                                   L33_P333_CONTINUATION_SCHEMA)
            or document['profile'] != L33_P333_PROFILE
            or document['boundary'] != 'closed'):
        raise PlacedCheckpointError(
            'checkpoint is not a closed L3_3 P333 document')
    committed = _owner_committed_block(document['committed'])
    if document['schema'] == L33_P333_SCHEMA:
        if committed != L33_P333_COMMITTED:
            raise PlacedCheckpointError(
                'schema28 committed state must be the exact closed P333 delta')
    elif committed != L33_P333_COMPOSED_COMMITTED:
        raise PlacedCheckpointError(
            'schema30 committed state must be the exact composed P333 delta')
    if document['schema'] == L33_P333_CONTINUATION_SCHEMA:
        _l33_p333_continuation_block(document['continuation'])
    return document


def read_l33_p333_continuation(payload):
    document = _l33_p333_document(payload)
    if document['schema'] != L33_P333_CONTINUATION_SCHEMA:
        return None
    return _l33_p333_continuation_block(document['continuation'])


def read_l33_p333_identity(payload):
    document = _l33_p333_document(payload)
    return {'identity': _l33_p333_identity_block(document['identity']),
            'origin': _l33_p333_origin_block(document['origin']),
            'walker': _l33_p333_walker_block(document['walker'])}


def decode_l33_p333_checkpoint(payload, expected_identity, resource_blobs,
                               expected_session, evaluation_digest, items_pak,
                               sdb_pak):
    document = _l33_p333_document(payload)
    if document['identity'] != _l33_p333_identity_block(expected_identity):
        raise PlacedCheckpointError(
            'schema28 identity does not match the earned L3_3 P333 admission')
    if (document['evaluation_sha256'] != _digest(evaluation_digest)
            or document['resource_sha256']
            != resource_fingerprints(resource_blobs)):
        raise PlacedCheckpointError(
            'schema28 evaluation or resource identity does not match sources')
    stored_session = _session_block(document['session'])
    expected_block = _session_block(expected_session)
    for key in _SESSION_KEYS:
        left, right = stored_session[key], expected_block[key]
        if isinstance(left, dict) or isinstance(right, dict):
            if left != right:
                raise PlacedCheckpointError('schema28 session %r mismatch' % key)
        elif not _session_value_matches(stored_session, key, left, right):
            raise PlacedCheckpointError('schema28 session %r mismatch' % key)
    committed = _owner_committed_block(document['committed'])
    expected = (L33_P333_COMMITTED
                if document['schema'] == L33_P333_SCHEMA
                else L33_P333_COMPOSED_COMMITTED)
    if committed != expected:
        raise PlacedCheckpointError('schema28 committed delta mismatch')
    if document['owner'] or document['script_owners'] or document['requests']:
        raise PlacedCheckpointError(
            'schema28 owner/script/request populations must be empty')
    return (committed, {}, {}, [],
            _l33_p333_walker_block(document['walker']),
            _l33_p333_origin_block(document['origin']))


def save_l33_p333_checkpoint(path, identity, committed, owner, walker, origin,
                             requests, resource_blobs, session_values,
                             evaluation_digest, items_pak, sdb_pak,
                             script_owners=None, continuation=None):
    path = resolve_path(path)
    payload = encode_l33_p333_checkpoint(
        identity, committed, owner, walker, origin, requests, resource_blobs,
        session_values, evaluation_digest, items_pak, sdb_pak,
        script_owners=script_owners, continuation=continuation)
    return _atomic_write(path, payload)


P344_CLOSED_SCHEMA = 32
P344_CLOSED_PROFILE = 'calculated-placed-closed-p344-l3-2-v1'
P344_CLOSED_IDENTITY = {
    'level': 'l3_2', 'target': [110, 85], 'area_key': 'L3_1', 'seed': 12345,
}
P344_CLOSED_ENTRY = {
    'name': 'L3_2_e_L3_1', 'x': 24, 'y': 154, 'direction': 7,
    'source_level': 'l3_1', 'script_name': 'tg_exit_L3_2.scr',
    'target_level': 'L3_2',
}
P344_CLOSED_COMMITTED = {
    'podstrekatel_povtor': 4.0,
    'shantazhist_povtor': 3.0,
    'result': 0.0,
}
P344_CLOSED_WALKER = {'x': 1254, 'y': 823, 'step': 12}
P344_CLOSED_WALKER_LEGACY = {'x': 1254, 'y': 826, 'step': 12}
P344_CLOSED_MEMBER = (
    r'scripts\dialogs\l3_1\l3_2.p344_marvian_podstrekatel.d344.age.cs')


def _p344_closed_member_sha(member_sha256):
    if (not isinstance(member_sha256, str) or len(member_sha256) != 64
            or any(ch not in '0123456789abcdef' for ch in member_sha256)):
        raise PlacedCheckpointError(
            'schema32 P344 member fingerprint is not a sha256')
    return member_sha256


def encode_p344_closed_checkpoint(identity, entry_point, committed, walker,
                                  member_sha256, owner=None, script_owners=None,
                                  requests=None):
    if identity != P344_CLOSED_IDENTITY:
        raise PlacedCheckpointError(
            'schema32 identity is not the exact completed P344 L3_2 boundary')
    if entry_point != P344_CLOSED_ENTRY:
        raise PlacedCheckpointError(
            'schema32 entry is not L3_2_e_L3_1(24,154,7)')
    if _owner_committed_block(committed) != P344_CLOSED_COMMITTED:
        raise PlacedCheckpointError(
            'schema32 committed state is not the exact completed P344 map')
    if (not isinstance(walker, dict)
            or walker.get('step') != 12
            or not _walker_in_goal(
                (walker.get('x', -1), walker.get('y', -1)),
                'l3_2', [110, 85],
                ((P344_CLOSED_WALKER['x'], P344_CLOSED_WALKER['y']),
                 (P344_CLOSED_WALKER_LEGACY['x'],
                  P344_CLOSED_WALKER_LEGACY['y'])))):
        raise PlacedCheckpointError(
            'schema32 walker is not the reached P344 player footprint')
    if owner or script_owners or requests:
        raise PlacedCheckpointError(
            'schema32 refuses fabricated populations on the owner-free route')
    document = {
        'schema': P344_CLOSED_SCHEMA,
        'profile': P344_CLOSED_PROFILE,
        'boundary': 'closed',
        'identity': dict(P344_CLOSED_IDENTITY, target=list(P344_CLOSED_IDENTITY['target'])),
        'entry_point': dict(P344_CLOSED_ENTRY),
        'committed': dict(P344_CLOSED_COMMITTED),
        'walker': dict(P344_CLOSED_WALKER),
        'dialogue_member': P344_CLOSED_MEMBER,
        'dialogue_sha256': _p344_closed_member_sha(member_sha256),
        'owner': {},
        'script_owners': {},
        'requests': {},
    }
    return json.dumps(document, sort_keys=True,
                      ensure_ascii=False).encode('utf-8')


def _p344_closed_document(payload):
    document = _json_loads(payload)
    _keys(document, ('schema', 'profile', 'boundary', 'identity',
                     'entry_point', 'committed', 'walker', 'dialogue_member',
                     'dialogue_sha256', 'owner', 'script_owners', 'requests'),
          'checkpoint')
    if (document['schema'] != P344_CLOSED_SCHEMA
            or document['profile'] != P344_CLOSED_PROFILE
            or document['boundary'] != 'closed'):
        raise PlacedCheckpointError(
            'checkpoint is not a closed completed P344 L3_2 document')
    if document['identity'] != P344_CLOSED_IDENTITY:
        raise PlacedCheckpointError(
            'schema32 identity is not the exact completed P344 L3_2 boundary')
    if document['entry_point'] != P344_CLOSED_ENTRY:
        raise PlacedCheckpointError(
            'schema32 entry is not L3_2_e_L3_1(24,154,7)')
    if _owner_committed_block(document['committed']) != P344_CLOSED_COMMITTED:
        raise PlacedCheckpointError(
            'schema32 committed state is not the exact completed P344 map')
    _dw = document['walker']
    if (not isinstance(_dw, dict) or _dw.get('step') != 12
            or not _walker_in_goal(
                (_dw.get('x', -1), _dw.get('y', -1)),
                'l3_2', [110, 85],
                ((P344_CLOSED_WALKER['x'], P344_CLOSED_WALKER['y']),
                 (P344_CLOSED_WALKER_LEGACY['x'],
                  P344_CLOSED_WALKER_LEGACY['y'])))):
        raise PlacedCheckpointError(
            'schema32 walker is not the reached P344 player footprint')
    if document['dialogue_member'] != P344_CLOSED_MEMBER:
        raise PlacedCheckpointError(
            'schema32 dialogue member is not the pinned P344 resource')
    _p344_closed_member_sha(document['dialogue_sha256'])
    if document['owner'] or document['script_owners'] or document['requests']:
        raise PlacedCheckpointError(
            'schema32 owner/script/request populations must be empty')
    return document


def read_p344_closed_identity(payload):
    document = _p344_closed_document(payload)
    return {'identity': dict(P344_CLOSED_IDENTITY,
                             target=list(P344_CLOSED_IDENTITY['target'])),
            'entry_point': dict(P344_CLOSED_ENTRY),
            'walker': dict(P344_CLOSED_WALKER),
            'dialogue_sha256': document['dialogue_sha256']}


def decode_p344_closed_checkpoint(payload, member_sha256):
    document = _p344_closed_document(payload)
    if document['dialogue_sha256'] != _p344_closed_member_sha(member_sha256):
        raise PlacedCheckpointError(
            'schema32 pinned P344 member digest does not match the package')
    return (dict(P344_CLOSED_COMMITTED),
            dict(P344_CLOSED_IDENTITY, target=list(P344_CLOSED_IDENTITY['target'])),
            dict(P344_CLOSED_ENTRY), dict(P344_CLOSED_WALKER))


def save_p344_closed_checkpoint(path, identity, entry_point, committed, walker,
                                member_sha256, owner=None, script_owners=None,
                                requests=None):
    path = resolve_path(path)
    payload = encode_p344_closed_checkpoint(
        identity, entry_point, committed, walker, member_sha256, owner,
        script_owners, requests)
    return _atomic_write(path, payload)
