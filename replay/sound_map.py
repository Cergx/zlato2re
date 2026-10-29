"""Native sound lookup: VO lines, animation sfx, UI clicks.

Native joins (PROVEN_STATIC census): sounds\\dialogs\\<npc>\\<line>.ogg is
per-NPC per-line VO; sounds\\persons\\<creature>\\<anim>_<n>.wav mirrors
sprite anim names (attack/die/suffer/tb_fun); sounds\\ui\\** keys to
PLAY_ON_CLICK paths in ui_panel objects (extensionless in scripts, .wav
in the pak). No playback here - this module resolves keys to pak bytes so
a future audio backend (or test) can observe exactly what would play.
"""
import os

from sdb_text import walk_sdb


def _norm(key):
    return key.replace('/', chr(92))


def resolve(sounds_pak, key):
    """Return pak bytes for `key`, trying + .wav/.ogg when extensionless.

    PLAY_ON_CLICK paths omit the extension (sounds\\ui\\panel\\inventory);
    VO/sfx keys carry it. Returns None when absent (defensive, like the
    appearance lookup) - never raises KeyError.
    """
    key = _norm(key)
    names = sounds_pak.by_name
    if key in names:
        return sounds_pak.read(key)
    for ext in ('.wav', '.ogg'):
        if key + ext in names:
            return sounds_pak.read(key + ext)
    return None


def dialogue_lines(sounds_pak, npc):
    """Sorted VO keys for one NPC dir (sounds\\dialogs\\<npc>\\) or []."""
    back = chr(92)
    prefix = 'sounds' + back + 'dialogs' + back + npc + back
    return sorted(k for k in sounds_pak.by_name if k.startswith(prefix))


def vo_for_sef_resource(sounds_pak, sef_resource):
    """VO lines for a .sef resource id (L<map>.P<num>_<Latin> stem).

    Proven on 24/43 dialogs dirs by exact lowercase-stem match (alfey,
    kotar, chernobog...); suffix variants (kotar_ghost) and unmatched
    majors (belobog, nazgul) fall back to []. No guessing: no match
    means silence, not a fuzzy pick.
    """
    import re
    m = re.match(r'[Ll]\d+.*\.P\d+_(.+)', sef_resource or '')
    if not m:
        return []
    return dialogue_lines(sounds_pak, m.group(1).lower())

def vo_for_dialogue_ref(sounds_pak, ref):
    """Pak bytes for a .cs tag-22 VO ref (e.g. 'Kotar\\da.ogg').

    Script refs carry the NPC dir in NATIVE case (Kotar) while the pak
    stores lowercase (kotar): exact resolve() hits 0/26 Kotar refs.
    Exact first, lowercase fallback; None only when both miss.
    Bare 'Hero' (no backslash) is the player line: no file, None.
    """
    back = chr(92)
    key = _norm(ref or '')
    if back not in key:
        return None
    names = sounds_pak.by_name
    full = 'sounds' + back + 'dialogs' + back + key
    if full in names:
        return sounds_pak.read(full)
    low = full.lower()
    if low in names:
        return sounds_pak.read(low)
    return None


def anim_sfx(sounds_pak, creature, anim):
    """Sorted sfx keys for sounds\\persons\\<creature>\\<anim>_<n>.wav."""
    back = chr(92)
    prefix = 'sounds' + back + 'persons' + back + creature + back + anim + '_'
    return sorted(k for k in sounds_pak.by_name
                  if k.startswith(prefix) and k.endswith('.wav'))


def parse_soundmap(text):
    """[(kind, x, y, radius, path)] from gmsound.dsc lines.

    Grammar: `environment|music <x> <y> <r> \"<path>\" // comment`.
    // comments stripped; malformed lines skipped, not fatal.
    """
    import re
    recs = []
    for line in text.splitlines():
        line = re.sub(r'//.*$', '', line).strip()
        m = re.match(r'(environment|music)\s+(\d+)\s+(\d+)\s+(\d+)\s+\"([^\"]+)\"',
                     line)
        if m:
            kind, x, y, r, path = m.groups()
            recs.append((kind, int(x), int(y), int(r), path))
    return recs


