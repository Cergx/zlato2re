"""Read-only travel graph: per-level exits to WD_LoadArea targets.

Built from the same SEF trigger -> tg_exit script -> WD_LoadArea(level,
entry) census as tests/test_transfers.py. The port executes no transfer:
this module exposes the static exit graph only (source level, script,
target level, entry). Per-target identity where duplicate script
basenames differ is a census convenience, not a native contract.
"""
import os
import re
from collections import defaultdict
from typing import NamedTuple

from automation.host_paths import resolve_host_path


class LevelExit(NamedTuple):
    source_level: str
    script_name: str
    target_level: str
    entry: str


class GlobalMapExit(NamedTuple):
    source_level: str
    script_name: str


def _levels_pak(levels_pak=None):
    if levels_pak is not None:
        return levels_pak
    import sys
    sys.path.insert(0, os.path.join(os.path.dirname(
        os.path.abspath(__file__)), '..', 'replay'))
    from pak_reader import Pak
    base = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))
    return Pak(os.path.join(base, 'levels.pak'))


def load_exits(levels_pak=None):
    """Return (loadarea_exits, globalmap_exits) over the levels pak."""
    import sys
    sys.path.insert(0, os.path.join(os.path.dirname(
        os.path.abspath(__file__)), '..', 'replay'))
    from sef_text import parse_persons

    pak = _levels_pak(levels_pak)
    low = defaultdict(list)
    for key in pak.by_name:
        if key.endswith('.scr'):
            low[key.split(chr(92))[-1].lower()].append(key)
    loadarea = []
    globalmap = []
    seen = set()
    for key in pak.by_name:
        if not key.endswith('.sef'):
            continue
        level = key.split(chr(92))[-2]
        src = pak.read(key).decode('cp1251', 'replace')
        if 'triggers:' not in src:
            continue
        for person in parse_persons(src.split('triggers:')[-1]):
            if not person.get('is_transition'):
                continue
            script = person.get('script_name')
            if (level, script) in seen:
                continue
            cands = low.get(script.lower(), [])
            same = [c for c in cands if (chr(92) + level + chr(92)) in c]
            target = same[0] if same else (cands[0] if cands else None)
            if target is None:
                continue
            seen.add((level, script))
            body = pak.read(target).decode('cp1251', 'replace')
            match = re.search(r'WD_LoadArea\(\s*"([^"]+)"\s*,\s*"([^"]+)"',
                              body)
            if match:
                loadarea.append(LevelExit(
                    level, script, match.group(1), match.group(2)))
            elif 'RS_GlobalMap' in body:
                globalmap.append(GlobalMapExit(level, script))
    return tuple(loadarea), tuple(globalmap)


def exits_from(source_level, loadarea_exits):
    """Exits leaving one level (case-insensitive; pak keys are lower)."""
    want = source_level.lower()
    return tuple(e for e in loadarea_exits if e.source_level.lower() == want)
