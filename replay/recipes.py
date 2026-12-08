"""Crafting recipes (RCP_* inputs -> output), headless port.

Recipe .itm tails carry (0,0,price,1,0,0,LEVEL,0,0,0,-1,1x7,
in1,in2,out,0): always 2 inputs + 1 output after the -1 separator
(328/328 uniform; LEVEL 1-5 = required skill level). The school is
the tech prefix (RCP_1_* smithing x284, RCP_2_* alchemy x44).
Grounded: flowers+jaws -> antidote (1393). Skill gates (alchemy
>= 10, legacy lead) and craft chance stay unported (no live UI).
"""
from __future__ import annotations

import os
import struct

from automation.host_paths import resolve_host_path
from replay.item_catalog import parse_tag4_item_record
from replay.item_labels import load_item_labels
from replay.pak_reader import Pak


def load_recipes() -> dict[int, dict]:
    """uid -> {tier, inputs, output} for all 328 RCP_* items."""
    labels = load_item_labels()
    rcp = sorted(uid for uid, entry in labels.items()
                 if (entry.get('tech') or '').startswith('RCP_'))
    base = os.fspath(resolve_host_path('authoritative_zlato2')) + '\\Data'
    pak = Pak(os.path.join(base, 'items.pak'))
    found = {}
    for uid in rcp:
        tail = parse_tag4_item_record(
            pak.read('items\\data\\%d.itm' % uid))['opaque_tail']
        count = len(tail) // 4
        words = struct.unpack_from('<%di' % count, tail[:count * 4])
        if (len(words) != 22 or words[10] != -1 or words[21] != 0
                or words.count(-1) != 1
                or words[7:10] != (0, 0, 0)
                or words[11:18] != (1, 1, 1, 1, 1, 1, 1)):
            raise ValueError('recipe shape drift at uid %d: %r'
                             % (uid, words))
        tech = labels[uid].get('tech') or ''
        found[uid] = {'level': words[6],
                      'school': 'smithing' if tech.startswith('RCP_1_') else 'alchemy',
                      'inputs': (words[18], words[19]),
                      'output': words[20]}
    return found
