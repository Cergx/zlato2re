"""BT_DIARY block walk (marker-spanned sub-records), headless port.

slot1's diary tiles EXACTLY: a 48-dword head (magic/len/count@3=42 +
first-entry header) + 197 marker blocks (gap 22 x126 / 45 x41 /
8 x15 / 14 x15) + a 2-dword end marker [0x14004F33, 0]. Blocks 22/45/14
carry a date triple; block-8 is dateless. Payload word meanings stay
open; the walk pins shape, count and exact tiling. Proven join
(2026-12-14): the 41 size-45 blocks' (w1,w2) pairs are exactly the
cross-family diary edges (diary_graph internal/cross split 141/41);
count@3=42 = 41 cross + root [INFERENCE stands].
"""
from __future__ import annotations

import os
import struct

from automation.host_paths import resolve_host_path

MARKER = 335564595
HEAD_DWORDS = 48


def diary_chunk(slot: int) -> bytes:
    """Raw BT_DIARY chunk bytes for a disposable save slot."""
    base = os.fspath(resolve_host_path('authoritative_zlato2'))
    path = os.path.join(base, 'Saves', 'slot%d.sav' % slot)
    with open(path, 'rb') as stream:
        payload = stream.read()
    from save_reader import load_world
    world = load_world(payload)[1]
    start = world.find(b'BT_DIARY')
    return world[start:world.find(b'BT_', start + 8)]


def walk_blocks(chunk: bytes) -> dict:
    """head + blocks + end; raises unless the tiling is exact."""
    count = len(chunk) // 4
    words = struct.unpack_from('<%di' % count, chunk[:count * 4])
    if words[0] != 1147098178 or words[1] != 1498562889:
        raise ValueError('diary magic drift')
    marks = [i for i in range(count) if words[i] == MARKER]
    if not marks or marks[0] != HEAD_DWORDS:
        raise ValueError('first marker at %r, want %d'
                         % (marks[:1], HEAD_DWORDS))
    if marks[-1] != count - 2 or words[count - 1] != 0:
        raise ValueError('end marker drift')
    blocks = []
    for a, b in zip(marks, marks[1:] + [count]):
        size = (2 if b == count else b - a)
        entry = {'offset': a, 'size': size}
        if size == 22:
            dated = (words[a + 15] in (1124, 1125)
                     and 1 <= words[a + 16] <= 12
                     and 1 <= words[a + 17] <= 31)
            entry.update(group=words[a + 1], stage=words[a + 2],
                         dated=dated,
                         date=(words[a + 15], words[a + 16], words[a + 17])
                         if dated else None)
        elif size == 45:
            entry.update(group=words[a + 2])
        blocks.append(entry)
    tiled = HEAD_DWORDS + sum(bl['size'] for bl in blocks)
    if tiled != count:
        raise ValueError('tiling drift: %d vs %d' % (tiled, count))
    return {'head': words[:HEAD_DWORDS], 'count': words[3],
            'head_group': words[4], 'blocks': blocks}


def logical_records(walk: dict) -> list:
    """Merge split 22s (8+14 and 14+8 pairs) into logical records.

    Returns [{offsets, size}] with size 22/45/2; raises on an
    unpairable 8/14 fragment.
    """
    blocks = walk['blocks']
    records = []
    skip = False
    for index, block in enumerate(blocks):
        if skip:
            skip = False
            continue
        size = block['size']
        if size in (8, 14):
            if index + 1 >= len(blocks):
                raise ValueError('trailing fragment at %d'
                                 % block['offset'])
            follower = blocks[index + 1]
            if size + follower['size'] != 22:
                raise ValueError('unpairable fragment at %d'
                                 % block['offset'])
            records.append({'offsets': (block['offset'],
                                        follower['offset']),
                            'size': 22})
            skip = True
        else:
            records.append({'offsets': (block['offset'],), 'size': size})
    return records


def stage_texts(walk: dict, quest_tables: dict) -> dict:
    """stage -> {group, dated, date, tech, lit} for 22-blocks.

    Raises on a stage missing from quest_tables (join must be total).
    """
    found = {}
    for block in walk['blocks']:
        if block['size'] != 22:
            continue
        stage = block['stage']
        if stage not in quest_tables:
            raise ValueError('stage %d missing from quest_tables' % stage)
        entry = quest_tables[stage]
        found[stage] = {'group': block['group'], 'dated': block['dated'],
                        'date': block['date'], 'tech': entry['tech'],
                        'lit': entry['lit']}
    return found


RECORD_WORDS = 22  # 0x58-byte diary record (FUN_14058768/140588c8)


def read_diary_chunk(chunk: bytes) -> dict:
    """Native reader framing (FUN_140588c8), fail-closed exact-EOF.

    Layout: tag(2 words) + byte-length word + group count, then
    per group [record count][count x 22-word records], then a
    bitmap-record count and that many bare 22-word records (the
    reader assigns them dense bitmap indices 0..n-1). Verified
    EOF-exact on slot0/slot1 chunks (2026-12-15).
    """
    if len(chunk) % 4:
        raise ValueError('diary chunk not dword-aligned')
    words = struct.unpack('<%di' % (len(chunk) // 4), chunk)
    if len(words) < 4 or words[0] != 1147098178 or words[1] != 1498562889:
        raise ValueError('diary magic drift')
    if words[2] != (len(words) - 3) * 4:
        raise ValueError('diary length word mismatch')
    pos = 3

    def take(count):
        nonlocal pos
        if pos + count > len(words):
            raise ValueError('diary chunk truncated')
        out = words[pos:pos + count]
        pos += count
        return out

    def take_u32():
        return take(1)[0] & 0xFFFFFFFF

    groups = []
    for _ in range(take_u32()):
        sc = take_u32()
        groups.append([take(RECORD_WORDS) for _ in range(sc)])
    records = [take(RECORD_WORDS) for _ in range(take_u32())]
    if pos != len(words):
        raise ValueError('diary chunk does not end at EOF')
    return {'groups': groups, 'records': records}


def write_diary_chunk(groups, records) -> bytes:
    """Native writer framing (FUN_14058768 + caller tag/length).

    ``groups``: iterable of record iterables (each record exactly
    22 words); ``records``: the dense bitmap records in index
    order. Emits tag + byte-length + counts + payloads; the read
    back of slot0/slot1 chunks is byte-identical (tested).
    """
    body = []

    def put_record(record):
        record = tuple(record)
        if len(record) != RECORD_WORDS:
            raise ValueError('diary record must be 22 words')
        body.extend(record)

    body.append(len(groups))
    for group in groups:
        group = list(group)
        body.append(len(group))
        for record in group:
            put_record(record)
    body.append(len(records))
    for record in records:
        put_record(record)
    words = [1147098178, 1498562889, len(body) * 4] + body
    return struct.pack('<%di' % len(words), *words)


def current_quest_texts(walk: dict, quest_tables: dict) -> dict:
    """group -> {stage, date, tech, lit} for the pending (dateless) stage.

    Groups without a dateless 22-block are absent (completed or stageless).
    """
    texts = stage_texts(walk, quest_tables)
    current = {}
    for stage, entry in texts.items():
        if not entry['dated']:
            group = entry['group']
            if group in current:
                raise ValueError('group %d has two pending stages' % group)
            current[group] = {'stage': stage, 'date': entry['date'],
                              'tech': entry['tech'], 'lit': entry['lit']}
    return current
