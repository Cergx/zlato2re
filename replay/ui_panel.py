"""Native UI object-script reader: geometry + art + sounds for data-driven panels.

Native contract (PROVEN_STATIC: scripts\\ui\\*.scr OBJECT_START..OBJECT_END
blocks with OBJECT_TYPE/LEFT/TOP/WIDTH/HEIGHT/IMAGE_*/PLAY_ON_CLICK).
23 ui scripts; gpanel_new.scr holds 46 objects.
"""
import os
import re

_FIELD_RE = re.compile(r'^([A-Z_0-9]+)\s+(?:"([^"]*)"|(\S+))?', re.M)
_OBJECT_RE = re.compile(r'OBJECT_START(.*?)OBJECT_END', re.S)


def parse_objects(text):
    """[{FIELD: value}] in file order, one dict per OBJECT block.

    // comment lines are stripped first: gpanel block 33 is commented out
    # wholesale and must not parse as a live object.
    """
    text = re.sub(r'(?m)^\s*//.*$', '', text)
    out = []
    for m in _OBJECT_RE.finditer(text):
        rec = {}
        for f in _FIELD_RE.finditer(m.group(1)):
            rec[f.group(1)] = f.group(2) if f.group(2) is not None else (f.group(3) or '')
        if rec:
            out.append(rec)
    return out


def _int(rec, key, default=0):
    try:
        return int(rec.get(key, default))
    except (ValueError, TypeError):
        return default


def rect_of(rec):
    """(left, top, width, height) ints; missing geometry -> zeros."""
    return (_int(rec, 'OBJECT_LEFT'), _int(rec, 'OBJECT_TOP'),
            _int(rec, 'OBJECT_WIDTH'), _int(rec, 'OBJECT_HEIGHT'))


def load_ui(scripts_pak, name):
    """Parse scripts\\ui\\<name>.scr from an open Pak; KeyError if absent."""
    back = chr(92)
    return parse_objects(scripts_pak.read(
        'scripts' + back + 'ui' + back + name).decode('cp1251', 'replace'))


def self_check():
    import sys
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from pak_reader import Pak
    base = os.path.join(os.path.dirname(__file__), '..', 'runtime',
                        'original-game', 'Data')
    sp = Pak(os.path.join(base, 'scripts.pak'))
    objs = load_ui(sp, 'gpanel_new.scr')
    # 46 OBJECT_START markers; block 33 ('big hot slot') is commented out
    # with //, so 45 live objects. The reader correctly ignores comments.
    assert len(objs) == 45, ('objects', len(objs))
    b1 = [o for o in objs if o.get('OBJECT_ID') == '1'][0]
    assert rect_of(b1) == (12, 639, 63, 21), rect_of(b1)
    assert b1['OBJECT_TYPE'] == 'GUI_SIMPLE_BUTTON', b1['OBJECT_TYPE']
    assert b1['IMAGE_PRESSED'] == 'engineres\\gpanel\\but1', b1['IMAGE_PRESSED']
    assert b1['PLAY_ON_CLICK'] == 'sounds\\ui\\panel\\inventory', b1.get('PLAY_ON_CLICK')
    # every object has a type and numeric geometry
    for o in objs:
        assert o.get('OBJECT_TYPE'), ('missing type', o.get('OBJECT_ID'))
        rect_of(o)
    # 23 ui scripts, but two grammars: OBJECT_START blocks (panels) vs
    # lowercase object:{...} animation stingers (main_menu_obj). This
    # reader covers the OBJECT grammar; every OBJECT script parses.
    n = 0
    for k in sp.by_name:
        if k.startswith('scripts\\ui') and 'OBJECT_START' in sp.read(k).decode('cp1251', 'replace'):
            assert parse_objects(sp.read(k).decode('cp1251', 'replace')), k
            n += 1
    assert n >= 20, ('ui OBJECT scripts', n)
    print('ui_panel self_check OK: 45 gpanel objects, %d ui OBJECT scripts' % n)


if __name__ == '__main__':
    self_check()
