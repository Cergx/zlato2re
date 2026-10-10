"""Read-only summaries for saves in the configured authoritative game tree."""
import re
import struct
from typing import NamedTuple

from automation.host_paths import resolve_host_path
from save_reader import SavError, load

_SLOT_RE = re.compile(r"slot([0-9]+)\.sav\Z", re.IGNORECASE)


def _scene_candidate(world, record_names):
    """Return a structurally matched BT_PNAME name, never a saved-state claim.

    Across the configured corpus, exactly one length-prefixed BT_PNAME record
    name sits 12 bytes before the single BT_VARS marker in BT_SCRN. Slot0's
    candidate L1_3 matches the observed post-load scene; other slots remain
    STRONG_INFERENCE until individually checked against native loads.
    """
    marker = b'BT_VARS '
    marker_pos = world.find(marker)
    if world[:7] != b'BT_SCRN' or marker_pos < 0:
        return None
    if world.find(marker, marker_pos + len(marker)) >= 0:
        return None

    matches = []
    for name in record_names:
        encoded = name.encode('ascii')
        start = 0
        while True:
            pos = world.find(encoded, start)
            if pos < 4:
                break
            start = pos + 1
            if (struct.unpack_from('<I', world, pos - 4)[0] == len(encoded)
                    and pos + len(encoded) + 12 == marker_pos):
                matches.append(name)
    return matches[0] if len(matches) == 1 else None


class SaveSlot(NamedTuple):
    number: int
    file_name: str
    world_tag: str
    level_record_names: tuple[str, ...]
    scene_candidate: str | None


class SlotProgress(NamedTuple):
    number: int
    visited_count: int
    current_candidate: str | None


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


def visited_vs_current(slots):
    """Split each slot into visited levels vs current scene.

    BT_PNAME record names accumulate one per visited level; the scene
    candidate (when structurally unique) is the current location. Slots
    4/5 share the same 14 visited levels but point at different current
    scenes (L1_2_10 vs L1_1): same progress, different position.
    """
    return tuple(SlotProgress(
        slot.number, len(slot.level_record_names), slot.scene_candidate)
        for slot in slots)


def configured_save_slots():
    """Read verified slot records and one conservative scene-id candidate."""
    save_dir = resolve_host_path(
        'authoritative_zlato2', must_exist=True) / 'Saves'
    if not save_dir.is_dir():
        raise FileNotFoundError('configured Saves directory is missing')

    paths = []
    for path in save_dir.iterdir():
        match = _SLOT_RE.fullmatch(path.name)
        if match and path.is_file():
            paths.append((int(match.group(1)), path))

    summaries = []
    for number, path in sorted(paths, key=lambda item: (item[0], item[1].name)):
        (world_tag, world), records = load(path.read_bytes())
        if world_tag != b'BT_SCRN':
            raise SavError('%s has unexpected world tag %r'
                           % (path.name, world_tag))
        names = []
        for record_name, _value, payload in records:
            if payload[:8] != b'BT_PNAME':
                raise SavError('%s record %r is not BT_PNAME'
                               % (path.name, record_name))
            names.append(record_name)
        candidate = _scene_candidate(world, names)
        summaries.append(SaveSlot(
            number, path.name, world_tag.decode('ascii'), tuple(names),
            candidate))
    return tuple(summaries)
