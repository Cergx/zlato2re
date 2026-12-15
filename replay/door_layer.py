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

Port model: DoorLayer(level) starts every door closed
(state 0) — a modeling default: the native initial value comes
from the parsed door record (source structure not yet joined to
BLK_DOOR strings), so per-door initial state is an explicit
constructor input, not a silent constant.
"""
from __future__ import annotations

from replay.door_triggers import load_doors
from replay.tile_grid import cell_blocked, load_cgrp, load_grid


class DoorLayer:
    """Static MHDR collision + per-door CG passage blocking."""

    def __init__(self, level: str, initial_open=()):
        self.level = level
        self.grid = load_grid(level)
        self.groups = load_cgrp(level)
        self.doors = {}
        for rec in load_doors(level):
            cg = rec['cg']
            if cg not in self.groups:
                raise ValueError('door %s references missing CGRP %r'
                                 % (rec['door'], cg))
            self.doors[rec['door']] = {
                'cg': frozenset(self.groups[cg]),
                'alt': frozenset(self.groups.get(rec['alt'], ())),
                'open_trigger': rec['open'],
                'close_trigger': rec['close'],
                'state': 1 if rec['door'] in initial_open else 0,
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
