"""Strict PORT_ONLY checkpoint for the calculated closed Kotar session.

This is not a native save format or world restore. It preserves only the
explicitly admitted l1_3 calculated session after a supported dialogue close
and quest drain. The caller must resolve checkpoint paths through
input_play._project_output_dir before reading or writing.
"""
from dataclasses import dataclass
from datetime import date
import hashlib
import json
import math
import os
import tempfile

from dialogue_delivery import DialogueDelivery
from game_clock import GameClock
from inventory import CurrentInventory, CurrentItem, ScriptPersonOwnerBinding
from quest_registration import DiaryRegistrations, QuestRegistrations, RegisteredQuest

FORMAT = 'zlato2re-port-kotar-checkpoint'
SCHEMA = 1
PROFILE = 'calculated-kotar-closed-session-v1'
MAX_CHECKPOINT_BYTES = 1_048_576


@dataclass(frozen=True)
class KotarSessionCheckpoint:
    scene: str
    admission_phase: str
    current_person_owner: ScriptPersonOwnerBinding
    script_state: dict
    quests: QuestRegistrations
    diary: DiaryRegistrations
    clock: GameClock
    delivery: DialogueDelivery
    presentation_cached_id: int
    presentation_mirror_id: int


def prepare_live_fields(restored):
    """Derive the complete supported runtime replacement before publication."""
    if not isinstance(restored, KotarSessionCheckpoint):
        raise ValueError('checkpoint returned an unsupported session')
    phase = restored.admission_phase
    if phase == 'closed_initial':
        admission = 'initial'
    elif phase == 'closed_repeat':
        admission = 'retained_repeat'
    else:
        raise ValueError('checkpoint admission phase is unsupported')
    if (restored.presentation_cached_id != restored.delivery.generation
            or restored.presentation_mirror_id
            != restored.delivery.generation):
        raise ValueError('checkpoint presentation and delivery disagree')
    return {
        'owner': restored.current_person_owner,
        'clock': restored.clock,
        'quests': restored.quests,
        'diary': restored.diary,
        'script_state': dict(restored.script_state),
        'delivery': restored.delivery,
        'presentation_cached_id': restored.presentation_cached_id,
        'presentation_mirror_id': restored.presentation_mirror_id,
        'phase': phase,
        'admission': admission,
    }

def resource_fingerprints(resource_blobs):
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
            raise ValueError('duplicate JSON key %r' % key)
        result[key] = value
    return result


def _json_loads(payload):
    if not isinstance(payload, bytes) or len(payload) > MAX_CHECKPOINT_BYTES:
        raise ValueError('checkpoint size is outside the supported limit')
    try:
        text = payload.decode('utf-8', errors='strict')
        return json.loads(text, object_pairs_hook=_unique_object,
                          parse_constant=_fail_constant)
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise ValueError('checkpoint is not complete UTF-8 JSON') from error


def _keys(value, expected, context):
    if not isinstance(value, dict) or set(value) != set(expected):
        raise ValueError('%s has missing or unsupported fields' % context)


def _int(value, minimum, maximum, context):
    if (isinstance(value, bool) or not isinstance(value, int)
            or not minimum <= value <= maximum):
        raise ValueError('%s is outside its supported integer range' % context)
    return value


def _uint(value, bits, context):
    return _int(value, 0, (1 << bits) - 1, context)


def _signed(value, bits, context):
    return _int(value, -(1 << (bits - 1)), (1 << (bits - 1)) - 1, context)


def _word_tuple(value, length, context, bits=32):
    if not isinstance(value, list) or len(value) != length:
        raise ValueError('%s must contain exactly %d words' % (context, length))
    return tuple(_uint(item, bits, context) for item in value)


def _quest_to_json(root):
    if not isinstance(root, RegisteredQuest):
        raise ValueError('quest root has an unsupported representation')
    result = {
        'key': root.key,
        'value_word': root.value_word,
        'flag_word': root.flag_word,
        'selector': root.selector,
        'date_words': list(root.date_words),
        'children': list(root.children),
        'completed_children': list(root.completed_children),
        'end_date_words': (list(root.end_date_words)
                           if root.end_date_words is not None else None),
    }
    _quest_from_json(result)
    return result


