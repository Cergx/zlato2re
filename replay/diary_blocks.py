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
