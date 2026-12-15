"""Read-only travel graph: per-level exits to WD_LoadArea targets.

Built from SEF trigger -> tg_exit script -> WD_LoadArea(level, entry).
Duplicate script basenames across level dirs are distinct exits: the
entry suffix encodes the source level (L10_2_e_L10_1 = entry from
L10_1), and resolution prefers the copy whose entry names the source
level (294/300 exits). The port does not execute native trigger/VM/map
dispatch. The target `.sef` entry record is now resolved to its native named
position/facing input, but no Server occupancy adjustment, client actor spawn,
pixel projection, or actor persistence is simulated.
"""
import os
import hashlib
import re
from collections import defaultdict
from typing import NamedTuple

from automation.host_paths import resolve_host_path


class LevelExit(NamedTuple):
    source_level: str
    script_name: str
    target_level: str
    entry: str


class EntryPoint(NamedTuple):
    name: str
    x: int
    y: int
    direction: int


class GlobalMapExit(NamedTuple):
    source_level: str
    script_name: str


# Sub-areas whose geometry/pack parent is not derivable by rsplit('_'):
# l41 has no own .lvl; its SEF transition resources RL_31_T0_GM /
# RL_31_T3_exit are BLK_TDSC records of rl_31.lvl with masks under
# pack/rl_31 (verified against the packaged members).
# General class (2026-12-14 census): every level with neither its own
# .lvl nor an rsplit-parent .lvl declares its pack in its SEF header
# (`pack: "X"`) and every SEF trigger name carries the X_ prefix; the
# pack .lvl exists for all of them. These bindings replace a KeyError
# (no checkpoint identity existed for these levels before). Levels
# RESOLVED 2026-12-14 (pack-vs-rsplit census): for levels whose
# rsplit parent DOES have a .lvl the SEF pack still wins — all 128
# SEF transition resources of lvl-less levels live in the pack .lvl
# BLK_TDSC and none in the rsplit parent .lvl. geometry_parent_level
# therefore resolves the SEF pack header dynamically when a pak is
# supplied (dict above short-circuits), falling back to rsplit only
# when no pak/SEF is available. This rebinds checkpoint identities
# for the 83 underscored interiors (previously bound to rsplit
# geometry that contains none of their triggers).
SUBLEVEL_GEOMETRY_PARENTS = {
    'l41': 'rl_31',
    'l53': 'l94',
    'l100': 'rl_15', 'l101': 'rl_8', 'l102': 'rl_13', 'l103': 'rl_4',
    'l105': 'rl_9', 'l106': 'rl_61', 'l24': 'rl_29', 'l25_1': 'l43_1',
    'l26': 'rl_6', 'l29_1': 'rl_30', 'l31_2': 'l78',
    'l32_1_1': 'tl17', 'l32_1_2': 'tl4', 'l32_1_3': 'tl16',
    'l32_1_4': 'tl4', 'l33_2': 'tl7', 'l36_1_1': 'tl17',
    'l36_1_2': 'tl20', 'l40_2': 'l99_2', 'l43_2': 'l99_2',
    'l48': 'rl_20', 'l49': 'rl_32', 'l52_2': 'l99_2', 'l54': 'rl_10',
    'l65': 'rl_42', 'l65_1': 'rl_62', 'l68': 'rl_7', 'l75': 'rl_23',
    'l83': 'rl_26', 'l91_1_1': 'tl4', 'l96': 'l43_1', 'l97': 'rl_31',
    'l99_1': 'rl_35',
}


def _sef_pack_level(levels_pak, level_name):
    """The SEF header `pack:` value for one level, or None."""
    import re
    wanted = ('levels\\single\\%s\\%s.sef'
              % (level_name, level_name)).casefold()
    for key in levels_pak.by_name:
        if key.casefold() == wanted:
            try:
                src = levels_pak.read(key).decode('cp1251', 'replace')
            except Exception:
                # A source fault here must surface at the caller's own
                # SEF read (wrapped/refused there), not abort geometry
                # resolution; degrade to the rsplit fallback.
                return None
            match = re.search(r'pack:\s*"([^"]+)"', src)
            return match.group(1).casefold() if match else None
    return None