def _quest_from_json(value):
    _keys(value, ('key', 'value_word', 'flag_word', 'selector', 'date_words',
                  'children', 'completed_children', 'end_date_words'),
          'registered quest')
    key = _uint(value['key'], 11, 'quest key')
    value_word = _uint(value['value_word'], 32, 'quest value word')
    flag_word = _uint(value['flag_word'], 32, 'quest flag word')
    selector = _uint(value['selector'], 32, 'quest selector')
    dates = _word_tuple(value['date_words'], 3, 'quest date', bits=32)
    children_raw = value['children']
    completed_raw = value['completed_children']
    if (not isinstance(children_raw, list) or len(children_raw) > 15
            or not isinstance(completed_raw, list)):
        raise ValueError('quest child list is outside the supported capacity')
    children = tuple(_uint(child, 11, 'quest child key') for child in children_raw)
    completed = tuple(_uint(child, 11, 'completed quest child key')
                      for child in completed_raw)
    if (len(set(children)) != len(children)
            or len(set(completed)) != len(completed)
            or not set(completed).issubset(children)):
        raise ValueError('quest child/completion lists are inconsistent')
    end = value['end_date_words']
    end_dates = _word_tuple(end, 3, 'quest end date', bits=32) if end is not None else None
    return RegisteredQuest(key, value_word, flag_word, selector, dates,
                           children, completed, end_dates)


def _session_to_json(session):
    if not isinstance(session, KotarSessionCheckpoint):
        raise ValueError('unsupported checkpoint session object')
    owner = session.current_person_owner
    if not isinstance(owner, ScriptPersonOwnerBinding):
        raise ValueError('checkpoint owner binding is missing')
    current = owner.current_owner
    if not isinstance(current, CurrentInventory):
        raise ValueError('checkpoint current owner is missing')
    if not isinstance(session.quests, QuestRegistrations) or not isinstance(session.diary, DiaryRegistrations):
        raise ValueError('checkpoint quest/diary state is missing')
    if not isinstance(session.clock, GameClock) or not isinstance(session.delivery, DialogueDelivery):
        raise ValueError('checkpoint clock/delivery state is missing')
    if not isinstance(session.script_state, dict):
        raise ValueError('checkpoint script state must be an object')
    state = {}
    for key, value in session.script_state.items():
        if not isinstance(key, str) or not key:
            raise ValueError('script state key must be a non-empty string')
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError('script state value must be a number')
        if isinstance(value, float) and not math.isfinite(value):
            raise ValueError('script state value must be finite')
        state[key] = value
    return {
        'scene': session.scene,
        'admission_phase': session.admission_phase,
        'owner': {
            'person_name': owner.person_name,
            'current_owner': {
                'items': [
                    {'kind': item.kind,
                     'item_reference': item.item_reference,
                     'amount': item.amount,
                     'raw_flags': item.raw_flags,
                     'stack_limit': item.stack_limit}
                    for item in current.items
                ],
                'world_level': current.world_level,
                'rng_state_after_fill': current.rng_state_after_fill,
            },
        },
        'script_state': state,
        'quests': {
            'roots': [_quest_to_json(root) for root in session.quests.roots],
            'pending': [],
        },
        'diary': {'roots': [_quest_to_json(root) for root in session.diary.roots]},
        'clock': {
            'year': session.clock.year,
            'month': session.clock.month,
            'day': session.clock.day,
            'weekday': session.clock.weekday,
            'hour': session.clock.hour,
            'minute': session.clock.minute,
            'second': session.clock.second,
            'millisecond': session.clock.millisecond,
            'active': session.clock.active,
            'weekday_bias': session.clock.weekday_bias,
        },
        'delivery': {
            'generation': session.delivery.generation,
            'active': session.delivery.active,
        },
        'presentation': {
            'cached_id': session.presentation_cached_id,
            'mirror_id': session.presentation_mirror_id,
            'closed': True,
        },
    }


