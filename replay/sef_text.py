"""Reader for .sef level descriptors - the BINDING that was missing.

*** .sef IS PLAINTEXT, NOT BINARY. *** It is a brace-delimited level descriptor
that begins with a run of '/' and a comment reading "AGE Engine by S...".

It carries, per person: name, position, literary_name, direction, route_type,
radius, delay_min/max, tribe, scr_dialog and scr_inv.

THE BINDING, MEASURED: `literary_name N` is an ORDINAL into the SAME LEVEL's
.sdb table. In levels\\single\\l93_4\\l93_4.sef the three persons declare
literary_name 1, 2 and 3, and l93_4.sdb records [1], [2] and [3] are exactly
Sluga Chernoboga, Sluga Chernoboga and Chernobog - matching the inline // comment
the file itself carries beside each value. That is the missing edge: .sdb holds
the display strings and .sef says which one each person shows.

It also supersedes the RS_AddPerson_2 path as a person source, because it gives
position, direction, tribe, inventory and a dialogue script per person rather
than only resource/x/y/facing/name/type.

Parsing note: this is a structural reader for a brace-delimited text format. It
extracts the key/value pairs and the nested person blocks it needs, and it does
NOT claim to implement the full .sef grammar - directives this reader does not
know are skipped rather than guessed at.
"""
import re

_SKIP_LINE = re.compile(r'^\s*(//|/\*|\*|$)')
_PAIR = re.compile(r'^\s*([A-Za-z_][\w]*):?\s+(.*?)\s*(?://.*)?$')
_NAME = re.compile(r'"([^"]*)"')

# route_types whose persons PATROL at runtime (PROVEN_RUNTIME: the grey
# figure walked in the native game; STAY persons never move). The renderer
# draws movers from tb_go sheets and stayers from tb_stay, matching the
# native state dispatch (tb_stay vs tb_go by STATE, not facing).
MOVER_ROUTES = frozenset(['RANDOM_RADIUS', 'RANDOM', 'MOVED', 'MOVED_FLIP'])

def strip_comments(text):
    """Non-comment, non-blank lines of a .sef file."""
    out = []
    for line in text.splitlines():
        if _SKIP_LINE.match(line):
            continue
        out.append(line)
    return out


_PARSE_PERSONS_CACHE = {}


def parse_persons(text):
    """Memoized parse; copies protect cached records from mutation."""
    import hashlib
    key = hashlib.sha256(text.encode('utf-8', 'replace')).digest()
    cached = _PARSE_PERSONS_CACHE.get(key)
    if cached is not None:
        return [dict(p) for p in cached]
    result = _parse_persons_uncached(text)
    if len(_PARSE_PERSONS_CACHE) >= 1024:
        _PARSE_PERSONS_CACHE.clear()
    _PARSE_PERSONS_CACHE[key] = result
    return [dict(p) for p in result]


def _parse_persons_uncached(text):
    """[(person dict, ...)] from a .sef body.

    A person block is: name: "<resource>" { key value ... }. Keys are read as
    typed where the shape is obvious - integers, quoted strings, and everything
    else left as text - so a consumer does not have to re-parse.
    """
    lines = strip_comments(text)
    persons, i, n = [], 0, len(lines)
    while i < n:
        m = _PAIR.match(lines[i])
        if m and m.group(1) == 'name' and i + 1 < n and '{' in lines[i + 1]:
            resource = (_NAME.search(m.group(2)) or [None, m.group(2)])[1]
            rec, i = {'resource': resource}, i + 2
            while i < n and '}' not in lines[i]:
                km = _PAIR.match(lines[i])
                if km:
                    key, val = km.group(1), km.group(2).strip()
                    vm = _NAME.search(val)
                    val = vm.group(1) if vm else val
                    try:
                        val = int(val)
                    except ValueError:
                        pass
                    rec[key] = val
                i += 1
            persons.append(rec)
        else:
            i += 1
    return persons


_PERSONS_CACHE = {}


def persons_of(pak, level):
    """Persons for one level, or [] when it has no .sef.

    Reads levels\\<mode>\\<level>\\<level>.sef for single and multiplayer.
    """
    from dialogue_entry import _pak_cache_key
    key = (_pak_cache_key(pak), level)
    entry = _PERSONS_CACHE.get(key)
    if entry is not None:
        return [dict(p) for p in entry[1]]
    back = chr(92)
    result = []
    for prefix in ('levels' + back + 'single' + back,
                   'levels' + back + 'multiplayer' + back):
        name = prefix + level + back + level + '.sef'
        if name in pak.by_name:
            result = parse_persons(pak.read(name).decode('cp1251', 'replace'))
            break
    if len(_PERSONS_CACHE) >= 16:
        _PERSONS_CACHE.clear()
    _PERSONS_CACHE[key] = (pak, result)
    return [dict(p) for p in result]

def level_inhabitants(pak, level, sef_name=None):
    """[(resource, position, direction, display_name, scr_dialog, tribe,
    is_mover, scr_inv), ...].

    THE PORT-SHAPED VIEW OF A LEVEL, and the first one built from .sef rather
    than from the RS_AddPerson_2 script calls.

    Each entry joins a .sef person to its OWN sibling .sdb via literary_name,
    so display_name is the string the game shows for that person rather than an
    identifier. position and direction come from the .sef too, which is why
    this is richer than the script path - that one only had resource/x/y/
    facing/name/type.

    *** AN EXIT MARKER CAN CARRY A literary_name. *** l1_3 declares
    L1_3_T11_exit_to_L1_2, which has a literary_name naming the destination but
    NO position, direction or tribe - so filtering on literary_name alone lets
    exit points through. **An inhabitant is identified by having a POSITION**;
    everything else is a trigger or an exit, and is dropped.

    The contract, measured over the whole corpus: every literary_name ordinal
    resolves into the sibling table - 2,658 of 2,658, zero misses.
    """
    from sdb_text import level_strings

    table = dict(level_strings(pak, level, sef_name=sef_name))
    out = []
    for p in persons_of(pak, level):
        pos = p.get('position')
        if isinstance(pos, str):
            bits = pos.split()
            pos = tuple(int(b) for b in bits) if len(bits) == 2 else None
        if pos is None:
            continue                       # exit marker, not an inhabitant
        lit = p.get('literary_name')
        name = table.get(lit) if lit is not None else None
        if not name or not name.strip():
            continue
        out.append((p.get('resource'), pos, p.get('direction'),
                    name.strip(), p.get('scr_dialog'), p.get('tribe'),
                    p.get('route_type') in MOVER_ROUTES, p.get('scr_inv')))
    return out
