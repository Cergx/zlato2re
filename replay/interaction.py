"""Archive-derived text candidates and record-backed dialogue helpers.

The l93_4 resource path exposes PORT_ONLY strings selected by a heuristic.
They are not proven speech, speaker assignments, placement joins, or native
VM transitions. The l1_3 Kotar path separately resolves recorded type-12 keys.
"""
import os
import re
import sys

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_ROOT)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from dialogue_render import is_prose, load_dialogue, render_lines
from pak_reader import Pak
from automation.host_paths import resolve_host_path

INFIX = re.compile(r'\.d\d+\.age$')


def stem_of(name):
    """'scripts\\persons\\l0.p358_good_ghost.scr' -> 'l0.p358_good_ghost'.

    splitext, not n[:-4]: the .cs extension is 5 characters (.age).
    """
    return os.path.splitext(name)[0].split('\\')[-1].lower()


def build_index(pak_scripts):
    """stem -> list of dialogue keys, for every .cs in the archive.

    A list, not a single value: 64 stems exist in more than one directory
    (555 .cs files, 481 distinct stems), so keeping only the first silently
    dropped real dialogue - l89_3.p15_zazabornaya_bandit1 appears under both
    scripts\\dialogs\\l89 and scripts\\dialogs\\l1_1.
    """
    idx = {}
    for e in pak_scripts.entries:
        if not e.name.lower().endswith('.cs'):
            continue
        idx.setdefault(INFIX.sub('', stem_of(e.name)), []).append(e.name)
    return idx


def person_dialogues(pak_scripts, person_scr_name, index):
    """Every parsed .cs for a person .scr - a stem may span directories."""
    return [load_dialogue(pak_scripts, k)
            for k in index.get(stem_of(person_scr_name), [])]


def says(pak_scripts, person_scr_name):
    """Lines for a person that pass the is_prose text filter.

    NOT "tag-22 prose". Tag 22 is a generic string-value tag: a corpus
    census found 9721 tag-22 strings, of which 5901 are short identifiers,
    2002 resource ids and thousands are .ogg voice-asset paths, with exactly
    ONE Cyrillic sentence reachable. Tag 23 also carries strings. Two native
    passes treat 22/23 differently (pass1 skips at 0x1403E155, pass2 stores
    at 0x1403E4D3) and NEITHER assigns them speech semantics. is_prose only
    asks whether a string is Cyrillic with three or more letters, so this
    returns names and identifiers too. What the game displays is UNKNOWN.
    """
    out = []
    for r in person_dialogues(pak_scripts, person_scr_name,
                              build_index(pak_scripts)):
        out.extend(t for _, t in render_lines(r) if is_prose(t))
    return out


REACH = 96   # PORT_ONLY heuristic radius; native trigger distance/logic UNKNOWN.


def nearest_placement(scene, x, y, reach=REACH):
    """Return the nearest placement inside the port's heuristic radius.

    This is a PORT_ONLY geometry helper, not a recovered native trigger rule.
    Placement records carry [flag][id][x][y] but no name, and f1 was falsified
    as a dialogue key: it is a dense 0..n index. What placement proximity
    means in-game remains UNKNOWN.
    """
    best, best_d = None, None
    for p in scene.placements:
        dx, dy = p['x'] - x, p['y'] - y
        d = dx * dx + dy * dy
        if d <= reach * reach and (best_d is None or d < best_d):
            best, best_d = p, d
    return best


def nearest_person(scene, x, y, reach=REACH):
    """The rendered person nearest to (x, y), by geometry only.

    Persons carry sub-cell coords, so their 12x9 feet anchors are scaled by
    the scene unit; the player record carries pixels already. Any name shown
    from this lookup is a PORT_ONLY presentation label, not native speaker
    attribution.
    """
    from scene_render import PERSON_UNIT
    best, best_d = None, None
    for p in scene.persons:
        if p.get('_is_player'):
            px, py = p['x'], p['y']
        else:
            px, py = p['x'] * PERSON_UNIT[0], p['y'] * PERSON_UNIT[1]
        d = (px - x) * (px - x) + (py - y) * (py - y)
        if d <= reach * reach and (best_d is None or d < best_d):
            best, best_d = p, d
    return best


def level_persons(pak_scripts, level):
    """Person .scr paths belonging to a level, e.g. 'l1_3.pNNN_*.scr'.

    This is the level-wide resource list, not a placement-to-person join.
    Showing its text candidates after a placement is a PORT_ONLY fallback;
    native placement/dialogue association remains UNKNOWN.
    """
    prefix = level.lower() + '.'
    return sorted(e.name for e in pak_scripts.entries
                  if e.name.lower().endswith('.scr')
                  and '\\persons\\' in e.name.lower()
                  and stem_of(e.name).startswith(prefix))


def dialogue_for_level(pak_scripts, level):
    """Every level-wide text candidate, in person-script stem order.

    These are strings selected by a heuristic; they are not proven speech or
    speaker assignments and are not a recovered dialogue-VM transition.
    """
    return [line for _who, line in
            dialogue_with_source(pak_scripts, level)]

