"""Level door/trigger join, headless port.

Parses BLK_DOOR (count + 6 length-prefixed strings per door: name,
open trigger, close trigger, CG/ALT/static refs) and joins the open/
close trigger names to TDSC positions via render_exits. l1_3 holds 5
doors; door_sklad (the warehouse) opens at (3042,928). Positions are
TDSC units (no px->cell projection claimed); the live masks/flags
stay the behavior authority.
"""
from __future__ import annotations

import os
import struct

from automation.host_paths import resolve_host_path
from render_exits import render_exits
from replay.lvl_reader import load_level
from replay.pak_reader import Pak


def load_doors(level: str) -> list[dict]:
    """Door records with joined trigger positions for one level."""
    base = os.fspath(resolve_host_path('authoritative_zlato2')) + '\\Data'
    pak = Pak(os.path.join(base, 'levels.pak'))
    data = load_level(pak, 'levels\\lvl\\%s.lvl' % level).first(
        'BLK_DOOR').data
    (count,) = struct.unpack_from('<I', data, 0)
    offset = 4
    doors = []
    for _ in range(count):
        strings = []
        for _ in range(6):
            (length,) = struct.unpack_from('<I', data, offset)
            strings.append(data[offset + 4:offset + 4 + length].decode())
            offset += 4 + length
        # Field order proven by the EXE BLK_DOOR loader
        # (evidence/native-door-loader-field-order-20260915.json):
        # key, open TDSC, close TDSC, CGRP group, parameter-1
        # group (ALT_*), static name.
        doors.append({'door': strings[0], 'open': strings[1],
                      'close': strings[2], 'cg': strings[3],
                      'alt': strings[4], 'static': strings[5]})
    import tempfile
    out = tempfile.mktemp(suffix='.png')
    try:
        _path, dots, _statics = render_exits(pak, level, out)
    finally:
        try:
            os.unlink(out)
        except OSError:
            pass
    positions = {name: (x, y) for name, x, y, _kind in dots}
    for door in doors:
        door['open_at'] = positions.get(door['open'])
        door['close_at'] = positions.get(door['close'])
    return doors
