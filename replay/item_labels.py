"""Item label join (uid -> tech/lit), headless port.

Source: sdb.pak `sdb\\items\\{tech_names,lit_names}.sdb` via
walk_sdb_auto. Both tables carry 1848 uid-aligned entries.
"""
from __future__ import annotations

import os

from automation.host_paths import resolve_host_path
from replay.pak_reader import Pak
from replay.sdb_text import walk_sdb_auto


def load_item_labels() -> dict[int, dict[str, str]]:
    """Join tech + lit item names by uid."""
    base = os.fspath(resolve_host_path('authoritative_zlato2')) + '\\Data'
    pak = Pak(os.path.join(base, 'sdb.pak'))
    tech = {uid: name for uid, name in
            walk_sdb_auto(pak.read('sdb\\items\\tech_names.sdb'))[0]}
    lit = {uid: name for uid, name in
           walk_sdb_auto(pak.read('sdb\\items\\lit_names.sdb'))[0]}
    return {uid: {'tech': tech.get(uid), 'lit': lit.get(uid)}
            for uid in set(list(tech) + list(lit))}
