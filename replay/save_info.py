"""GoldenLand BT_INFO save header, headless port.

Layout (10 x i32 after [len][namelen][name]), dual-grounded on live
journal dates plus four scratch saves:
[0] mid-combat flag (town 0 / combat 1, 4/4 incl. slot10/11 scratch),
[1..3] current (YEAR, MONTH, DAY): slot0 (1124,5,11) matches its journal
entry 11.05.1124 exactly; slot1 (1125,9,11) is past its latest quest
(21.08.1125), [4] open (0-6, same-date saves agree; weekday refuted in
three calendars; weather/days-since-rest/active-quests survive),
[5..6] save (HOUR, MIN): captions "06:52"/"21:05" match BT[5..6] exactly,
[7..8] open small counters (17-54 / 240-500; not sha/crc32),
[9] per-hero constant (Vertas 20 x4, Cergx 17 x4).

Loads advance the current date: fresh town load+save +0 days, fresh
combat +1, in-game load +13 fixed 2/2 (same- and cross-area).
"""
from __future__ import annotations

import struct


class InfoError(ValueError):
    pass


def parse_bt_info(world: bytes) -> tuple[str, tuple[int, ...]]:
    """(hero_name, ten ints) from decompressed world bytes."""
    tag = world.find(b'BT_INFO ')
    if tag < 0:
        raise InfoError('BT_INFO marker absent')
    namelen = struct.unpack_from('<I', world, tag + 12)[0]
    name = world[tag + 16:tag + 16 + namelen].decode('cp1251')
    off = tag + 16 + namelen
    return name, struct.unpack_from('<10i', world, off)


def is_combat_save(info: tuple[int, ...]) -> bool:
    return info[0] == 1


def current_date(info: tuple[int, ...]) -> tuple[int, int, int]:
    """(year, month, day) of the running game clock."""
    return info[1], info[2], info[3]


def save_time(info: tuple[int, ...]) -> tuple[int, int]:
    """(hour, minute) as shown in the slot caption."""
    return info[5], info[6]
