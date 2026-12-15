"""Door collision layer (BLK_DOOR + BLK_CGRP), headless port.

Native mechanism (proven 2026-12-15, evidence/door-collision-api-
20261215.json + this pass's Server trace):

- Server door object: state field +0x24, CG group index +0x368
  (resolved from the door record's CGRP name at init
  FUN_14023fb4 via level slot+0x18).
- Setter FUN_14024228(state): state==0 -> level apply_group_set
  (vtable +0x78) with bits 0x100 AND 0x1000; state!=0 ->
  apply_group_clear (+0x74) with both bits. Bit 0x100 is the
  layer Server ffd4 tests, so state 0 (closed) blocks the CG
  passage cells for pathfinding; nonzero (open) clears them.
- Toggle: command 0x14 handler FUN_1401f48c calls the setter
  with flipped state. Creation reads the initial state from the
  door record (ctor FUN_140242f4 int field -> +0x24) and init
  applies it immediately.

ALT_* (parameter-1 group, +0x36c in the door object) is resolved
at init but not used by the setter; its runtime role is OPEN.

Port model: DoorLayer(level) initializes state from the level
SEF `doors:` section is_opened key when present (native
descriptor field; l1_3 door_mainkelya=1, door_sklad absent=0);
doors absent from SEF default closed (0), overridable via
initial_open. Per-door values for doors without SEF records
(l1_3 kelya1-3) remain a documented default.
"""
from __future__ import annotations

import os
import re
import struct

from automation.host_paths import resolve_host_path
from replay.lvl_reader import load_level
from replay.pak_reader import Pak
from replay.tile_grid import (cell_blocked, cell_layer_blocked, load_cgrp,
                              load_grid)


def _door_records(level: str) -> list[dict]:
    """BLK_DOOR six-string records (no trigger-position join:
    collision needs only names; positions are render_exits' job
    in door_triggers.load_doors)."""
    base = os.fspath(resolve_host_path('authoritative_zlato2')) + '\\Data'
    data = load_level(Pak(os.path.join(base, 'levels.pak')),
                      'levels\\lvl\\%s.lvl' % level).first('BLK_DOOR').data
    (count,) = struct.unpack_from('<I', data, 0)
    offset = 4
    records = []
    for _ in range(count):
        strings = []
        for _ in range(6):
            (length,) = struct.unpack_from('<I', data, offset)
            strings.append(data[offset + 4:offset + 4 + length].decode())
            offset += 4 + length
        records.append({'door': strings[0], 'open': strings[1],
                        'close': strings[2], 'cg': strings[3],
                        'alt': strings[4], 'static': strings[5]})
    return records


def _sef_door_opened(level: str) -> dict:
    """Initial door states from the level .sef `doors:` section.

    SEF door records carry literary_name_open/close, cells_name
    and optionally is_opened (l1_3: door_mainkelya is_opened 1,
    door_sklad has no key = 0). Doors absent from the section
    (l1_3 kelya1-3) fall back to the closed default. Returns
    {door_name: 0/1} for doors whose key is present."""
    base = os.fspath(resolve_host_path('authoritative_zlato2')) + '\\Data'
    pak = Pak(os.path.join(base, 'levels.pak'))
    key = 'levels\\single\\%s\\%s.sef' % (level, level)
    if key not in pak:
        return {}
    text = pak.read(key).decode('cp1251', 'replace')
    start = text.find('doors:')
    if start < 0:
        return {}
    section = text[start:]
    out = {}
    for m in re.finditer(r'name:\s*"([^"]+)"\s*\{([^}]*)\}', section):
        hit = re.search(r'is_opened\s+(\d+)', m.group(2))
        if hit:
            out[m.group(1)] = int(hit.group(1))
    return out


class DoorLayer:
    """Static MHDR collision + per-door CG passage blocking."""

    def __init__(self, level: str, initial_open=()):
        self.level = level
        self.grid = load_grid(level)
        self.groups = load_cgrp(level)
        # Initial state: SEF is_opened when present (native
        # descriptor field), explicit initial_open overrides,
        # else closed (0). See _sef_door_opened.
        sef_opened = _sef_door_opened(level)
        self.doors = {}
        for rec in _door_records(level):
            cg = rec['cg']
            if cg not in self.groups:
                raise ValueError('door %s references missing CGRP %r'
                                 % (rec['door'], cg))
            opened = sef_opened.get(rec['door'], 0)
            self.doors[rec['door']] = {
                'cg': frozenset(self.groups[cg]),
                'alt': frozenset(self.groups.get(rec['alt'], ())),
                'open_trigger': rec['open'],
                'close_trigger': rec['close'],
                'state': 1 if (opened or rec['door'] in initial_open) else 0,
            }

    def set_state(self, door: str, state: int) -> None:
        """Native setter polarity: 0 = closed (blocks), else open."""
        self.doors[door]['state'] = 1 if state else 0

    def toggle(self, door: str) -> int:
        """Command-0x14 semantics: flip the stored state."""
        rec = self.doors[door]
        rec['state'] = 0 if rec['state'] else 1
        return rec['state']

    def is_open(self, door: str) -> bool:
        return bool(self.doors[door]['state'])

    def blocked(self, cx: int, cy: int) -> bool:
        if cell_blocked(self.grid, cx, cy):
            return True
        for rec in self.doors.values():
            if not rec['state'] and (cx, cy) in rec['cg']:
                return True
        return False

    def blocked1000(self, cx: int, cy: int) -> bool:
        """Battle-reach layer (bits 0x1000): static MHDR high-nibble
        bits plus closed-door CG cells (the native setter sets
        0x100 and 0x1000 together on close, clears both on open)."""
        if cell_layer_blocked(self.grid, cx, cy, 0x1000):
            return True
        for rec in self.doors.values():
            if not rec['state'] and (cx, cy) in rec['cg']:
                return True
        return False
