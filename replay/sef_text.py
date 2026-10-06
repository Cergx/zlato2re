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


def strip_comments(text):
    """Non-comment, non-blank lines of a .sef file."""
    out = []
    for line in text.splitlines():
        if _SKIP_LINE.match(line):
            continue
        out.append(line)
    return out


def parse_persons(text):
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


def persons_of(pak, level):
    """Persons for one level, or [] when it has no .sef.

    Reads levels\\<mode>\\<level>\\<level>.sef for single and multiplayer.
    """
    back = chr(92)
    for prefix in ('levels' + back + 'single' + back,
                   'levels' + back + 'multiplayer' + back):
        name = prefix + level + back + level + '.sef'
        if name in pak.by_name:
            return parse_persons(pak.read(name).decode('cp1251', 'replace'))
    return []