def type12_dialogue_keys(record):
    """Decode the phrase u16 and reply-key u16s from a type-12 record.

    The host writes the phrase at +0x04, the reply count at +0x08, and reply
    keys at +0x14 with a four-byte stride. Each key is little-endian.
    """
    if len(record) < 9:
        raise ValueError('truncated type-12 record header')
    phrase_key = int.from_bytes(record[4:6], 'little')
    reply_count = record[8]
    if reply_count:
        required = 0x14 + 4 * reply_count
        if len(record) < required:
            raise ValueError('truncated type-12 reply-key array')
    reply_keys = [
        int.from_bytes(record[0x14 + i * 4:0x16 + i * 4], 'little')
        for i in range(reply_count)]
    return phrase_key, reply_keys


def quest_progress(var_rows):
    """Progress-relevant quest state from BT_VARS rows (name, value, flags).

    Native contract: evidence/product-iteration-626.json (ten-slot census).
    Returns Kotar repeat count, the active *state set (flags=1), and the
    (LastPhrase, LastAnswer) SDB keys. Pure query over load_vars output;
    not Server VM execution.
    """
    by_name = dict((name, (value, flags)) for name, value, flags in var_rows)
    kotar = by_name.get('Kotar_povtor', (0.0, None))[0]
    active = sorted(name for name, (_, flags) in by_name.items()
                    if flags == 1 and name.endswith('_state'))
    last_phrase = by_name.get('LastPhrase', (0.0, None))[0]
    last_answer = by_name.get('LastAnswer', (0.0, None))[0]
    return {'kotar_povtor': kotar, 'active_states': active,
            'last_phrase_key': int(last_phrase), 'last_answer_key': int(last_answer)}


class DialoguePresentation:
    """One Client-like presentation scope, not the Server VM.

    Caller supplies cache seed and visible content. None/closed is a PORT_ONLY
    viewer bootstrap, not a recovered native constructor or reset contract.
    Cache mirror names correspond only to fields +4BC/+4C0.
    """
    def __init__(self, cached_id, content=None):
        self.cached_id = cached_id
        self.mirror_id = cached_id
        self.content = content
        self.unsupported = None

    @property
    def closed(self):
        return self.content is None

    def receive(self, record, resolve_content):
        import struct
        if len(record) < 12:
            raise ValueError('truncated presentation header')
        record_id, phrase, count = struct.unpack_from('<III', record)
        if record_id == self.cached_id:
            self.mirror_id = self.cached_id
            return 'UNCHANGED'
        # Native dispatcher updates both caches before testing the clear branch.
        self.cached_id = record_id
        self.mirror_id = record_id
        if phrase == 0 and count == 0:
            self.content = None
            self.unsupported = None
            return 'CLEARED'
        if phrase == 0:
            # Static evidence says "not clear", not how key0 content behaves.
            # Retain last supported display, explicitly marked unsupported.
            self.unsupported = 'phrase0 with nonzero replies is unsupported'
            return 'UNSUPPORTED'
        content = resolve_content(record)
        if content is None:
            self.unsupported = 'record content is not supported'
            return 'UNSUPPORTED'
        self.content = content
        self.unsupported = None
        return 'DISPLAYED'


def captured_reply_transition(pages, page_index):
    """Return the next captured page and reply text for a verified edge.

    This exposes only a recorded type-12 selection whose next checkpoint was
    observed. It is not dialogue-VM execution or support for unrecorded branches.
    """
    if page_index is None or not 0 <= page_index < len(pages) - 1:
        return None
    page = pages[page_index]
    if page.get('selection_transition_verified') is not True:
        return None
    try:
        selected = int(page.get('selected_reply_key'), 0)
    except (TypeError, ValueError):
        return None
    keys = page.get('keys', ())
    lines = page.get('lines', ())
    next_keys = pages[page_index + 1].get('keys', ())
    if (not keys or not next_keys or tuple(page.get('verified_edge', ())) !=
            (keys[0], selected, next_keys[0])):
        return None
    if len(keys) != len(lines) or not keys:
        return None
    try:
        reply_index = keys[1:].index(selected)
    except ValueError:
        return None
    return page_index + 1, lines[reply_index + 1]


def dialogue_content_for_keys(pak_levels, pak_sdb, level, phrase_key, reply_keys):
    """Resolve a known Kotar phrase/reply key list to exact SDB text.

    This does not assign a native record ID or imply that the keys came from
    a received Type-12 record. Rows are (speaker, key, text_or_None, heuristic).
    """
    if level.lower() != 'l1_3':
        return []
    from sdb_text import phrase_by_key
    from sef_text import level_inhabitants
    payload = pak_sdb.read('sdb\\dialogs\\dialogsphrases.sdb')
    kotar = [p for p in level_inhabitants(pak_levels, level)
             if 'Kotar' in (p[0] or '') or 'Котар' in (p[3] or '')]
    if not kotar:
        return []
    _resource, _pos, _direction, speaker, _dlg, _tribe, _mover, _inv = kotar[0]
    return [(speaker, key, phrase_by_key(payload, key), False)
            for key in [phrase_key] + list(reply_keys)]


