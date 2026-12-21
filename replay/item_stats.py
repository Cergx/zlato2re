"""Item template stats (.itm), headless port.

Parses via replay/item_catalog.parse_tag4_item_record (ONE convention),
then applies the legacy lead for the native property block: after the
two paths, weapons carry 11 prefix words + a length-prefixed `WPN_*`
template string, then the remaining dwords; nativeProperties is the
concatenation (prefix + post-template). Offsets (legacy lead
ItemCatalogRuntime.ts, consistent with observed prices/ranges):
price [2], AP cost [5], attack distance [7], hit chance [9],
weight = 4th raw dword (native-grounded), damage min/max pairs at
[18/20/22] (crushing/hacking/pricking). Non-weapons have no template
(the whole tail is nativeProperties).
"""
from __future__ import annotations

import os
import struct

from automation.host_paths import resolve_host_path
from replay.item_catalog import parse_tag4_item_record
from replay.pak_reader import Pak

PREFIX_WORDS = 11


def _native_properties(uid: int, tail: bytes) -> list[int]:
    words = struct.unpack_from(
        '<%di' % (len(tail) // 4), tail[:len(tail) // 4 * 4])
    at = PREFIX_WORDS * 4
    if at + 4 <= len(tail):
        (size,) = struct.unpack_from('<I', tail, at)
        end = at + 4 + size
        blob = tail[at + 4:end] if end <= len(tail) else b''
        if (blob.startswith(b'WPN_') and (len(tail) - end) % 4 == 0
                and all(0x20 <= byte < 0x7F for byte in blob)):
            rest = tail[end:]
            post = struct.unpack_from(
                '<%di' % (len(rest) // 4), rest) if rest else ()
            return list(words[:PREFIX_WORDS]) + list(post)
    return list(words)


def _accessory_template_mods(props):
    """Intrinsic (effect, amount, flags, zero) rows for rings/bracelets.

    Tail layout at words[18]: count, then count rows of four words.
    Verified against slot2_ring_template.json: 236.itm rows
    (24,40,65,0),(27,3,65,0) drive the +3 AP tooltip/bonus while the
    saved instance row is ignored. None outside the exact shape.
    """
    if len(props) < 19:
        return None
    count = props[18]
    if count < 0 or len(props) != 19 + 4 * count:
        return None
    rows = tuple(tuple(props[19 + 4 * i:23 + 4 * i]) for i in range(count))
    if any(row[3] != 0 for row in rows):
        return None
    return rows


def load_item_stats(uid: int) -> dict:
    """Read one items\\data\\<uid>.itm template + decoded stats."""
    base = os.fspath(resolve_host_path('authoritative_zlato2')) + '\\Data'
    raw = Pak(os.path.join(base, 'items.pak')).read(
        'items\\data\\%d.itm' % uid)
    rec = parse_tag4_item_record(raw)
    props = _native_properties(uid, rec['opaque_tail'])

    def at(index: int):
        return props[index] if 0 <= index < len(props) else None

    damage = None
    if rec['unresolved_header'][0] in (15, 17):
        template_mods = _accessory_template_mods(props)
    else:
        template_mods = None
        if len(props) >= 24:
            damage = {'crushing': (at(18), at(19)),
                      'hacking': (at(20), at(21)),
                      'pricking': (at(22), at(23))}
    # Requirement words props[11..17]: [11]=attention (754 gates at 16),
    # [12]=strength (1078 gates between 8 and 20, value 16),
    # [13]=wisdom (799 gates at 16: wis22 activates, con/int22 do not),
    # [14]=constitution (clothing 310 word14=17: dropped at eff con15,
    # worn at eff con22; word14_con.json), [16]=attention too (742
    # word16=10: active at attn13/L8/luck5/dex5, inactive at attn5;
    # not level/luck/dex/skill; word16_attn.json), [17]=dexterity
    # (702 gates exactly at 13). [15]=intellect (802 word15=17 moved
    # bag->worn on slot3: dropped at int9, stays worn at int20;
    # word15_int.json). Evidence: weapon_requirements.json,
    # crit_word13.json, weapon_dex_gate13.json.
    requirements = None
    if damage is not None:
        requirements = {'attention': max(at(11), at(16)),
                        'strength': at(12), 'wisdom': at(13),
                        'constitution': at(14), 'intellect': at(15),
                        'dexterity': at(17)}
    # Class-15 accessory placement word (RE-C643 r2, Iteration2952): the
    # native load-time group gate compares this word against the hero
    # LEVEL (V1 A L18: 76 dropped; V2 A L19: 76 kept; V6 L7 attention 20:
    # 76 still dropped; V7 item 6 at L6: dropped). props[11] is the
    # attention word for other classes - never reused for class 15.
    min_level = at(11) if rec['unresolved_header'][0] == 15 else None
    return {'uid': uid, 'template_id': rec['template_id'],
            'weight_units': rec['weight_units'], 'price': at(2),
            'min_level': min_level,
            # Clothing constitution-gate word (tail[10]); measured at
            # load in tests/fixtures/ac_con_remeasure.json.
            'con_requirement_word': at(10),
            'ap_cost': at(5), 'attack_distance': at(7),
            'hit_chance': at(9), 'damage': damage,
            'dex_requirement': at(17) if damage is not None else None,
            'requirements': requirements,
            'template_mods': template_mods,
            'header': rec['unresolved_header']}