def _validate_session(session, *, rebase_tick=None):
    if not isinstance(session.script_state, dict):
        raise ValueError('checkpoint script state must be an object')
    if not isinstance(session.quests, QuestRegistrations):
        raise ValueError('checkpoint quest registration state is missing')
    if not isinstance(session.diary, DiaryRegistrations):
        raise ValueError('checkpoint diary state is missing')
    if session.scene != 'l1_3':
        raise ValueError('only the admitted l1_3 session can be checkpointed')
    if session.admission_phase not in ('closed_initial', 'closed_repeat'):
        raise ValueError('only a settled closed Kotar admission can be checkpointed')
    expected_repeat = 1.0 if session.admission_phase == 'closed_initial' else 2.0
    expected_script = {
        'L23_IvlisHome_HelpIvlis': 0.0,
        'Kotar_povtor': expected_repeat,
        'L1_Svetlograd_n1_GetWeapon': 0.0,
        'L1_Svetlograd_s1_MainQuest': 1.0,
    }
    if any(session.script_state.get(key) != value
           for key, value in expected_script.items()):
        raise ValueError('script state is not at a supported closed Kotar boundary')
    owner = session.current_person_owner
    if (not isinstance(owner, ScriptPersonOwnerBinding) or owner.person_name != 'Hero'
            or not isinstance(owner.current_owner, CurrentInventory)):
        raise ValueError('checkpoint requires the calculated Hero owner binding')
    current = owner.current_owner
    if not isinstance(current.items, tuple) or len(current.items) > 4096:
        raise ValueError('checkpoint current-owner item list is unsupported')
    _uint(current.world_level, 32, 'owner world level')
    _uint(current.rng_state_after_fill, 32, 'owner RNG state')
    for item in current.items:
        if not isinstance(item, CurrentItem):
            raise ValueError('checkpoint owner contains an unsupported item')
        _uint(item.kind, 32, 'item kind')
        _uint(item.item_reference, 32, 'item reference')
        _int(item.amount, 1, 0xffffffff, 'item amount')
        _uint(item.raw_flags, 32, 'item flags')
        _int(item.stack_limit, 1, 0xffffffff, 'item stack limit')
        if item.amount > item.stack_limit:
            raise ValueError('checkpoint item amount exceeds its stack limit')
    if current.count_reference(1019) != 1:
        raise ValueError('checkpoint requires exactly one retained item 1019')
    if session.quests.pending or session.quests.notification_count:
        raise ValueError('checkpoint cannot include pending quest notifications')
    if session.quests.roots != session.diary.roots:
        raise ValueError('checkpoint quest and diary projections disagree')
    if not isinstance(session.clock, GameClock) or session.clock.active is not True:
        raise ValueError('checkpoint requires the active calculated game clock')
    _int(session.clock.year, 1, 9999, 'clock year')
    _int(session.clock.month, 1, 12, 'clock month')
    _int(session.clock.day, 1, 31, 'clock day')
    try:
        date(session.clock.year, session.clock.month, session.clock.day)
    except ValueError as error:
        raise ValueError('checkpoint calendar date is invalid') from error
    _int(session.clock.weekday, 0, 6, 'clock weekday')
    _int(session.clock.hour, 0, 23, 'clock hour')
    _int(session.clock.minute, 0, 59, 'clock minute')
    _int(session.clock.second, 0, 59, 'clock second')
    _int(session.clock.millisecond, 0, 999, 'clock millisecond')
    _signed(session.clock.weekday_bias, 32, 'clock weekday bias')
    if not isinstance(session.delivery, DialogueDelivery) or session.delivery.active is not False:
        raise ValueError('checkpoint requires closed dialogue delivery')
    generation = _uint(session.delivery.generation, 32, 'delivery generation')
    if (_uint(session.presentation_cached_id, 32, 'presentation cache id') != generation
            or _uint(session.presentation_mirror_id, 32, 'presentation mirror id') != generation):
        raise ValueError('checkpoint presentation cache and delivery are unsynchronized')
    if rebase_tick is not None:
        _uint(rebase_tick, 32, 'resume tick')
        session = KotarSessionCheckpoint(
            session.scene, session.admission_phase, session.current_person_owner,
            session.script_state, session.quests, session.diary,
            GameClock(session.clock.year, session.clock.month, session.clock.day,
                      session.clock.weekday, session.clock.hour, session.clock.minute,
                      session.clock.second, session.clock.millisecond,
                      rebase_tick, session.clock.active, session.clock.weekday_bias),
            session.delivery, session.presentation_cached_id,
            session.presentation_mirror_id)
    return session