def geometry_parent_level(level_name, levels_pak=None):
    """Consumed geometry .lvl stem for a level without its own .lvl.

    Order: explicit dict override, own .lvl (identity), SEF pack
    header (native-consumed geometry, TDSC-verified), rsplit parent
    fallback for pak-less callers.
    """
    name = str(level_name).casefold()
    parent = SUBLEVEL_GEOMETRY_PARENTS.get(name)
    if parent is not None:
        return parent
    if levels_pak is not None:
        if ('levels\\lvl\\' + name + '.lvl') in levels_pak.by_name:
            return name
        pack = _sef_pack_level(levels_pak, name)
        if pack and ('levels\\lvl\\' + pack + '.lvl') in levels_pak.by_name:
            return pack
    return name.rsplit('_', 1)[0]


# All tg_exit_GM.scr copies are byte-identical and call RS_GlobalMap()
# with no destination argument: the global map is a mode, not a
# directed exit, so GlobalMapExit carries no target.


def _levels_pak(levels_pak=None):
    if levels_pak is not None:
        return levels_pak
    import sys
    sys.path.insert(0, os.path.join(os.path.dirname(
        os.path.abspath(__file__)), '..', 'replay'))
    from pak_reader import shared_pak
    base = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))
    return shared_pak(os.path.join(base, 'levels.pak'))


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


_EXITS_CACHE = {}


def load_exits(levels_pak=None):
    """Memoized exits scan: the full levels-pak .sef sweep otherwise
    repeats on every journey panel prepare."""
    pak = _levels_pak(levels_pak)
    key = id(pak)
    cached = _EXITS_CACHE.get(key)
    if cached is not None and cached[0] is pak:
        return cached[1]
    result = _load_exits_uncached(pak)
    if len(_EXITS_CACHE) >= 4:
        _EXITS_CACHE.clear()
    _EXITS_CACHE[key] = (pak, result)
    return result


def _load_exits_uncached(pak):
    """Return (loadarea_exits, globalmap_exits) over the levels pak."""
    import sys
    sys.path.insert(0, os.path.join(os.path.dirname(
        os.path.abspath(__file__)), '..', 'replay'))
    from sef_text import parse_persons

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
            # The SEF's own packaged scripts directory is the exact source of
            # its trigger script; only fall back to the entry-suffix heuristic
            # when that directory has no such copy. The heuristic alone could
            # pick a same-level copy from ANOTHER tree (e.g. multiplayer
            # l10_1 for single l10_1_6, whose entry also contains "l10_1").
            own = (key.rsplit(chr(92), 1)[0] + chr(92) + 'scripts' + chr(92)
                   + script.lower())
            target = own if own in pak.by_name else _resolve_copy(
                pak, cands, same, level)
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


def _entry_in_sef(data, name):
    import sys
    sys.path.insert(0, os.path.join(os.path.dirname(
        os.path.abspath(__file__)), '..', 'replay'))
    from script_parser import Lexer, PointsEntrance, parse_points_entrance
    lexer = Lexer(data)
    while True:
        token = lexer.token()
        if not token:
            return None
        if token == b'points_entrance:':
            entrances = PointsEntrance()
            parse_points_entrance(lexer, entrances)
            return next((
                EntryPoint(record.name, record.x, record.y, record.direction)
                for record in entrances.records
                if record.name == name
            ), None)


def entry_point(levels_pak, level, name):
    """Resolve one exact named points_entrance record for a level.

    The single-player SEF is authoritative; levels whose entrance records
    live only in the multiplayer SEF (rl_24, rl_40, l41, l14_1) fall back
    to that packaged copy.
    """
    target = level.casefold()
    sep = chr(92)
    for tree in ('single', 'multiplayer'):
        wanted = sep.join(('levels', tree, target,
                           target + '.sef')).casefold()
        sef_key = next((key for key in levels_pak.by_name
                        if key.casefold() == wanted), None)
        if sef_key is None:
            continue
        found = _entry_in_sef(levels_pak.read(sef_key), name)
        if found is not None:
            return found
    return None


