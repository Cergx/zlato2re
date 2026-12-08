"""Spell reference join (id -> lit/tech/desc), headless port.

Source: sdb.pak `sdb\\magic\\magic{litnames,technames,description}.sdb`
via walk_sdb_auto (never an inline walk). Tables have unequal lengths
(78/97/79); ids join per-table, missing sides are None.
"""
from __future__ import annotations

import os

from automation.host_paths import resolve_host_path
from replay.pak_reader import Pak
from replay.sdb_text import walk_sdb_auto

_MEMBERS = {
    'lit': 'sdb\\magic\\magiclitnames.sdb',
    'tech': 'sdb\\magic\\magictechnames.sdb',
    'desc': 'sdb\\magic\\magicdescription.sdb',
}


def _table(pak: Pak, member: str) -> dict[int, str]:
    rows = walk_sdb_auto(pak.read(member))
    return {sid: text for sid, text in rows[0]}


def load_spells() -> dict[int, dict[str, str | None]]:
    """Join the three magic tables by spell id."""
    base = os.fspath(resolve_host_path('authoritative_zlato2')) + '\\Data'
    pak = Pak(os.path.join(base, 'sdb.pak'))
    tables = {key: _table(pak, member) for key, member in _MEMBERS.items()}
    overlay = Pak(os.path.join(base, 'sdb.update.3.pak'))
    tables['desc'].update(_table(overlay, _MEMBERS['desc']))
    ids = set(list(tables['lit']) + list(tables['tech'])
              + list(tables['desc']))
    return {sid: {key: tables[key].get(sid) for key in _MEMBERS}
            for sid in ids}
