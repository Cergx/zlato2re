"""Wear items (herowear.scr), headless port.

The file declares `category weapon` and lists 637 item techs in 131
groups. 88 groups name one of 7 hand slots (onehand_wpn, two_swords,
two_axes_maces, two_spears_staffs, bows, xbows_guns, noweapon_thrw), so
477 techs get a hand slot. The other 160 techs (HLM/ELB/ARM/SHL/QST) sit
in 43 groups WITHOUT a slot argument: no hand slot is authored for them,
which says nothing about their visual resources - wear.pak packages those
layer groups under every weapon profile (evidence/wear-appearance-20261218).
The table is read from the installed scripts.pak at run time; a game
update that rewrites the file is caught by the 637 guard instead of
silently changing the census. The save-side worn loadout join stays
live-blocked.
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
