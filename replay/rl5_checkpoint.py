"""Strict PORT_ONLY checkpoint for the calculated RL_5 session.

This is not a native save format and not a world restore. It preserves only
the already modelled state of one calculated RL_5 port session at a settled
position with the dialogue closed: world position and its fractional movement
accumulator, camera state, idle heading and camera-follow mode, the admitted
party roster, dialogue session overrides and stored authored ally policy. A
fresh port process can restore that state through the ordinary launch controls
and continue from it.

The checkpoint is resource-checked: the digests of the resources the session
was calculated from are stored, and a restore whose resources differ is
refused. Every other input is validated strictly, and an invalid checkpoint
fails closed instead of restoring a partial state.
"""
from dataclasses import dataclass
import hashlib
import json
import math
import os
import tempfile

FORMAT = 'zlato2re-port-rl5-checkpoint'
SCHEMA = 2
PROFILE = 'calculated-rl5-settled-session-v2'
SCENE = 'RL_5'
MAX_CHECKPOINT_BYTES = 1_048_576
MAX_PARTY_MEMBERS = 64
MAX_SESSION_OVERRIDES = 256


@dataclass(frozen=True)
class Rl5SessionCheckpoint:
    """The restored state of one calculated RL_5 port session."""
    camera: tuple
    world_position: tuple
    float_world: tuple
    cell: tuple
    heading: int
    camera_follow_enabled: bool
    party_members: tuple
    session_overrides: dict
    policies: dict
    policy_flags: dict


def resource_fingerprints(resource_blobs):
    """The digests of the resources the session was calculated from."""
    if not isinstance(resource_blobs, dict) or not resource_blobs:
        raise ValueError('checkpoint resource identity must be non-empty')
    result = {}
    for name, payload in resource_blobs.items():
        if (not isinstance(name, str) or not name or '\x00' in name
                or not isinstance(payload, bytes)):
            raise ValueError('invalid checkpoint resource identity entry')
        result[name] = hashlib.sha256(payload).hexdigest()
    return dict(sorted(result.items()))


def _fail_constant(value):
    raise ValueError('non-finite JSON constant %s' % value)


def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError('duplicate checkpoint key %r' % (key,))
        result[key] = value
    return result


def _json_loads(payload):
    return json.loads(payload.decode('utf-8'),
                      object_pairs_hook=_unique_object,
                      parse_constant=_fail_constant)


def _keys(value, expected, context):
    if not isinstance(value, dict):
        raise ValueError('%s must be an object' % context)
    if set(value) != set(expected):
        raise ValueError('%s has unexpected keys %r' % (context, sorted(value)))
    return value


def _int(value, minimum, maximum, context):
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError('%s must be an integer' % context)
    if not minimum <= value <= maximum:
        raise ValueError('%s is outside the supported range' % context)
    return value


def _pair(value, context, minimum=-2147483648, maximum=2147483647):
    if not isinstance(value, (list, tuple)) or len(value) != 2:
        raise ValueError('%s must be a pair' % context)
    return (_int(value[0], minimum, maximum, context + ' x'),
            _int(value[1], minimum, maximum, context + ' y'))


def _number(value, context):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError('%s must be numeric' % context)
    if isinstance(value, float) and not math.isfinite(value):
        raise ValueError('%s must be finite' % context)
    return value


def _float_pair(value, context):
    if not isinstance(value, (list, tuple)) or len(value) != 2:
        raise ValueError('%s must be a pair' % context)
    return (_number(value[0], context + ' x'),
            _number(value[1], context + ' y'))


def _string_map(value, context, limit):
    if not isinstance(value, dict) or len(value) > limit:
        raise ValueError('%s must be an object of at most %d entries'
                         % (context, limit))
    result = {}
    for key, number in value.items():
        if not isinstance(key, str) or not key or '\x00' in key:
            raise ValueError('%s has an invalid key' % context)
        result[key] = _number(number, context + ' ' + key)
    return dict(sorted(result.items()))


