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


_LABELS_CACHE = {}


def load_person_labels() -> dict[int, str]:
    """{dynamic lit-name id: label}; empty when the sdb table is absent.

    Memoized per archive content key (path, size, mtime) so a changed
    sdb.pak can never be masked by a stale table, and callers get a copy.
    """
    base = os.fspath(resolve_host_path('authoritative_zlato2')) + '\\Data'
    path = os.path.join(base, 'sdb.pak')
    try:
        status = os.stat(path)
        key = (os.path.normcase(path), status.st_size, status.st_mtime_ns)
    except OSError:
        key = None
    if key is not None and key in _LABELS_CACHE:
        return dict(_LABELS_CACHE[key])
    pak = Pak(path)
    try:
        member = pak.read('sdb\\persons\\dynamiclitnames.sdb')
    except KeyError:
        return {}
    labels = dict(walk_sdb_auto(member)[0])
    if key is not None:
        if len(_LABELS_CACHE) >= 4:
            _LABELS_CACHE.clear()
        _LABELS_CACHE[key] = labels
    return dict(labels)