def dialogue_phrase_keys(pak_levels, pak_sdb, level, record):
    """Resolve record-backed keys from an observed Kotar type-12 record.

    Scope is intentionally limited to l1_3. Resolve the phrase and every
    reply entry to SDB text; do not infer which of multiple replies was
    selected. Rows are (speaker, key, text_or_None, heuristic_bool), with
    False for text resolved from the exact SDB key.
    """
    if level.lower() != 'l1_3':
        return []
    phrase_key, reply_keys = type12_dialogue_keys(record)
    return dialogue_content_for_keys(pak_levels, pak_sdb, level, phrase_key, reply_keys)

def dialogue_with_source(pak_scripts, level):
    """(containing person script, line) for every line, in stem order.

    dialogue_for_level flattened to bare strings and discarded provenance, so
    this keeps the file each line came from.

    **This is SOURCE, NOT SPEAKER.** A person .scr is a CONTAINER: on l93_4
    the single script p284_chernobog yields three different strings, so
    crediting them to it would be a false attribution - an earlier version of
    this function was named dialogue_with_speakers and would have filed
    Kroners line under chernobog. Naming it honestly is the whole fix.

    **Who actually speaks is still UNKNOWN.** The four l93_4 strings are
    themselves the speaker labels, not speech. RS_StartDialogs second argument
    is a voice asset path ending in .age, NOT a name, and the display name
    recovered from RS_AddPerson_2 has an EMPTY intersection with those
    speaker values - so neither available field binds a line to a speaker.
    """
    out = []
    for scr in level_persons(pak_scripts, level):
        for line in says(pak_scripts, scr):
            out.append((scr, line))
    return out


def source_label(person_scr):
    """The handle for the CONTAINING script, e.g. l93_4.p286_belobog.

    Lowercased stem of the file the lines were read from. Explicitly not a
    speaker name: one script can hold lines from several speakers.
    """
    return os.path.splitext(os.path.basename(person_scr))[0].lower()


def self_check():
    base = resolve_host_path('pak_data_dir', must_exist=True)
    pak = Pak(os.path.join(base, 'scripts.pak'))

    scr = [e.name for e in pak.entries
           if e.name.lower().endswith('.scr')
           and e.name.startswith('scripts\\persons\\')]
    assert len(scr) == 782, 'expected 782 person scripts, got %d' % len(scr)

    index = build_index(pak)
    assert len(index) > 0, 'empty dialogue index'

    scr_stems = {stem_of(n) for n in scr}
    joined = sum(1 for n in scr if stem_of(n) in index)
    # 341 of 782 measured; a floor keeps this from silently collapsing to 0.
    assert joined >= 300, 'join coverage collapsed to %d' % joined

    # Negative control: the matcher must reject a stem that does not exist.
    assert 'zz_not_a_person_99999' not in index

    ghost = 'scripts\\persons\\l0.p358_good_ghost.scr'
    lines = says(pak, ghost)
    assert lines, 'good_ghost produced no prose'
    assert any('Эдверт' in t for t in lines), 'expected Cyrillic from good_ghost'

    # Count every .cs, not one per stem: 555 files behind 481 stems, and the
    # duplicate stems are real dialogue in different directories.
    prose_files = 0
    for keys in index.values():
        for key in keys:
            try:
                r = load_dialogue(pak, key)
            except Exception:
                continue
            if any(is_prose(t) for _, t in render_lines(r)):
                prose_files += 1
    assert prose_files == 8, 'prose-bearing files fell to %d' % prose_files

    prose_stems = [s for s, ks in index.items()
                   if any(is_prose(t)
                          for k in ks
                          for _, t in render_lines(load_dialogue(pak, k)))]
    assert len(prose_stems) == 7, 'prose stems: %d' % len(prose_stems)
    linked = [s for s in prose_stems if s in scr_stems]
    assert len(linked) == 6, 'prose stems linked to a person: %d' % len(linked)

    print('person scripts: %d | joined to a .cs: %d (%.1f%%)'
          % (len(scr), joined, 100.0 * joined / len(scr)))
    print('.cs files indexed: %d across %d stems (%d stems are duplicated)'
          % (sum(len(v) for v in index.values()), len(index),
             sum(1 for v in index.values() if len(v) > 1)))
    print('Cyrillic-filter matches: %d files / %d stems; %d of %d stems join a person'
          % (prose_files, len(prose_stems), len(linked), len(prose_stems)))
    print('\n%s text candidates:' % stem_of(ghost))
    for t in lines[:5]:
        print('  candidate text: %s' % t)
    print('\ninteraction self-check passed')


if __name__ == '__main__':
    self_check()