def _checkpoint_document(session, resource_blobs):
    session = _validate_session(session)
    _validate_item_templates(session, resource_blobs)
    return {
        'format': FORMAT,
        'schema': SCHEMA,
        'profile': PROFILE,
        'resource_sha256': resource_fingerprints(resource_blobs),
        'session': _session_to_json(session),
    }


def encode_checkpoint(session, resource_blobs):
    document = _checkpoint_document(session, resource_blobs)
    payload = (json.dumps(document, ensure_ascii=False, sort_keys=True,
                          separators=(',', ':'), allow_nan=False) + '\n').encode('utf-8')
    if len(payload) > MAX_CHECKPOINT_BYTES:
        raise ValueError('checkpoint exceeds the supported size limit')
    return payload


def _safe_item_references(raw_session):
    try:
        owner = raw_session['owner']
        current = owner['current_owner']
        items = current['items']
    except (KeyError, TypeError) as error:
        raise ValueError('checkpoint is missing current-owner item state') from error
    if not isinstance(items, list) or len(items) > 4096:
        raise ValueError('checkpoint item list is outside the supported limit')
    references = set()
    for row in items:
        if not isinstance(row, dict) or 'item_reference' not in row:
            raise ValueError('checkpoint item row has no reference')
        references.add(_uint(row['item_reference'], 32, 'item reference'))
    return tuple(sorted(references))


def _session_from_json(value, now_tick):
    _keys(value, ('scene', 'admission_phase', 'owner', 'script_state', 'quests',
                  'diary', 'clock', 'delivery', 'presentation'), 'session')
    owner_json = value['owner']
    _keys(owner_json, ('person_name', 'current_owner'), 'owner binding')
    current_json = owner_json['current_owner']
    _keys(current_json, ('items', 'world_level', 'rng_state_after_fill'), 'current owner')
    items_raw = current_json['items']
    if not isinstance(items_raw, list) or len(items_raw) > 4096:
        raise ValueError('checkpoint item list is outside the supported limit')
    items = []
    for row in items_raw:
        _keys(row, ('kind', 'item_reference', 'amount', 'raw_flags', 'stack_limit'),
              'current item')
        items.append(CurrentItem(
            _uint(row['kind'], 32, 'item kind'),
            _uint(row['item_reference'], 32, 'item reference'),
            _int(row['amount'], 1, 0xffffffff, 'item amount'),
            _uint(row['raw_flags'], 32, 'item flags'),
            _int(row['stack_limit'], 1, 0xffffffff, 'item stack limit')))
    owner = ScriptPersonOwnerBinding(
        owner_json['person_name'], CurrentInventory(
            tuple(items), _uint(current_json['world_level'], 32, 'owner world level'),
            _uint(current_json['rng_state_after_fill'], 32, 'owner RNG state')))
    state_json = value['script_state']
    if not isinstance(state_json, dict):
        raise ValueError('script state must be an object')
    script_state = {}
    for key, number in state_json.items():
        if not isinstance(key, str) or not key:
            raise ValueError('script state key must be a non-empty string')
        if (isinstance(number, bool) or not isinstance(number, (int, float))
                or (isinstance(number, float) and not math.isfinite(number))):
            raise ValueError('script state contains a non-finite or non-numeric value')
        script_state[key] = number
    quests_json = value['quests']
    _keys(quests_json, ('roots', 'pending'), 'quests')
    if quests_json['pending'] != []:
        raise ValueError('checkpoint cannot include pending quest notifications')
    if not isinstance(quests_json['roots'], list):
        raise ValueError('quest roots must be a list')
    diary_json = value['diary']
    _keys(diary_json, ('roots',), 'diary')
    if not isinstance(diary_json['roots'], list):
        raise ValueError('diary roots must be a list')
    quests = QuestRegistrations(tuple(_quest_from_json(row) for row in quests_json['roots']), ())
    diary = DiaryRegistrations(tuple(_quest_from_json(row) for row in diary_json['roots']))
    clock_json = value['clock']
    _keys(clock_json, ('year', 'month', 'day', 'weekday', 'hour', 'minute',
                       'second', 'millisecond', 'active', 'weekday_bias'), 'clock')
    if clock_json['active'] is not True:
        raise ValueError('checkpoint game clock is not active')
    clock = GameClock(
        _int(clock_json['year'], 1, 9999, 'clock year'),
        _int(clock_json['month'], 1, 12, 'clock month'),
        _int(clock_json['day'], 1, 31, 'clock day'),
        _int(clock_json['weekday'], 0, 6, 'clock weekday'),
        _int(clock_json['hour'], 0, 23, 'clock hour'),
        _int(clock_json['minute'], 0, 59, 'clock minute'),
        _int(clock_json['second'], 0, 59, 'clock second'),
        _int(clock_json['millisecond'], 0, 999, 'clock millisecond'),
        _uint(now_tick, 32, 'resume tick'), True,
        _signed(clock_json['weekday_bias'], 32, 'clock weekday bias'))
    try:
        date(clock.year, clock.month, clock.day)
    except ValueError as error:
        raise ValueError('checkpoint calendar date is invalid') from error
    delivery_json = value['delivery']
    _keys(delivery_json, ('generation', 'active'), 'delivery')
    if delivery_json['active'] is not False:
        raise ValueError('checkpoint dialogue delivery is active')
    delivery = DialogueDelivery(_uint(delivery_json['generation'], 32,
                                      'delivery generation'), False)
    presentation = value['presentation']
    _keys(presentation, ('cached_id', 'mirror_id', 'closed'), 'presentation')
    if presentation['closed'] is not True:
        raise ValueError('checkpoint presentation is not closed')
    session = KotarSessionCheckpoint(
        value['scene'], value['admission_phase'], owner, script_state, quests,
        diary, clock, delivery,
        _uint(presentation['cached_id'], 32, 'presentation cache id'),
        _uint(presentation['mirror_id'], 32, 'presentation mirror id'))
    return _validate_session(session, rebase_tick=now_tick)