def track_at(records, x, y, kind='music'):
    """First record whose rect contains (x, y), or None.

    Rect = center (x, y) +/- radius (native fields are x/y/r triples;
    exact circle-vs-rect is UNKNOWN, rect is the conservative read).
    """
    for rec_kind, cx, cy, r, path in records:
        if rec_kind != kind:
            continue
        if abs(x - cx) <= r and abs(y - cy) <= r:
            return path
    return None


def load_soundmap(scripts_pak):
    """Parse scripts\\globalmap\\soundmap\\gmsound.dsc from an open Pak."""
    back = chr(92)
    return parse_soundmap(scripts_pak.read(
        'scripts' + back + 'globalmap' + back + 'soundmap' + back
        + 'gmsound.dsc').decode('cp1251', 'replace'))

def parse_locimages(text):
    """[(level, x, y, imgkey)] from pictures.scr locimage lines."""
    import re
    recs = []
    for line in text.splitlines():
        line = re.sub(r'//.*$', '', line).strip()
        m = re.match(r'locimage\s+\"([^\"]+)\"\s+(\d+)\s+(\d+)\s+\"([^\"]+)\"',
                     line)
        if m:
            level, x, y, key = m.groups()
            recs.append((level, int(x), int(y), key))
    return recs


def parse_region_names(text):
    """[(x, y, strid)] from region_names.scr region_name lines."""
    import re
    recs = []
    for line in text.splitlines():
        line = re.sub(r'//.*$', '', line).strip()
        m = re.match(r'region_name:\s+(\d+)\s+(\d+)\s+(\d+)', line)
        if m:
            x, y, sid = m.groups()
            recs.append((int(x), int(y), int(sid)))
    return recs


def load_locimages(scripts_pak):
    """Parse scripts\\globalmap\\pictures.scr from an open Pak."""
    back = chr(92)
    return parse_locimages(scripts_pak.read(
        'scripts' + back + 'globalmap' + back
        + 'pictures.scr').decode('cp1251', 'replace'))


def load_region_names(scripts_pak):
    """Parse scripts\\globalmap\\region_names.scr from an open Pak."""
    back = chr(92)
    return parse_region_names(scripts_pak.read(
        'scripts' + back + 'globalmap' + back
        + 'region_names.scr').decode('cp1251', 'replace'))


_REGION_TEXT_TABLE = 'sdb\\user_interface.sdb'


def load_region_texts(sdb_pak, string_ids):
    """Resolve requested region IDs from the exact packaged UI string table."""
    required = set(string_ids)
    if not required:
        return {}
    try:
        records = walk_sdb(sdb_pak.read(_REGION_TEXT_TABLE))
    except KeyError as exc:
        raise ValueError(
            'required global-map string table is missing: %s'
            % _REGION_TEXT_TABLE) from exc
    texts = {}
    for key, text in records:
        if key not in required:
            continue
        if key in texts:
            raise ValueError('duplicate global-map string key: %d' % key)
        if not text.strip() or '\ufffd' in text:
            raise ValueError('invalid global-map string text for key %d' % key)
        texts[key] = text
    missing = sorted(required.difference(texts))
    if missing:
        raise ValueError('missing global-map region text IDs: %s' % missing)
    return texts


def self_check():
    import sys
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from pak_reader import Pak
    from host_data import pak_data_dir
    base = pak_data_dir()
    sp = Pak(os.path.join(base, 'sounds.pak'))
    # UI click: extensionless PLAY_ON_CLICK path resolves to RIFF wav
    raw = resolve(sp, 'sounds\\ui\\panel\\inventory')
    assert raw is not None and raw[:4] == b'RIFF', (raw and raw[:4])
    assert resolve(sp, 'sounds\\ui\\nope') is None
    # VO: alfey dir non-empty, all .ogg
    lines = dialogue_lines(sp, 'alfey')
    assert len(lines) >= 8, len(lines)
    assert all(k.endswith('.ogg') for k in lines)
    # anim sfx mirror sprite states
    sfx = anim_sfx(sp, 'aspid', 'attack')
    assert len(sfx) >= 2, sfx
    assert all(k.endswith('.wav') for k in sfx)
    assert anim_sfx(sp, 'aspid', 'nope_anim') == []
    print('sound_map self_check OK: UI click RIFF, %d alfey lines, %d aspid sfx'
          % (len(lines), len(sfx)))


if __name__ == '__main__':
    self_check()
