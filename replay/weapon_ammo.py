"""Weapon/ammo family census (.itm WPN_*), headless port.

Scans all 1848 items\\data\\<uid>.itm templates: 172 family members
(42 bows + 3 arrows, 41 throwers + 3 bolts, 31 axes, 24 spears,
22 daggers, 6 stones). The template names the family (weapons and
their ammo share it); per-shot consumption stays live-observed.
"""

import os
import struct

from automation.host_paths import resolve_host_path
from replay.item_catalog import parse_tag4_item_record
from replay.pak_reader import Pak


def load_weapon_templates() -> dict[int, str]:
    """uid -> WPN_* template for the 172 weapon items."""
    base = os.fspath(resolve_host_path('authoritative_zlato2')) + '\\Data'
    pak = Pak(os.path.join(base, 'items.pak'))
    members = [name for name in pak.by_name
               if name.startswith('items\\data\\') and name.endswith('.itm')]
    found = {}
    for member in members:
        uid = int(member.split('\\')[-1].split('.')[0])
        tail = parse_tag4_item_record(pak.read(member))['opaque_tail']
        at = 11 * 4
        if at + 4 > len(tail):
            continue
        (size,) = struct.unpack_from('<I', tail, at)
        blob = tail[at + 4:at + 4 + size]
        if len(blob) == size and blob.startswith(b'WPN_'):
            found[uid] = blob.decode('ascii')
    return found