def destination_entry_point(levels_pak, exit_record):
    """Resolve the exact named points_entrance record for one load-area edge.

    This is the packaged Server spawn input (cell pair + direction enum), not
    a screen coordinate or a simulated actor placement. The viewer currently
    uses the single-player `.sef` resource paired with its `.lvl` scene.
    """
    if not isinstance(exit_record, LevelExit):
        raise TypeError('exit_record must come from the parsed LoadArea graph')
    return entry_point(levels_pak, exit_record.target_level, exit_record.entry)


def load_destination_scene(levels_pak, exit_record, scripts_pak=None,
                           persons_pak=None):
    """Load the packaged destination scene and resolve its named spawn input.

    This is still a PORT_ONLY scene switch. It does not execute the native
    Server's mode-dependent nearby-cell adjustment or create/reposition the
    per-client actor.
    """
    if not isinstance(exit_record, LevelExit):
        raise TypeError('exit_record must come from the parsed LoadArea graph')
    target = exit_record.target_level.casefold()
    level_key = chr(92).join(('levels', 'lvl', target + '.lvl'))
    if level_key not in levels_pak.by_name:
        # Sub-area without its own .lvl member: scene_render.load_scene
        # binds the parent geometry; refuse only when neither exists.
        parent_key = chr(92).join(
            ('levels', 'lvl', geometry_parent_level(target, levels_pak) + '.lvl'))
        if parent_key not in levels_pak.by_name:
            raise KeyError(level_key)
    from scene_render import load_scene
    scene = load_scene(
        levels_pak, target, levels_pak,
        scripts_pak=scripts_pak, persons_pak=persons_pak)
    if scene.lightmap_bytes is None:
        raise ValueError('destination scene %s has no layer.jpg' % target)
    scene.entry_point = destination_entry_point(levels_pak, exit_record)
    return scene


