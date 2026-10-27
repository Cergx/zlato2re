"""Read-only summaries for saves in the configured authoritative game tree."""
import re
from typing import NamedTuple

from automation.host_paths import resolve_host_path
from save_reader import SavError, load, load_info_area_key

_SLOT_RE = re.compile(r"slot([0-9]+)\.sav\Z", re.IGNORECASE)


class SaveSlot(NamedTuple):
    number: int
    file_name: str
    world_tag: str
    level_record_names: tuple[str, ...]
    saved_area_key: str
    user_name: str
    caption: str
    row_tag: str
    saved_time: tuple[int, ...]


class SlotProgress(NamedTuple):
    number: int
    visited_count: int
    saved_area_key: str


class DialogueCheckpoint(NamedTuple):
    number: int
    last_phrase: float | None
    last_answer: float | None
    alk: float | None
    kotar_povtor: float | None


def dialogue_checkpoints(save_dir=None):
    """Per-slot dialogue-checkpoint fingerprint.

    LastPhrase/LastAnswer locate the dialogue; alk and Kotar_povtor are
    the two flags==2 counter vars present in every slot (alk is 0.0
    everywhere; Kotar_povtor reads 1/3/6 as a repeat count). Slots 0/8/9
    share (15151.0, 13699.0, povtor 1.0) despite different visited
    counts. Missing keys read None, never invented.
    """
    from save_reader import load_vars, load_world

    root = save_dir or (resolve_host_path(
        'authoritative_zlato2', must_exist=True) / 'Saves')
    rows = []
    for number, path in sorted(
            (int(match.group(1)), path)
            for path in root.iterdir()
            if path.is_file() and (match := _SLOT_RE.fullmatch(path.name))):
        _tag, world = load_world(path.read_bytes())
        _count, variables = load_vars(world)
        by_name = dict((name, value) for name, value, _flags in variables)
        rows.append(DialogueCheckpoint(
            number, by_name.get('LastPhrase'), by_name.get('LastAnswer'),
            by_name.get('alk'), by_name.get('Kotar_povtor')))
    return tuple(rows)


def visited_and_saved_area(slots):
    """Pair visited-record count with the area key loaded from BT_INFO."""
    return tuple(SlotProgress(
        slot.number, len(slot.level_record_names), slot.saved_area_key)
        for slot in slots)


def _decode_identity_text(raw, field, file_name):
    try:
        return raw.decode('cp1251')
    except UnicodeDecodeError as exc:
        raise SavError('%s BT_INFO %s is not cp1251' % (file_name, field)) from exc


def configured_save_slots(save_dir=None):
    """Read verified per-level records plus BT_INFO area/name/caption identity.

    `save_dir` is a guarded test/refusal override: callers pass a project-local
    directory of copied saves. Default reads the configured authoritative tree.
    """
    save_dir = save_dir or (resolve_host_path(
        'authoritative_zlato2', must_exist=True) / 'Saves')

    paths = []
    for path in save_dir.iterdir():
        match = _SLOT_RE.fullmatch(path.name)
        if match and path.is_file():
            paths.append((int(match.group(1)), path))

    summaries = []
    for number, path in sorted(paths, key=lambda item: (item[0], item[1].name)):
        try:
            (world_tag, world), records = load(path.read_bytes())
        except (OSError, SavError) as exc:
            # The unreadable save is NAMED: a caller that refuses on a bad
            # source must be able to say which file was bad.
            raise SavError('%s is unreadable: %s' % (path.name, exc)) from exc
        if world_tag != b'BT_SCRN':
            raise SavError('%s has unexpected world tag %r'
                           % (path.name, world_tag))
        names = []
        for record_name, _value, payload in records:
            if payload[:8] != b'BT_PNAME':
                raise SavError('%s record %r is not BT_PNAME'
                               % (path.name, record_name))
            names.append(record_name)
        from save_reader import load_header, load_info_fields
        try:
            raw_name, raw_caption, area_key = load_info_fields(world)
            user_name = _decode_identity_text(raw_name, 'user name', path.name)
            caption = _decode_identity_text(raw_caption, 'caption', path.name)
        except SavError as exc:
            raise SavError('%s has no usable BT_INFO identity: %s'
                           % (path.name, exc)) from exc
        try:
            header = load_header(path.read_bytes())
        except SavError as exc:
            raise SavError('%s has no usable header row fields: %s'
                           % (path.name, exc)) from exc
        summaries.append(SaveSlot(
            number, path.name, world_tag.decode('ascii'), tuple(names),
            area_key, user_name, caption,
            header.row_tag.rstrip(b'\0').decode('ascii'),
            (header.year, header.month, header.day,
             header.hour, header.minute, header.second)))
    return tuple(summaries)
