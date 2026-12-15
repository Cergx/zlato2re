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
descriptor field; l1_3 door_mainkelya=1, door_sklad key absent
= 0/closed). Doors ABSENT from SEF have no native door object
at all in a fresh load (live probe 2026-12-16: CG_kelya1-3 bits
== static MHDR bits, setter never applied; CG_sklad live 8/8
closed-applied, CG_mainkelya live 0/2 open-applied clearing
static bits) — modeled as state None (no-op layer), overridable
via initial_open/set_state. An OPEN door's setter-clear also
removes static bits on its CG cells (mainkelya evidence).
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
        # Every SEF-listed door has an object; a missing key
        # means the descriptor default 0 (closed, e.g. sklad).
        out[m.group(1)] = int(hit.group(1)) if hit else 0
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
            if rec['door'] in initial_open:
                state = 1
            elif rec['door'] in sef_opened:
                state = 1 if sef_opened[rec['door']] else 0
            else:
                state = None  # no native door object (SEF-absent)
            self.doors[rec['door']] = {
                'cg': frozenset(self.groups[cg]),
                'alt': frozenset(self.groups.get(rec['alt'], ())),
                'open_trigger': rec['open'],
                'close_trigger': rec['close'],
                'state': state,
            }

    def clone(self) -> 'DoorLayer':
        """Independent mutable state over shared immutable bulk.

        Door records are copied (each door's 'state' is per-scene
        mutable); grid/groups/frozensets are shared. Scene cache
        copies use this so toggling a door in one scene never leaks
        into another scene or a later fresh load.
        """
        out = object.__new__(DoorLayer)
        out.level = self.level
        out.grid = self.grid
        out.groups = self.groups
        out.doors = {name: dict(rec) for name, rec in self.doors.items()}
        return out

    def set_state(self, door: str, state: int) -> None:
        """Native setter polarity: 0 = closed (blocks), else open.
        Materializes an absent (None) door at the given state."""
        self.doors[door]['state'] = 1 if state else 0

    def toggle(self, door: str) -> int:
        """Command-0x14 semantics: flip the stored state
        (absent counts as closed for the flip)."""
        rec = self.doors[door]
        rec['state'] = 0 if rec['state'] else 1
        return rec['state']

    def is_open(self, door: str) -> bool:
        return self.doors[door]['state'] == 1

    def _layer(self, cx, cy, static_blocked):
        # Open-applied setter-clear wins over static bits on the
        # door's CG cells (live mainkelya evidence); absent doors
        # contribute nothing; closed doors add their CG cells.
        for rec in self.doors.values():
            if rec['state'] == 1 and (cx, cy) in rec['cg']:
                return False
        if static_blocked:
            return True
        for rec in self.doors.values():
            if rec['state'] == 0 and (cx, cy) in rec['cg']:
                return True
        return False

    def blocked(self, cx: int, cy: int) -> bool:
        return self._layer(cx, cy, cell_blocked(self.grid, cx, cy))

    def blocked1000(self, cx: int, cy: int) -> bool:
        """Battle-reach layer (bits 0x1000): static MHDR high-nibble
        bits plus closed-door CG cells (the native setter sets
        0x100 and 0x1000 together on close, clears both on open)."""
        return self._layer(cx, cy,
                           cell_layer_blocked(self.grid, cx, cy, 0x1000))
