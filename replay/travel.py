"""Read-only travel graph: per-level exits to WD_LoadArea targets.

Built from SEF trigger -> tg_exit script -> WD_LoadArea(level, entry).
Duplicate script basenames across level dirs are distinct exits: the
entry suffix encodes the source level (L10_2_e_L10_1 = entry from
L10_1), and resolution prefers the copy whose entry names the source
level (294/300 exits). The port does not execute native trigger/VM/map
dispatch. `load_destination_scene` supports an explicit PORT_ONLY
resource-level scene switch; it does not consume the entry key, place the
player, or restore actor state.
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


# All tg_exit_GM.scr copies are byte-identical and call RS_GlobalMap()
# with no destination argument: the global map is a mode, not a
# directed exit, so GlobalMapExit carries no target.


def _levels_pak(levels_pak=None):
    if levels_pak is not None:
        return levels_pak
    import sys
    sys.path.insert(0, os.path.join(os.path.dirname(
        os.path.abspath(__file__)), '..', 'replay'))
    from pak_reader import Pak
    base = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))
    return Pak(os.path.join(base, 'levels.pak'))


_LOADAREA_RE = re.compile(r'WD_LoadArea\(\s*"([^"]+)"\s*,\s*"([^"]+)"')


def _resolve_copy(pak, cands, same_level, level):
    """Pick the script copy whose entry names the source level.

    Same-basename copies in different level dirs are different exits:
    the entry suffix encodes the source (L10_2_e_L10_1 = entry from
    L10_1). 294/300 exits resolve this way; the rest (GM/a entries)
    fall back to the same-dir copy, then any copy.
    """
    for key in same_level or cands:
        body = pak.read(key).decode('cp1251', 'replace')
        match = _LOADAREA_RE.search(body)
        if match and level.lower() in match.group(2).lower():
            return key
    if same_level:
        return same_level[0]
    return cands[0] if cands else None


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
            target = _resolve_copy(pak, cands, same, level)
            if target is None:
                continue
            seen.add((level, script))
            body = pak.read(target).decode('cp1251', 'replace')
            match = _LOADAREA_RE.search(body)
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


def load_destination_scene(levels_pak, exit_record, scripts_pak=None,
                           persons_pak=None):
    """Load a graph edge's packaged destination scene, without native effects.

    This is a PORT_ONLY scene switch primitive. It does not execute the
    transition trigger, dispatch ``map <target>``, interpret the opaque entry
    key, or calculate player/actor landing or persistence.
    """
    if not isinstance(exit_record, LevelExit):
        raise TypeError('exit_record must come from the parsed LoadArea graph')
    target = exit_record.target_level.casefold()
    level_key = 'levels\\lvl\\' + target + '.lvl'
    if level_key not in levels_pak.by_name:
        raise KeyError(level_key)
    from scene_render import load_scene
    scene = load_scene(
        levels_pak, target, levels_pak,
        scripts_pak=scripts_pak, persons_pak=persons_pak)
    if scene.lightmap_bytes is None:
        raise ValueError('destination scene %s has no layer.jpg' % target)
    return scene


def transition_resources(levels_pak, source_level):
    """{TDSC resource name} with is_transition in the level's SEF."""
    import sys
    sys.path.insert(0, os.path.join(os.path.dirname(
        os.path.abspath(__file__)), '..', 'replay'))
    from sef_text import parse_persons

    pak = levels_pak
    want = source_level.lower()
    names = set()
    for key in pak.by_name:
        if not key.endswith('.sef'):
            continue
        if key.split(chr(92))[-2].lower() != want:
            continue
        src = pak.read(key).decode('cp1251', 'replace')
        if 'triggers:' not in src:
            continue
        for person in parse_persons(src.split('triggers:')[-1]):
            if person.get('is_transition') and person.get('resource'):
                names.add(person['resource'])
    return names


def exit_positions(levels_pak, source_level):
    """{script_name: (x, y)} trigger positions for one level.

    Joins SEF transition records (resource -> script_name) with the
    level's BLK_TDSC descriptors (resource name -> stored x/y).
    Coordinates are as stored (pixel space per the TDSC contract);
    projection is not claimed.
    """
    import sys
    sys.path.insert(0, os.path.join(os.path.dirname(
        os.path.abspath(__file__)), '..', 'replay'))
    from lvl_reader import LvlError, load_level
    from sef_text import parse_persons
    from tdsc_reader import read_tdsc

    pak = levels_pak
    want = source_level.lower()
    positions = {}
    for key in pak.by_name:
        if not key.endswith('.sef'):
            continue
        level = key.split(chr(92))[-2]
        if level.lower() != want:
            continue
        src = pak.read(key).decode('cp1251', 'replace')
        if 'triggers:' not in src:
            continue
        resource_to_script = {}
        for person in parse_persons(src.split('triggers:')[-1]):
            if person.get('is_transition') and person.get('resource'):
                resource_to_script[person['resource']] = person.get(
                    'script_name')
        if not resource_to_script:
            continue
        lvl_key = 'levels\\lvl\\' + level + '.lvl'
        try:
            records = read_tdsc(load_level(pak, lvl_key))
        except (LvlError, KeyError):
            continue
        for _p1, _p2, x, y, _num, name in records:
            script = resource_to_script.get(name)
            if script is not None:
                positions[script] = (x, y)
    return positions
