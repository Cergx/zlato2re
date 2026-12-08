"""Weapon wear slots (herowear.scr), headless port.

88 wear groups map 637 weapon techs to 7 hand slots (onehand_wpn,
two_swords, two_axes_maces, two_spears_staffs, bows, xbows_guns,
noweapon_thrw). Armor/clothing slots are not authored here. The
save-side worn loadout join stays live-blocked.
"""
from __future__ import annotations

import os
import re

from automation.host_paths import resolve_host_path
from replay.pak_reader import Pak


def load_wear_slots() -> dict[str, dict[str, str]]:
    """tech -> {group, slot} for all 637 weapon techs."""
    base = os.fspath(resolve_host_path('authoritative_zlato2')) + '\\Data'
    raw = Pak(os.path.join(base, 'scripts.pak')).read(
        'scripts\\herowear.scr')
    text = raw.decode('cp866', 'replace')
    found = {}
    current = (None, None)
    for match in re.finditer(r'(group|item)\s+"([^"]+)"(?:\s+"([^"]+)")?',
                             text):
        kind, first, second = match.groups()
        if kind == 'group':
            current = (first, second)
        else:
            found[first] = {'group': current[0], 'slot': current[1]}
    if len(found) != 637:
        raise ValueError('wear drift: %d techs' % len(found))
    return found