def exit_source_goal(levels_pak, source_level, script_name):
    """Derive the one bounded source goal for an outgoing transition script.

    Uses the existing SEF transition resource -> BLK_TDSC stored position join
    and the level's BLK_MPSZ map size. The TDSC position is a stored source
    coordinate; this function does not claim a native trigger extent or
    activation radius. The goal cell uses the engine's 12x9 cell rounding and
    is clamped to the decoded frame, exactly once, rather than a nearest-cell
    fallback search.
    """
    import math
    import struct
    from lvl_reader import load_level

    positions = exit_positions(levels_pak, source_level)
    if script_name not in positions:
        raise KeyError('no packaged TDSC position for %s in %s'
                       % (script_name, source_level))
    x, y = positions[script_name]
    level_key = 'levels\\lvl\\' + source_level.casefold() + '.lvl'
    if level_key not in levels_pak.by_name:
        level_key = ('levels\\lvl\\'
                     + geometry_parent_level(source_level, levels_pak) + '.lvl')
    level = load_level(levels_pak, level_key)
    size = level.first('BLK_MPSZ')
    if size is None or len(size.data) < 8:
        raise ValueError('BLK_MPSZ missing or too short')
    width, height = struct.unpack_from('<2I', size.data, 0)
    cx = int(math.floor(x / 12.0 + 0.5))
    cy = int(math.floor(y / 9.0 + 0.5))
    cx = max(0, min(cx, max(0, (width - 1) // 12)))
    cy = max(0, min(cy, max(0, (height - 1) // 9)))
    return {'script_name': script_name, 'position': [x, y],
            'cell': [cx, cy], 'map_size': [width, height],
            'coordinate_source': 'SEF transition resource + BLK_TDSC',
            'extent': 'unbound; stored position only, no native radius'}


def native_trigger_domain(levels_pak, source_level, script_name):
    """Static source activation domain for one transition script.

    Joins the exact BLK_TDSC record (the second word is the trigger asset
    index, not the SEF registry ordinal) to its packaged trigger CSX and
    decodes the stored rectangle. Native Client activation
    (Client.dll 0x12039244) accepts a strict interior point and samples the
    mask at (point - rectangle origin); the point is a mouse-derived map
    pixel from 0x120c86b8 -> 0x1202eaf4, not a Player anchor or footprint.
    This function returns geometry and mask counts only; it makes no claim
    that a Player movement endpoint exists inside the domain.
    """
    from lvl_reader import load_level
    from tdsc_reader import read_tdsc
    from csx import decode

    from sef_text import parse_persons
    want = source_level.casefold()
    sep = chr(92)
    resources = set()
    # Single-player SEF is authoritative (mirrors entry_point): the
    # multiplayer tree carries its own transition resources for the
    # same scripts (l14_3 tg_exit_L14_1: single L14_3_T10_perehod vs
    # multiplayer L14_3_T3_perehod, the latter with no TDSC record in
    # the single-player level). Fall back to multiplayer only when
    # the single tree yields no resource for this script.
    for tree in ('single', 'multiplayer'):
        for key in levels_pak.by_name:
            parts = key.split(sep)
            if (not key.endswith('.sef') or len(parts) < 3
                    or parts[-3].casefold() != tree
                    or parts[-2].casefold() != want):
                continue
            src = levels_pak.read(key).decode('cp1251', 'replace')
            if 'triggers:' not in src:
                continue
            for person in parse_persons(src.split('triggers:')[-1]):
                if (person.get('is_transition') and person.get('script_name') == script_name
                        and person.get('resource')):
                    resources.add(person['resource'])
        if resources:
            break
    if not resources:
        raise KeyError('expected one transition resource for %s in %s, found %d'
                       % (script_name, source_level, len(resources)))
    level_key = 'levels\\lvl\\' + source_level.casefold() + '.lvl'
    if level_key not in levels_pak.by_name:
        level_key = ('levels\\lvl\\'
                     + geometry_parent_level(source_level, levels_pak) + '.lvl')
    level = load_level(levels_pak, level_key)
    # A resource is usable only with exactly one BLK_TDSC record (the
    # domain geometry comes from that record). Resources with zero or
    # several records cannot name a domain; when exactly one resource
    # is usable it is unambiguous even if sibling resources exist
    # (l6_1 tg_exit_L6_1_2: L6_1_T4_enter_3 has one record while the
    # sibling __NOT_DEFINED__ resource has two).
    all_records = [rec for rec in read_tdsc(level) if rec[5] in resources]
    counts = {}
    for rec in all_records:
        counts[rec[5]] = counts.get(rec[5], 0) + 1
    usable = [name for name, c in counts.items() if c == 1]
    if len(usable) != 1:
        raise KeyError('expected one unambiguous transition resource for %s in %s, found %d usable of %d resources (record counts %s)'
                       % (script_name, source_level, len(usable),
                          len(resources), counts))
    resource_name = usable[0]
    records = [rec for rec in all_records if rec[5] == resource_name]
    _param1, asset_index, left, top, _number, _name = records[0]
    return _tdsc_trigger_domain(levels_pak, source_level, script_name,
                                asset_index, left, top)


def door_trigger_domain(levels_pak, source_level, trigger_name):
    """Active domain for a BLK_DOOR door trigger named in BLK_TDSC.

    Door triggers are not SEF transitions: the TDSC record is found
    by its bare name (exactly one required), then the same packaged
    trigger mask decode as transition domains applies.
    """
    from lvl_reader import load_level
    from tdsc_reader import read_tdsc
    level_key = 'levels\\lvl\\' + source_level.casefold() + '.lvl'
    if level_key not in levels_pak.by_name:
        level_key = ('levels\\lvl\\'
                     + geometry_parent_level(source_level, levels_pak)
                     + '.lvl')
    level = load_level(levels_pak, level_key)
    records = [rec for rec in read_tdsc(level) if rec[5] == trigger_name]
    if len(records) != 1:
        raise KeyError(
            'expected one TDSC record for door trigger %s in %s, found %d'
            % (trigger_name, source_level, len(records)))
    _param1, asset_index, left, top, _number, _name = records[0]
    return _tdsc_trigger_domain(levels_pak, source_level, trigger_name,
                                asset_index, left, top)


def _tdsc_trigger_domain(levels_pak, source_level, script_name,
                         asset_index, left, top):
    from csx import decode
    pack_level = source_level.casefold()
    if ('levels\\pack\\%s\\bitmaps\\triggers\\trigger_%d.csx'
            % (pack_level, asset_index)) not in levels_pak.by_name:
        pack_level = geometry_parent_level(source_level, levels_pak)
    resource = ('levels\\pack\\%s\\bitmaps\\triggers\\trigger_%d.csx'
                % (pack_level, asset_index))
    mask = decode(levels_pak.read(resource))
    fill_index = next((i for i, color in enumerate(mask.palette)
                       if color == mask.fill), None)
    # Exact fill colour may be absent from the palette (6 packaged trigger
    # masks: fill (255,0,255,0) vs palette[0] (253,1,254,0), palette[0]
    # unused by pixels). csx.decode already marks every fill pixel -1, so
    # with fill_index=None the inactive test below reduces to index < 0,
    # which is exactly the fill set; verified identical active sets hold
    # for all six corpus masks (index 0 has zero pixels in each).
    active = []
    for dy in range(mask.height):
        for dx in range(mask.width):
            index = mask.pixels[dy * mask.width + dx]
            # Native activation 0x12039244 uses strict interior tests:
            # left < x < left+width and top < y < top+height, so the first
            # and last coordinate on BOTH axes cannot satisfy the caller's
            # point test. A skipped pixel is inactive; a palette pixel equal
            # to the fill/key index is inactive; every other palette index is
            # active. PORT_ONLY: c2 is inferred from the fill/palette match.
            if not (0 < dx < mask.width and 0 < dy < mask.height):
                continue
            if index < 0 or index == fill_index:
                continue
            active.append((left + dx, top + dy))
    if not active:
        raise ValueError('mask has no strict-interior active pixels')
    return {'script_name': script_name, 'asset_index': asset_index,
            'stored_origin': [left, top],
            'rectangle': [left, top, mask.width, mask.height],
            'resource': resource, 'mask_size': [mask.width, mask.height],
            'fill_index': fill_index, 'active_pixels': len(active),
            'active_points': active,
            'active_bbox': [min(p[0] for p in active), min(p[1] for p in active),
                            max(p[0] for p in active), max(p[1] for p in active)],
            'representative_point': list(active[0]),
            'point_space': 'client-map-pixel',
            'boundary': 'strict rectangle interior AND mask index != fill index'}


EXACT_T38_EDGE = ('l3_1', 'tg_exit_l3_2.scr', 'l3_2', 'L3_2_e_L3_1')
EXACT_T38_TRIGGER_SHA = (
    '1f8f2af1e29313b5e41ab0993b7c9ba499d0fc9e0a876f1dcab5aa997a9ab235')


def exact_t38_handoff(levels_pak, edge, scripts_pak=None, persons_pak=None):
    """Validate and stage the one source-backed PORT_ONLY L3_1 -> L3_2 edge.

    No scene, actor or session state is mutated by this function. Callers must
    install the returned scene/player only after every predicate succeeds.
    Native mouse/player activation and landing parity are NOT claimed.
    """
    if not isinstance(edge, LevelExit):
        raise TypeError('edge must come from the parsed LoadArea graph')
    actual = (edge.source_level.casefold(), edge.script_name.casefold(),
              edge.target_level.casefold(), edge.entry)
    if actual != EXACT_T38_EDGE:
        raise ValueError('unsupported edge: %r' % (actual,))
    domain = native_trigger_domain(levels_pak, 'l3_1', 'tg_exit_L3_2.scr')
    if (domain['asset_index'] != 38
            or domain['active_pixels'] <= 0
            or hashlib.sha256(levels_pak.read(domain['resource'])).hexdigest()
            != EXACT_T38_TRIGGER_SHA):
        raise ValueError('stale T38 trigger domain')
    point = tuple(domain['representative_point'])
    if (point not in domain['active_points']
            or not (domain['rectangle'][0] < point[0]
                    < domain['rectangle'][0] + domain['rectangle'][2])
            or not (domain['rectangle'][1] < point[1]
                    < domain['rectangle'][1] + domain['rectangle'][3])):
        raise ValueError('source point is not a strict-interior active pixel')
    scene = load_destination_scene(
        levels_pak, edge, scripts_pak=scripts_pak, persons_pak=persons_pak)
    entry = scene.entry_point
    if (entry is None or entry.name != 'L3_2_e_L3_1'
            or (entry.x, entry.y, entry.direction) != (24, 154, 7)):
        raise ValueError('destination entry is unavailable or unexpected')
    from scene_render import PERSON_UNIT, Player
    player = Player(scene, entry.x * PERSON_UNIT[0] + PERSON_UNIT[0] // 2,
                    entry.y * PERSON_UNIT[1] + PERSON_UNIT[1] // 2,
                    native=True)
    if player.blocked(player.x, player.y):
        raise ValueError('destination entry is blocked for the supported actor')
    return {'scene': scene, 'player': player, 'domain': domain,
            'source_point': list(point), 'entry': {
                'name': entry.name, 'x': entry.x, 'y': entry.y,
                'direction': entry.direction},
            'actor_position': [player.x, player.y]}


EXACT_L32_L31_EDGE = (
    'l3_2', 'tg_exit_l3_1.scr', 'l3_1', 'L3_1_e_L3_2')


def exact_l32_l31_handoff(levels_pak, edge, scripts_pak=None,
                          persons_pak=None):
    """Validate/stage the packaged L3_2 -> L3_1 exit without mutation."""
    if not isinstance(edge, LevelExit):
        raise TypeError('edge must come from the parsed LoadArea graph')
    actual = (edge.source_level.casefold(), edge.script_name.casefold(),
              edge.target_level.casefold(), edge.entry)
    if actual != EXACT_L32_L31_EDGE:
        raise ValueError('unsupported edge: %r' % (actual,))
    domain = native_trigger_domain(levels_pak, 'l3_2', 'tg_exit_L3_1.scr')
    if domain['asset_index'] != 19 or domain['active_pixels'] <= 0:
        raise ValueError('stale L3_2 exit trigger domain')
    point = tuple(domain['representative_point'])
    rect = domain['rectangle']
    if (point not in domain['active_points']
            or not (rect[0] < point[0] < rect[0] + rect[2])
            or not (rect[1] < point[1] < rect[1] + rect[3])):
        raise ValueError('source point is not a strict-interior active pixel')
    scene = load_destination_scene(
        levels_pak, edge, scripts_pak=scripts_pak, persons_pak=persons_pak)
    entry = scene.entry_point
    if (entry is None or entry.name != 'L3_1_e_L3_2'
            or (entry.x, entry.y, entry.direction) != (194, 64, 3)):
        raise ValueError('destination entry is unavailable or unexpected')
    from scene_render import PERSON_UNIT, Player
    player = Player(scene, entry.x * PERSON_UNIT[0] + PERSON_UNIT[0] // 2,
                    entry.y * PERSON_UNIT[1] + PERSON_UNIT[1] // 2,
                    native=True)
    if player.blocked(player.x, player.y):
        raise ValueError('destination entry is blocked for the supported actor')
    level_key = 'levels\\lvl\\l3_1.lvl'
    reads = {
        domain['resource']: hashlib.sha256(
            levels_pak.read(domain['resource'])).hexdigest(),
        level_key: hashlib.sha256(levels_pak.read(level_key)).hexdigest(),
    }
    return {'scene': scene, 'player': player, 'domain': domain,
            'source_point': list(point), 'entry': {
                'name': entry.name, 'x': entry.x, 'y': entry.y,
                'direction': entry.direction},
            'actor_position': [player.x, player.y], 'reads': reads}


EXACT_L31_L33_EDGE = ('l3_1', 'tg_exit_l3_3.scr', 'l3_3', 'L3_3_e_L3_1')


def exact_l31_l33_handoff(levels_pak, edge, scripts_pak=None,
                          persons_pak=None):
    """Validate/stage the packaged L3_1 -> L3_3 exit without mutation."""
    actual = (edge.source_level.casefold(), edge.script_name.casefold(),
              edge.target_level.casefold(), edge.entry)
    if actual != EXACT_L31_L33_EDGE:
        raise ValueError('unsupported edge: %r' % (actual,))
    domain = native_trigger_domain(levels_pak, 'l3_1', 'tg_exit_L3_3.scr')
    if domain['asset_index'] != 33 or domain['active_pixels'] <= 0:
        raise ValueError('stale L3_1 exit trigger domain')
    point = tuple(domain['representative_point'])
    rect = domain['rectangle']
    if (point not in domain['active_points']
            or not (rect[0] < point[0] < rect[0] + rect[2])
            or not (rect[1] < point[1] < rect[1] + rect[3])):
        raise ValueError('source point is not a strict-interior active pixel')
    scene = load_destination_scene(
        levels_pak, edge, scripts_pak=scripts_pak, persons_pak=persons_pak)
    entry = scene.entry_point
    if (entry is None or entry.name != 'L3_3_e_L3_1'
            or (entry.x, entry.y, entry.direction) != (157, 38, 5)):
        raise ValueError('destination entry is unavailable or unexpected')
    from scene_render import PERSON_UNIT, Player
    player = Player(scene, entry.x * PERSON_UNIT[0] + PERSON_UNIT[0] // 2,
                    entry.y * PERSON_UNIT[1] + PERSON_UNIT[1] // 2,
                    native=True)
    if player.blocked(player.x, player.y):
        raise ValueError('destination entry is blocked for the supported actor')
    level_key = 'levels\\lvl\\l3_3.lvl'
    reads = {
        domain['resource']: hashlib.sha256(
            levels_pak.read(domain['resource'])).hexdigest(),
        level_key: hashlib.sha256(levels_pak.read(level_key)).hexdigest(),
    }
    return {'scene': scene, 'player': player, 'domain': domain,
            'source_point': list(point), 'entry': {
                'name': entry.name, 'x': entry.x, 'y': entry.y,
                'direction': entry.direction},
            'actor_position': [player.x, player.y], 'reads': reads}


def active_trigger_anchors(levels_pak, source_level, script_name, point,
                          origin, step, width, height, radius=40,
                          step_y=None):
    """Player-lattice anchors that are also active strict-interior mask pixels.

    Shared headless rule for the exact cave-return edge: generate anchors on
    the live Player's step lattice around the representative point, keep only
    anchors inside the scene and present in the authored mask, and rank them by
    Manhattan distance. It reads geometry only; no route or handoff is made.
    """
    domain = native_trigger_domain(levels_pak, source_level, script_name)
    point = [int(point[0]), int(point[1])]
    origin = [int(origin[0]), int(origin[1])]
    step = int(step)
    step_y = step if step_y is None else int(step_y)
    if step < 1 or step_y < 1:
        raise ValueError('player step must be positive')
    base_x = point[0] - ((point[0] - origin[0] % step) % step)
    base_y = point[1] - ((point[1] - origin[1] % step_y) % step_y)
    active = {tuple(item) for item in domain['active_points']}
    candidates = []
    for dx in range(-radius, radius + 1):
        for dy in range(-radius, radius + 1):
            cx = base_x + dx * step
            cy = base_y + dy * step_y
            if cx < 0 or cy < 0 or cx >= width or cy >= height:
                continue
            if (cx, cy) in active:
                candidates.append((abs(cx - point[0]) + abs(cy - point[1]),
                                   cx, cy))
    candidates.sort()
    return {'anchors': [(cx, cy) for _distance, cx, cy in candidates],
            'domain': domain, 'point': point, 'origin': origin,
            'base': [base_x, base_y], 'candidate_count': len(candidates)}


def native_trigger_point(levels_pak, source_level, script_name, x, y):
    """One point in the PORT_ONLY strict-interior trigger mask policy."""
    domain = native_trigger_domain(levels_pak, source_level, script_name)
    left, top, width, height = domain['rectangle']
    dx, dy = int(x) - left, int(y) - top
    if dx <= 0 or dx >= width or dy <= 0 or dy >= height:
        boundary = (dx in (0, width) or dy in (0, height))
        return {'status': 'boundary' if boundary else 'outside',
                'script_name': script_name, 'point': [int(x), int(y)],
                'local': [dx, dy], 'domain': domain}
    from csx import decode
    mask = decode(levels_pak.read(domain['resource']))
    index = mask.pixels[dy * mask.width + dx]
    active = index >= 0 and index != domain['fill_index']
    return {'status': 'hit' if active else 'transparent',
            'script_name': script_name, 'point': [int(x), int(y)],
            'local': [dx, dy], 'pixel_index': index, 'domain': domain}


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
        if lvl_key not in pak.by_name:
            lvl_key = ('levels\\lvl\\' + geometry_parent_level(level, pak)
                       + '.lvl')
        try:
            records = read_tdsc(load_level(pak, lvl_key))
        except (LvlError, KeyError):
            continue
        for _p1, _p2, x, y, _num, name in records:
            script = resource_to_script.get(name)
            if script is not None:
                positions[script] = (x, y)
    return positions
