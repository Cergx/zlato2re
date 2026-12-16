"""Person display labels from the sdb person tables.

The save's placed-actor records carry a dynamic lit-name id
(SavedChildActor.name_id); sdb/persons/dynamiclitnames.sdb maps it to
the person's label. Skirmish actors join to save children through
this label, never through a hardcoded id.
"""
from __future__ import annotations

import os

from automation.host_paths import resolve_host_path
from replay.pak_reader import Pak
from replay.sdb_text import walk_sdb_auto


def load_person_labels() -> dict[int, str]:
    """{dynamic lit-name id: label}; empty when the sdb table is absent."""
    base = os.fspath(resolve_host_path('authoritative_zlato2')) + '\\Data'
    pak = Pak(os.path.join(base, 'sdb.pak'))
    try:
        member = pak.read('sdb\\persons\\dynamiclitnames.sdb')
    except KeyError:
        return {}
    return dict(walk_sdb_auto(member)[0])