def _int_map(value, context, limit):
    if not isinstance(value, dict) or len(value) > limit:
        raise ValueError('%s must be an object of at most %d entries'
                         % (context, limit))
    result = {}
    for key, number in value.items():
        if not isinstance(key, str) or not key or '\x00' in key:
            raise ValueError('%s has an invalid key' % context)
        result[key] = _int(number, 0, 0xffffffff, context + ' ' + key)
    return dict(sorted(result.items()))


def _document(session, resource_blobs):
    _keys(session, ('camera', 'world_position', 'float_world', 'cell',
                    'heading', 'camera_follow_enabled', 'party_members',
                    'session_overrides', 'policies', 'policy_flags'),
          'session')
    camera = _pair(session['camera'], 'camera')
    world = _pair(session['world_position'], 'world position')
    float_world = _float_pair(session['float_world'], 'float world position')
    if tuple(int(value) for value in float_world) != world:
        raise ValueError('float world position disagrees with world position')
    cell = _pair(session['cell'], 'cell')
    heading = _int(session['heading'], 0, 7, 'heading')
    camera_follow_enabled = session['camera_follow_enabled']
    if type(camera_follow_enabled) is not bool:
        raise ValueError('camera follow enabled must be a boolean')
    from ground_movement import CELL_SIZE
    if cell != (world[0] // CELL_SIZE[0], world[1] // CELL_SIZE[1]):
        raise ValueError('the checkpoint cell disagrees with its world position')
    members = session['party_members']
    if not isinstance(members, list) or len(members) > MAX_PARTY_MEMBERS:
        raise ValueError('party roster is outside the supported limit')
    for member in members:
        if not isinstance(member, str) or not member or '\x00' in member:
            raise ValueError('party roster has an invalid member')
    if len(set(members)) != len(members):
        raise ValueError('party roster has a duplicate member')
    if any(member not in {'L2_1.P143_Zemfira'} for member in members):
        raise ValueError('party roster names a member outside the admitted roster')
    policies = _int_map(session['policies'], 'policy codes', MAX_PARTY_MEMBERS)
    flags = _int_map(session['policy_flags'], 'policy flags', MAX_PARTY_MEMBERS)
    roster = set(members) | {'L2_1.P143_Zemfira'}
    for person in list(policies) + list(flags):
        if person not in roster:
            raise ValueError('a stored policy names a member outside the roster')
    return {
        'format': FORMAT,
        'schema': SCHEMA,
        'profile': PROFILE,
        'scene': SCENE,
        'camera': list(camera),
        'world_position': list(world),
        'float_world': list(float_world),
        'cell': list(cell),
        'party_members': list(members),
        'session_overrides': _string_map(session['session_overrides'],
                                         'session overrides',
                                         MAX_SESSION_OVERRIDES),
        'policies': policies,
        'policy_flags': flags,
        'heading': heading,
        'camera_follow_enabled': camera_follow_enabled,
        'resources': resource_fingerprints(resource_blobs),
    }


def encode_checkpoint(session, resource_blobs):
    document = _document(session, resource_blobs)
    payload = (json.dumps(document, ensure_ascii=False, sort_keys=True,
                          separators=(',', ':'), allow_nan=False) + '\n').encode('utf-8')
    if len(payload) > MAX_CHECKPOINT_BYTES:
        raise ValueError('checkpoint exceeds the supported size limit')
    return payload


def _session_from_json(value):
    _keys(value, ('camera', 'world_position', 'float_world', 'cell',
                  'heading', 'camera_follow_enabled', 'party_members',
                  'session_overrides', 'policies', 'policy_flags'), 'session')
    heading = _int(value['heading'], 0, 7, 'heading')
    camera_follow_enabled = value['camera_follow_enabled']
    if type(camera_follow_enabled) is not bool:
        raise ValueError('camera follow enabled must be a boolean')
    world = _pair(value['world_position'], 'world position')
    float_world = _float_pair(value['float_world'], 'float world position')
    if tuple(int(coordinate) for coordinate in float_world) != world:
        raise ValueError('float world position disagrees with world position')
    cell = _pair(value['cell'], 'cell')
    # The wire decoder checks integer/fractional position and cell
    # consistency only. Live scene bounds and terrain support are checked
    # by GroundMovement.restore_position before session state is published.
    from ground_movement import CELL_SIZE
    if cell != (world[0] // CELL_SIZE[0], world[1] // CELL_SIZE[1]):
        raise ValueError('the restored cell disagrees with the restored '
                         'world position')
    members = value['party_members']
    if not isinstance(members, list) or len(members) > MAX_PARTY_MEMBERS:
        raise ValueError('party roster is outside the supported limit')
    for member in members:
        if not isinstance(member, str) or not member or '\x00' in member:
            raise ValueError('party roster has an invalid member')
    if len(set(members)) != len(members):
        raise ValueError('party roster has a duplicate member')
    if any(member not in {'L2_1.P143_Zemfira'} for member in members):
        raise ValueError('party roster names a member outside the admitted roster')
    policies = _int_map(value['policies'], 'policy codes', MAX_PARTY_MEMBERS)
    flags = _int_map(value['policy_flags'], 'policy flags', MAX_PARTY_MEMBERS)
    roster = set(members) | {'L2_1.P143_Zemfira'}
    for person in list(policies) + list(flags):
        if person not in roster:
            raise ValueError('a stored policy names a member outside the roster')
    return Rl5SessionCheckpoint(
        camera=_pair(value['camera'], 'camera'),
        world_position=world,
        float_world=float_world,
        cell=cell,
        heading=heading,
        camera_follow_enabled=camera_follow_enabled,
        party_members=tuple(members),
        session_overrides=_string_map(value['session_overrides'],
                                      'session overrides', MAX_SESSION_OVERRIDES),
        policies=policies,
        policy_flags=flags)


def decode_checkpoint(payload, resource_blob_provider):
    """Decode and validate a checkpoint, or fail closed."""
    if not isinstance(payload, bytes):
        raise ValueError('checkpoint payload must be bytes')
    if len(payload) > MAX_CHECKPOINT_BYTES:
        raise ValueError('checkpoint exceeds the supported size limit')
    document = _json_loads(payload)
    _keys(document, ('format', 'schema', 'profile', 'scene', 'camera',
                     'world_position', 'float_world', 'cell', 'heading',
                     'camera_follow_enabled', 'party_members',
                     'session_overrides', 'policies', 'policy_flags',
                     'resources'), 'checkpoint')
    if document['format'] != FORMAT:
        raise ValueError('checkpoint is not an RL_5 port checkpoint')
    if type(document['schema']) is not int or document['schema'] != SCHEMA:
        raise ValueError('unsupported RL_5 checkpoint schema')
    if document['profile'] != PROFILE:
        raise ValueError('unsupported RL_5 checkpoint profile')
    if document['scene'] != SCENE:
        raise ValueError('checkpoint is not an RL_5 checkpoint')
    expected = resource_fingerprints(resource_blob_provider())
    if document['resources'] != expected:
        raise ValueError('checkpoint resources disagree with the current ones')
    return _session_from_json({
        'camera': document['camera'],
        'world_position': document['world_position'],
        'cell': document['cell'],
        'float_world': document['float_world'],
        'heading': document['heading'],
        'camera_follow_enabled': document['camera_follow_enabled'],
        'party_members': document['party_members'],
        'session_overrides': document['session_overrides'],
        'policies': document['policies'],
        'policy_flags': document['policy_flags'],
    })


def load_checkpoint(path, resource_blob_provider):
    with open(path, 'rb') as stream:
        payload = stream.read(MAX_CHECKPOINT_BYTES + 1)
    return decode_checkpoint(payload, resource_blob_provider)


def save_checkpoint(path, session, resource_blobs):
    payload = encode_checkpoint(session, resource_blobs)
    directory = os.path.dirname(os.path.abspath(path))
    if not os.path.isdir(directory):
        os.makedirs(directory, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix='.rl5-checkpoint-', suffix='.tmp',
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
