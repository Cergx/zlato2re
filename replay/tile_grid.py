"""Level tile geometry (BLK_MHDR grid), headless port.

MHDR = [W][H] + W*H tiles of 24 bytes. File tile order is
COLUMN-major (index tx*H+ty): the EXE level builder FUN_00426490
iterates tileX outer / tileY inner reading the block stream
sequentially into the +0x330 collision table, and the RL_5 native
fixture (slot1-rl5-route-world: native bit 0x100 << subindex over
the captured patch) is reproduced EXACTLY (0 FP / 0 FN over 729
cells) only under column-major + subcell order (y&1)*2+(x&1).
The earlier row-major reading (and its failed walkability test)
was a transposition artifact.

Sub-cell = [u32 value][i16 index] (builder FUN_004011ac dword +
FUN_00401188 short per sub-cell): value bytes0-3 = tex u16, enum
byte, zero; index bytes4-5 = byte4 + flag byte (0xffff = absent).

Static cell walkability (native): cell (cx, cy) is blocked iff
bit (8 + ((cy&1)*2 + (cx&1))) of the tile's FIRST sub-cell dword
is set (FUN_00426234 test called by Server ffd4 with param 0x100;
dword0 byte1 low nibble holds the 4 per-subcell collision bits).
Dynamic layers write other bits of the same dword via the
+0x68 setter FUN_00426290 (CGRP door groups, masks); the static
bits are the MHDR payload itself. l1_3: 174x174 tiles, l1_2:
168x164 (EXACT both).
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
    offset = (tx * height + ty) * TILE_BYTES
    return payload[offset:offset + TILE_BYTES]


def cell_layer_blocked(grid: tuple[int, int, bytes], cx: int, cy: int,
                       bits: int) -> bool:
    """Native layer-bit test for cell (cx, cy): bit (bits << sub)
    of the tile's first sub-cell dword (FUN_00426234 with caller
    bits 0x100 = static/door-closed layer, 0x1000 = battle-reach
    layer). Out-of-grid cells are blocked."""
    width, height, payload = grid
    if not (0 <= cx < 2 * width and 0 <= cy < 2 * height):
        return True
    tile = tile_at(grid, cx // 2, cy // 2)
    dword0 = struct.unpack_from('<I', tile, 0)[0]
    return bool(dword0 & (bits << ((cy & 1) * 2 + (cx & 1))))


def cell_blocked(grid: tuple[int, int, bytes], cx: int, cy: int) -> bool:
    """Native static collision bit (layer 0x100) for cell (cx, cy)."""
    return cell_layer_blocked(grid, cx, cy, 0x100)


def static_blocked_cells(level: str) -> frozenset:
    """All statically blocked cells of a level (MHDR bits only)."""
    grid = load_grid(level)
    width, height = grid[0] * 2, grid[1] * 2
    return frozenset(
        (x, y) for x in range(width) for y in range(height)
        if cell_blocked(grid, x, y))


def load_cgrp(level: str) -> dict:
    """BLK_CGRP collision groups: {name: [(x, y), ...]} cell coords.

    Grammar (builder FUN_00426490: count, then per group lp-name,
    u32 count, count x (i16 x, i16 y) pairs read via FUN_00401188):
    file u32 = x | y<<16; consumed EXACTLY to block end. Groups are
    the door collision layers (CG_<door> passage cells, ALT_<door>
    building footprint); which state applies which is a runtime
    question (see evidence/passability-static-source-20261215.json).
    """
    base = os.fspath(resolve_host_path('authoritative_zlato2')) + '\\Data'
    data = load_level(Pak(os.path.join(base, 'levels.pak')),
                      'levels\\lvl\\%s.lvl' % level).first('BLK_CGRP').data
    (count,) = struct.unpack_from('<i', data, 0)
    offset = 4
    groups = {}
    for _ in range(count):
        (length,) = struct.unpack_from('<i', data, offset)
        offset += 4
        name = data[offset:offset + length].decode('ascii')
        offset += length
        (n,) = struct.unpack_from('<i', data, offset)
        offset += 4
        cells = []
        for _i in range(n):
            (v,) = struct.unpack_from('<I', data, offset)
            offset += 4
            cells.append((v & 0xFFFF, (v >> 16) & 0xFFFF))
        groups[name] = cells
    if offset != len(data):
        raise ValueError('BLK_CGRP %s not consumed exactly (%d != %d)'
                         % (level, offset, len(data)))
    return groups
