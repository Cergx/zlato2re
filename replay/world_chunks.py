"""World-level BT_* chunk tiling (save writer FUN_14031b64 order).

The decompressed world is seven tag+length chunks tiling
exactly: BT_SCRN (500x375 screen dump, opaque here), BT_INFO
(fixed block, opaque here), BT_VARS, BT_TRIBE, BT_DIARY,
BT_HSTRY, BT_HERO. split_world validates the tiling;
join_world reassembles from (tag, body) parts -- bodies for
VARS/TRIBE/DIARY/HSTRY/HERO come from their respective writers
(bt_vars, tribe_chunk, diary_blocks, hstry_chunk, hero_chunk).
Round-trip byte-identical on slot0/slot1 (2026-12-15).
"""
from __future__ import annotations

import struct

WORLD_TAGS = (b'BT_SCRN ', b'BT_INFO ', b'BT_VARS ', b'BT_TRIBE',
              b'BT_DIARY', b'BT_HSTRY', b'BT_HERO ')


def split_world(world: bytes) -> list[tuple[bytes, bytes]]:
    """[(tag, body)] for the seven chunks; fail-closed tiling."""
    parts = []
    pos = 0
    while pos < len(world):
        if world[pos:pos + 3] != b'BT_':
            raise ValueError('world chunk desync at %d' % pos)
        tag = bytes(world[pos:pos + 8])
        if pos + 12 > len(world):
            raise ValueError('world chunk header truncated')
        length, = struct.unpack_from('<I', world, pos + 8)
        end = pos + 12 + length
        if end > len(world):
            raise ValueError('world chunk overruns world')
        parts.append((tag, bytes(world[pos + 12:end])))
        pos = end
    if [tag for tag, _body in parts] != list(WORLD_TAGS):
        raise ValueError('world chunk sequence mismatch: %r'
                         % ([tag for tag, _b in parts],))
    return parts


def join_world(parts) -> bytes:
    """Inverse of split_world: [(tag, body)] -> world bytes."""
    if [tag for tag, _body in parts] != list(WORLD_TAGS):
        raise ValueError('world chunk sequence mismatch')
    out = bytearray()
    for tag, body in parts:
        out += tag
        out += struct.pack('<I', len(body))
        out += body
    return bytes(out)
