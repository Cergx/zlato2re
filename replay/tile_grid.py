"""Level tile geometry (BLK_MHDR grid), headless port.

MHDR = [W][H] + W*H tiles of 24 bytes (4 x 6-byte sub-cells;
2x2 cells per tile). l1_3: 174x174, l1_2: 168x164 (EXACT both).
Walkability is NOT decoded (the native blocked-bit needs a live
capture on an .lvl level; RL_5 patches don't apply). Tile bytes
are raw; the hero floor tile vs void tiles differ structurally.
"""
from __future__ import annotations

import os
import struct

from automation.host_paths import resolve_host_path
from replay.lvl_reader import load_level
from replay.pak_reader import Pak

TILE_BYTES = 24


def load_grid(level: str) -> tuple[int, int, bytes]:
    """Grid (W, H) + raw tile payload for one level (EXACT)."""
    base = os.fspath(resolve_host_path('authoritative_zlato2')) + '\\Data'
    data = load_level(Pak(os.path.join(base, 'levels.pak')),
                      'levels\\lvl\\%s.lvl' % level).first('BLK_MHDR').data
    width, height = struct.unpack_from('<2i', data)
    payload = data[8:]
    if len(payload) != width * height * TILE_BYTES:
        raise ValueError('MHDR length mismatch for %s: %d != %dx%dx%d'
                         % (level, len(payload), width, height, TILE_BYTES))
    return width, height, payload


def tile_at(grid: tuple[int, int, bytes], tx: int, ty: int) -> bytes:
    """Raw 24 bytes of tile (tx, ty)."""
    width, height, payload = grid
    if not 0 <= tx < width or not 0 <= ty < height:
        raise IndexError('tile (%d,%d) outside %dx%d' % (tx, ty, width,
                                                         height))
    offset = (ty * width + tx) * TILE_BYTES
    return payload[offset:offset + TILE_BYTES]