def decode_checkpoint(payload, resource_blob_provider, now_tick):
    document = _json_loads(payload)
    _keys(document, ('format', 'schema', 'profile', 'resource_sha256', 'session'),
          'checkpoint')
    if document['format'] != FORMAT or document['schema'] != SCHEMA or document['profile'] != PROFILE:
        raise ValueError('checkpoint format, schema, or profile is incompatible')
    if not callable(resource_blob_provider):
        raise ValueError('checkpoint resource provider is required')
    raw_session = document['session']
    item_references = _safe_item_references(raw_session)
    resource_blobs = resource_blob_provider(item_references)
    expected_resources = resource_fingerprints(resource_blobs)
    recorded_resources = document['resource_sha256']
    if (not isinstance(recorded_resources, dict)
            or recorded_resources != expected_resources):
        raise ValueError('checkpoint resource identity does not match this port')
    session = _session_from_json(raw_session, now_tick)
    _validate_item_templates(session, resource_blobs)
    return session


def _validate_item_templates(session, resource_blobs):
    from item_catalog import parse_tag4_item_record

    owner = session.current_person_owner.current_owner
    for reference in sorted({item.item_reference for item in owner.items}):
        name = 'items\\data\\%d.itm' % reference
        candidates = [payload for key, payload in resource_blobs.items()
                      if key.endswith(':' + name)]
        if len(candidates) != 1:
            raise ValueError('checkpoint lacks one exact current item template')
        template = parse_tag4_item_record(candidates[0])
        kind, flags, stack_limit = template['unresolved_header']
        if template['template_id'] != reference:
            raise ValueError('checkpoint item template reference mismatch')
        for item in owner.items:
            if item.item_reference == reference and (
                    item.kind != kind or item.raw_flags != flags
                    or item.stack_limit != stack_limit):
                raise ValueError('checkpoint item metadata disagrees with its template')


def load_checkpoint(path, resource_blob_provider, now_tick):
    with open(path, 'rb') as stream:
        payload = stream.read(MAX_CHECKPOINT_BYTES + 1)
    return decode_checkpoint(payload, resource_blob_provider, now_tick)


def save_checkpoint(path, session, resource_blobs):
    payload = encode_checkpoint(session, resource_blobs)
    directory = os.path.dirname(os.path.abspath(path))
    if not os.path.isdir(directory):
        os.makedirs(directory, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix='.kotar-checkpoint-', suffix='.tmp',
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
