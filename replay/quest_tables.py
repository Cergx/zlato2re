"""Quest journal tables (id -> tech/lit), headless port.

Source: sdb.pak `sdb\\diary\\single_quest_{tech,lit}.sdb` via
walk_sdb_auto (555 aligned entries: tower/tower_1/... stages).
Mechanism (observed on slot0/slot1 BT_DIARY first records): count@3,
quest@27 and stage@28 read quest progress (slot0: 482 road
'Дорога в Марвию', slot1 rec1: 0 tower) and the following fields
name reached stage ids (slot0: 483 road_1). DIARY PART IS
FIRST-RECORD-ONLY (count + quest@27 + stage@28): the multi-record
walk is OPEN (variable-length records, stage-list grammar unknown).
"""
import os

from automation.host_paths import resolve_host_path
from replay.pak_reader import Pak
from replay.sdb_text import walk_sdb_auto


def load_quest_tables() -> dict[int, dict[str, str]]:
    """Join single-quest tech + lit texts by stage id."""
    base = os.fspath(resolve_host_path('authoritative_zlato2')) + '\\Data'
    pak = Pak(os.path.join(base, 'sdb.pak'))
    tech = {sid: name for sid, name in
            walk_sdb_auto(pak.read('sdb\\diary\\single_quest_tech.sdb'))[0]}
    lit = {sid: text for sid, text in
           walk_sdb_auto(pak.read('sdb\\diary\\single_quest_lit.sdb'))[0]}
    return {sid: {'tech': tech.get(sid), 'lit': lit.get(sid)}
            for sid in set(list(tech) + list(lit))}
