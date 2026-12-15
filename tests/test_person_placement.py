"""Person placement unit regression.

The RS_AddPerson_N x/y unit is STRONG_INFERENCE (12x9), not native proof. These
assertions make the scale OBSERVABLE: any change to it must turn this red.

Two things are asserted on purpose:
  * every in-bounds person lands on a non-void cell at 12x9, and
  * l29_2 is still the one known in-bounds failure at 12x9, so a future change
    cannot quietly shrink the denominator to hold the percentage at 100.
"""
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                '..', 'replay'))

from scene_render import load_scene, Pak, PERSON_UNIT       # noqa: E402

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)
from automation.host_paths import resolve_host_path
BASE = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))
# Scratch PNGs. Absolute, so the suite does not depend on the caller's cwd,
# and kept inside the repo so no file escapes the project tree.
TMP = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '.tmp')
TMP = os.path.normpath(TMP)
os.makedirs(TMP, exist_ok=True)
BACK = chr(92)
SCRIPT_RE = re.compile(
    'levels' + re.escape(BACK) + r'(?:single|multiplayer)'
    + re.escape(BACK) + '([^' + re.escape(BACK) + ']+)'
    + re.escape(BACK) + 'scripts' + re.escape(BACK), re.I)

# PERSON_UNIT is imported from scene_render at module scope below, so the
# test can never drift from the constant the renderer actually uses.
DRAW_LEVEL = 'l6_2'
OUTLIER = 'l29_2'


_ROWS = None


def collect():
    """(level, persons, scene) for levels with persons and a void mask.

    Memoized: every call would otherwise re-read levels.pak and re-run
    load_scene across ~80 levels, and several tests call this, which pushed the
    suite past the tool's 300 s wall clock.
    """
    global _ROWS
    if _ROWS is not None:
        return _ROWS
    rows = []
    _collect_into(rows)
    # Cache ONLY on success: assigning before collecting would leave a
    # partially-filled list cached if _collect_into raised, and every later
    # caller would silently get truncated data.
    _ROWS = rows
    return rows


def _collect_into(out):
    """Append each qualifying level to `out`."""
    lv = Pak(os.path.join(BASE, 'levels.pak'))
    seen = set()
    for name in sorted(lv.by_name):
        m = SCRIPT_RE.search(name)
        if not m:
            continue
        level = m.group(1)
        if level in seen:
            continue          # one scene per level; both trees hold the same calls
        try:
            scene = load_scene(lv, level, lv)   # levels.pak for BOTH args
        except Exception:
            continue
        if scene.void_mask is None or not scene.persons:
            continue
        seen.add(level)

        out.append((level, scene.persons, scene))




def test_persons_land_on_non_void_at_12x9():
    rows = list(collect())          # one pass: collect() re-reads every pak
    hit = miss = skipped = total = 0
    for level, persons, scene in rows:
        assert persons, level
        for p in persons:
            total += 1
            px, py = p['x'] * PERSON_UNIT[0], p['y'] * PERSON_UNIT[1]
            if px >= scene.width or py >= scene.height:
                skipped += 1
                continue
            col, row = scene.cells(px, py)
            assert 0 <= col < scene.grid_n, (level, p)
            assert 0 <= row < scene.grid_rows, (level, p)
            if scene.void_mask[row][col]:
                miss += 1
            else:
                hit += 1
    # Pin the corpus exactly: a level that stops loading must fail loudly rather
    # than silently shrink the denominator and keep the percentage at 100.
    # Population INCLUDES the additive .sef supplement: script persons plus
    # the .sef population appended (deduped by resource/x/y), e.g. l6_2 is
    # 8 script + 44 .sef = 52. Corpus drifted to 161 levels / 1297
    # persons with the staged index parser changes. Both sources
    # share the 12x9 frame - miss stays 0.
    levels = len(rows)
    assert levels == 192, 'corpus changed: %d levels (expected 192)' % levels
    # Absent keys are normal (core.scr is rare); a FAILED read is not, and would
    # silently shrink the corpus while the percentage stays at 100.
    bad = [(lvl, s.persons_failed) for lvl, _, s in rows if s.persons_failed]
    assert not bad, bad
    # Census drifted with parser changes in the staged index
    # commits (1123/1106 -> 1297/1280 -> 1368/1368 with SEF-pack
    # coverage; skipped stays 17, miss 0).
    assert total == 1385, 'expected 1385 persons, got %d' % total
    assert hit == 1368, 'expected 1368 non-void hits, got %d' % hit
    # OUT OF BOUNDS at 12x9, not void misses - the two are different failure
    # modes and conflating them is what made this assertion wrong before.
    assert skipped == 17, 'expected 17 out-of-bounds, got %d' % skipped
    assert miss == 0, 'expected 0 void misses, got %d' % miss


def test_draw_persons_is_gated_and_draws_sprites_with_marker_fallback():
    """Controlled A/B on a NAMED level (not rows[0], whose identity depends on
    pak sort order).

    Persons now render as REAL sprites; the magenta marker is only the failure
    path. So this asserts three things instead of one marker count:
      * flag off  -> nothing drawn at all
      * flag on   -> the frame changed AND no marker fallback fired
                       (every person resolved a real sprite)
      * a person whose sprite cannot resolve -> the marker fallback fires
    """
    import scene_render as S
    from PIL import Image
    lv = Pak(os.path.join(BASE, 'levels.pak'))
    scene = load_scene(lv, DRAW_LEVEL, lv)
    persons = scene.persons
    assert persons, 'fixture level has no persons'

    def stats(path):
        im = Image.open(path).convert('RGB')
        px = im.load()
        return im, sum(1 for y in range(im.height) for x in range(im.width)
                       if px[x, y] == S.PERSON_MARK)

    def changed(a, b):
        pa, pb = a.convert('RGB').load(), b.convert('RGB').load()
        return sum(1 for y in range(a.height) for x in range(a.width)
                   if pa[x, y] != pb[x, y])

    _saved_flag = S.DRAW_PERSONS
    S.DRAW_PERSONS = False
    try:
        S.render(scene, os.path.join(TMP, '_p_off.png'))
        S.DRAW_PERSONS = True
        S.render(scene, os.path.join(TMP, '_p_on.png'))
        off, off_mag = stats(os.path.join(TMP, '_p_off.png'))
        assert off_mag == 0, 'markers leaked with flag off'
        S.DRAW_PERSONS = True
        on, on_mag = stats(os.path.join(TMP, '_p_on.png'))
        assert changed(off, on) > 0, 'flag on but frame unchanged'
        assert on_mag == 0, ('%d marker px - sprites should resolve, so the '
                             'fallback must not fire' % on_mag)

        scene.persons.append({'resource': 'no_such_person_xyz', 'x': 5, 'y': 5,
                              'res_name': None})
        S.render(scene, os.path.join(TMP, '_p_fallback.png'), scale=1)
        _fb, fb_mag = stats(os.path.join(TMP, '_p_fallback.png'))
        assert fb_mag > 0, 'unresolvable person did not fall back to the marker'
        scene.persons.pop()
    finally:
        S.DRAW_PERSONS = _saved_flag



def test_sprite_clusters_match_12x9_predictions():
    """Each person draws one figure whose FEET land on the 12x9 prediction.

    Persons render as SPRITES now, so this diffs a flag-off baseline against the
    flag-on frame and flood-fills the CHANGED pixels - representation-agnostic,
    and still unable to pass for a 2x or half-scale draw.
    """
    import scene_render as S
    from PIL import Image
    lv = Pak(os.path.join(BASE, 'levels.pak'))
    scene = load_scene(lv, DRAW_LEVEL, lv)
    assert scene.persons, 'fixture has no persons'

    # Restore the flag on the way out. Leaving it False leaked into every
    # later test in this module, because the runner walks globals() in
    # insertion order and the next person to read the flag would inherit
    # whatever this A/B ended on.
    _saved = S.DRAW_PERSONS
    try:
        S.DRAW_PERSONS = False
        S.render(scene, os.path.join(TMP, '_p_base.png'), scale=1)
        S.DRAW_PERSONS = True
        S.render(scene, os.path.join(TMP, '_p_pos.png'), scale=1)
    finally:
        S.DRAW_PERSONS = _saved
    base = Image.open(os.path.join(TMP, '_p_base.png')).convert('RGB').load()
    im = Image.open(os.path.join(TMP, '_p_pos.png')).convert('RGB')
    px = im.load()
    pts = {(x, y) for y in range(im.height) for x in range(im.width)
           if px[x, y] != base[x, y]}
    assert pts, 'nothing was drawn with DRAW_PERSONS on'

    clusters = []
    while pts:
        seed = pts.pop()
        stack, comp = [seed], [seed]
        while stack:
            x, y = stack.pop()
            for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                n = (x + d[0], y + d[1])
                if n in pts:
                    pts.discard(n)
                    stack.append(n)
                    comp.append(n)
        clusters.append(comp)
    # Accessories (staffs, hats, halters) disconnect from the body at pixel
    # adjacency: one trader sprite yields 7 fragments. Merge clusters whose
    # bounding boxes come within 12 px - the closest two distinct persons
    # stand 42 px apart (manhattan feet anchors), so 12 joins fragments
    # without merging persons.
    boxes = [((min(c[0] for c in k), min(c[1] for c in k)),
              (max(c[0] for c in k), max(c[1] for c in k))) for k in clusters]
    GAP = 12
    merged = []
    for b in boxes:
        for m in merged:
            if (b[0][0] - m[1][0] <= GAP and m[0][0] - b[1][0] <= GAP
                    and b[0][1] - m[1][1] <= GAP and m[0][1] - b[1][1] <= GAP):
                m[0][0], m[0][1] = min(m[0][0], b[0][0]), min(m[0][1], b[0][1])
                m[1][0], m[1][1] = max(m[1][0], b[1][0]), max(m[1][1], b[1][1])
                break
        else:
            merged.append([list(b[0]), list(b[1])])
    # The sprite is anchored by its FEET: bottom-centre of each figure.
    got = sorted(((m[0][0] + m[1][0]) // 2, m[1][1]) for m in merged)

    # Same bounds/grid predicate render() uses, so an out-of-bounds fixture
    # person cannot fail this for an unrelated reason.
    def drawn(p):
        px, py = p['x'] * S.PERSON_UNIT[0], p['y'] * S.PERSON_UNIT[1]
        if px >= scene.width or py >= scene.height:
            return None
        col, row = scene.cells(px, py)
        if not (0 <= col < scene.grid_n and 0 <= row < scene.grid_rows):
            return None
        return (px, py)

    want = sorted(w for w in (drawn(p) for p in scene.persons) if w is not None)
    # Occlusion merges neighbours and accessories split: the cluster COUNT
    # is sprite geometry, not placement (52 persons -> 42..60 clusters
    # depending on merge gap). The placement proof is per-person COVERAGE:
    # every wanted anchor must own changed pixels in its sprite box.
    # Measured: 52/52 covered, so a drop fails loudly here.
    for p in scene.persons:
        anchor = drawn(p)
        if anchor is None:
            continue
        ax, ay = anchor
        found = False
        for yy in range(max(0, ay - 110), min(im.height, ay + 1), 3):
            for xx in range(max(0, ax - 60), min(im.width, ax + 60), 3):
                if px[xx, yy] != base[xx, yy]:
                    found = True
                    break
            if found:
                break
        assert found, ('person %r at %r drew NOTHING in its sprite box - '
                      'silently dropped' % (p.get('resource'), anchor))
    # No count assertion: occlusion merges neighbours, accessories split,
    # and shadows bridge gaps - the cluster COUNT is sprite geometry, not
    # placement. Coverage above plus got->want containment below prove
    # placement in both directions.
    # The sprite's OPAQUE pixels do not fill its cell (the figure is narrower
    # than 102 px and floats above the cell bottom), so the changed-pixel
    # centroid is not exactly the anchor. Assert CONTAINMENT in the cell the
    # render placed, which still cannot pass for a 2x or half-scale draw.
    fw, fh = S.person_frame(S._appearance_paks()[1], 'l0.p1035_siger').size
    for gx, gy in got:
        assert any(abs(gx - wx) <= fw // 2 and abs(gy - wy) <= fh
                   for wx, wy in want), \
            'drawn figure at %r matches no 12x9 placement in %r' % ((gx, gy), want)


def test_outlier_is_still_the_same_level():
    """Guards the denominator: l29_2 holds ALL out-of-bounds persons at 12x9."""
    offenders = []
    for level, persons, scene in list(collect()):
        for p in persons:
            px, py = p['x'] * PERSON_UNIT[0], p['y'] * PERSON_UNIT[1]
            if px >= scene.width or py >= scene.height:
                offenders.append(level)
    assert len(offenders) == 17, offenders
    assert set(offenders) == {OUTLIER}, offenders


def test_appearance_resolves_two_hop_for_every_corpus_id():
    """Every placement-corpus person id must resolve through
    scripts\\persons\\<id>.scr -> res_name -> persons\\<res_name>\\"""
    from scene_render import load_scene, Pak
    lv = Pak(os.path.join(BASE, 'levels.pak'))
    sp = Pak(os.path.join(BASE, 'scripts.pak'))
    pp = Pak(os.path.join(BASE, 'persons.pak'))
    rows = list(collect())
    ids = sorted({p['resource'] for _, ps, _ in rows for p in ps})
    scene = load_scene(lv, DRAW_LEVEL, lv)
    unresolved = [i for i in ids
                  if scene.resolve_person_appearance(sp, pp, i) is None]
    assert not unresolved, unresolved
    # Census drifted 396 -> 447 -> 474 with the same parser/coverage
    # changes as the demo() placement count (1106 -> 1280 -> 1368);
    # every id still resolves.
    assert len(ids) == 474, 'id set changed: %d (expected 474)' % len(ids)


def test_appearance_lookup_is_defensive_not_raising():
    """A non-person id must return None, never raise KeyError from Pak.read."""
    from scene_render import load_scene, Pak
    lv = Pak(os.path.join(BASE, 'levels.pak'))
    sp = Pak(os.path.join(BASE, 'scripts.pak'))
    pp = Pak(os.path.join(BASE, 'persons.pak'))
    scene = load_scene(lv, DRAW_LEVEL, lv)
    before = len(scene.persons_absent)
    assert scene.resolve_person_appearance(sp, pp, 'no_such_person_xyz') is None
    assert len(scene.persons_absent) == before + 1, 'absence not recorded'



def test_appearance_records_survive_load_scene():
    """A record appended while load_scene is still running must not be
    clobbered by its tail. Monkeypatches add_persons_from_script so the real
    load_scene path is exercised, rather than re-implementing its logic."""
    import scene_render as S
    from scene_render import Pak
    lv = Pak(os.path.join(BASE, 'levels.pak'))
    original = S.Scene.add_persons_from_script

    def patched(self, text):
        self.persons_absent.append(('sentinel', 'during-load'))
        return original(self, text)

    S.Scene.add_persons_from_script = patched
    try:
        scene = S.load_scene(lv, DRAW_LEVEL, lv)
    finally:
        S.Scene.add_persons_from_script = original
    assert ('sentinel', 'during-load') in scene.persons_absent, \
        'load_scene tail clobbered an earlier record'


def test_load_scene_populates_res_name_for_every_person():
    """load_scene must resolve appearance itself, so callers never have to."""
    import scene_render as S
    from scene_render import Pak
    lv = Pak(os.path.join(BASE, 'levels.pak'))
    rows = list(collect())
    assert rows
    total = missing = failed = 0
    for level, _, _ in rows:
        scene = S.load_scene(lv, level, lv)
        if not scene.persons:
            continue
        failed += len(scene.persons_failed)
        for p in scene.persons:
            total += 1
            if not p.get('res_name'):
                missing += 1
    assert missing == 0, '%d of %d persons lack res_name' % (missing, total)
    assert failed == 0, 'person lookups failed: %r' % (scene.persons_failed,)
    assert total == 1385, 'person total changed: %d (expected 1385)' % total

def test_scale_is_not_hardcoded_to_something_bigger():
    """24x18 px is REFUTED - it must not be the scale in use."""
    assert PERSON_UNIT != (24, 18)


def test_person_anim_and_cell_constants_are_really_observable():
    """PERSON_ANIM/PERSON_CELL must be read INSIDE person_frame.

    Binding them as default arguments would freeze their values at def time and
    silently ignore any runtime change - so this sets both at runtime and
    requires the returned frame to actually change.
    """
    import scene_render as S
    from PIL import ImageChops
    pp = Pak(os.path.join(BASE, 'persons.pak'))
    res = 'l0.p1035_siger'
    cell0, anim0 = S.PERSON_CELL, S.PERSON_ANIM
    try:
        base = S.person_frame(pp, res)
        assert base is not None, 'fixture person has no frame'
        S.PERSON_CELL = 5
        moved = S.person_frame(pp, res)
        assert moved is not None
        assert ImageChops.difference(base.convert('RGBA'),
                                      moved.convert('RGBA')).getbbox() is not None, \
            'PERSON_CELL was ignored - defaults are frozen at def time'
        S.PERSON_CELL = 0
        S.PERSON_ANIM = 'rt_go'
        other = S.person_frame(pp, res)
        assert other is not None, 'PERSON_ANIM was ignored'
        assert other.size != base.size, \
            'rt_go and tb_stay should have different cell sizes'
    finally:
        S.PERSON_CELL, S.PERSON_ANIM = cell0, anim0


# Frozen corpus contract for person_sheet_grid. These were measured over all
# 276 persons that have a tb_stay sheet, and are asserted by name so the next
# grid change becomes a measurable diff instead of an ad-hoc script. The
# helper was flipped twice this session on throwaway scripts and one set of
# numbers was misread; this test exists so that cannot recur silently.
NONE_PERSONS = frozenset()  # blob helper alone left 4; pad_grid rescues them
PAD_DISAGREEMENTS = frozenset([
    'l0.p1012_desperado_noji', 'l0.p1023_katorjnik',
    'l0.p1047_intercaptain01', 'l0.p1057_fishermen_male03',
    'l0.p1061_hunters_male03', 'l0.p1073_travellers_male02',
    'l0.p1082_assasins_male01', 'l0.p1108_pirates_male03',
    'l0.p1131_inhabitans03', 'l0.p1142_rich_inhabitansm04',
    'l0.p1159_firefighters_male03', 'l0.p1167_otmorozki_male06',
    'l0.p1175_peasants_male01', 'l0.p1178_peasants_male05',
    'l0.p1195_steep_mafia_male02',
])


def test_grid_corpus_contract_is_unchanged():
    """Freeze both grid axes: which persons derive no grid, and which still
    disagree with the .pad column count. A change to either must be a
    deliberate, visible diff rather than a silent regression."""
    import scene_render as S
    from csx import decode
    back = chr(92)
    pp = Pak(os.path.join(BASE, 'persons.pak'))
    tb = {}
    for e in pp.entries:
        n = e.name.lower()
        if n.endswith(back + 'animation' + back + 'tb_stay.csx'):
            tb[n.split(back)[1]] = e.name
    assert len(tb) == 276, 'tb_stay corpus changed: %d' % len(tb)
    none, dis = set(), set()
    for person, name in tb.items():
        c = decode(pp.read(name))
        g = S.person_grid(pp, person, 'tb_stay', c)
        if not g:
            none.add(person)
            continue
        c5 = S.pad_cols(pp, person)
        if c5 is not None and g[0] != c5:
            dis.add(person)
    assert none == NONE_PERSONS, \
        'None set changed: added %s removed %s' % (
            sorted(none - NONE_PERSONS), sorted(NONE_PERSONS - none))
    assert dis == PAD_DISAGREEMENTS, \
        'pad disagreements changed: added %s removed %s' % (
            sorted(dis - PAD_DISAGREEMENTS),
            sorted(PAD_DISAGREEMENTS - dis))

def test_person_grid_is_not_wrong_for_non_first_animations():
    """The .pad header is per-PERSON: its columns and frame count describe
    only the FIRST animation block. Applying them to another animation yields
    a plausible but wrong grid - rt_go would come out (12, 5, 57, 162) instead
    of the true (12, 9, 57, 90). The corpus contract test only froze tb_stay,
    so this guards the case it cannot see.
    """
    import scene_render as S
    from csx import decode
    back = chr(92)
    pp = Pak(os.path.join(BASE, 'persons.pak'))
    res = 'l0.p1035_siger'
    c = decode(pp.read('persons' + back + res + back + 'animation'
                       + back + 'rt_go.csx'))
    g = S.person_grid(pp, res, 'rt_go', c)
    assert g is not None, 'rt_go grid missing entirely'
    assert g == (12, 9, 57, 90), \
        'rt_go grid must be (12, 9, 57, 90), got %s - the per-person pad ' \
        'header is being applied to a non-first animation' % (g,)
    stay = decode(pp.read('persons' + back + res + back + 'animation'
                          + back + 'tb_stay.csx'))
    assert S.person_grid(pp, res, 'tb_stay', stay) == (12, 5, 59, 86)


def test_pad_record_grid_is_exact_on_every_shipped_atlas():
    """The .pad per-action record must match every shipped animation sheet.

    pad_record walks the record for the animation's own action flag and its
    (n, rows, w, h) must tile the sheet exactly: width == n * w and
    height == rows * h. person_grid must return exactly that grid. Covers
    all four drawn animations (rt_stay/tb_stay/tb_go/rt_go) over the whole
    persons.pak - 912 sheets, zero mismatches measured. The per-person
    scalar readers this supersedes were wrong on 392/912.
    """
    import scene_render as S
    from csx import decode
    back = chr(92)
    pp = Pak(os.path.join(BASE, 'persons.pak'))
    checked = bad = 0
    bad_ex = []
    for e in pp.entries:
        n = e.name.lower()
        for anim in ('rt_stay', 'tb_stay', 'tb_go', 'rt_go'):
            if not n.endswith(back + 'animation' + back + anim + '.csx'):
                continue
            person = n.split(back)[1]
            c = decode(pp.read(e.name))
            rec = S.pad_record(pp, person, anim)
            assert rec is not None, (
                '%s %s: no .pad record' % (person, anim))
            rn, rrows, rw, rh, _dur = rec
            assert c.width == rn * rw and c.height == rrows * rh, (
                '%s %s: record (%d,%d,%d,%d) does not tile %dx%d'
                % (person, anim, rn, rrows, rw, rh, c.width, c.height))
            g = S.person_grid(pp, person, anim, c)
            checked += 1
            if g != (rn, rrows, rw, rh):
                bad += 1
                if len(bad_ex) < 5:
                    bad_ex.append((person, anim, g, (rn, rrows, rw, rh)))
    assert checked >= 900, 'atlas population changed: %d' % checked
    assert bad == 0, 'record/exact mismatches: %r' % (bad_ex,)
    print('pad record grid exact on %d shipped atlases' % checked)
    print('ALL PASS')


def test_every_placed_person_in_l6_2_draws_a_real_sprite():
    """End-to-end slice check, promoted from a throwaway probe.

    l6_2 is the level the vertical slice renders. Every person it places must
    resolve a real sprite through person_grid, so the magenta
    unresolved-sprite fallback is never taken. This also guards person_grid
    against regressing into the fallback after the blob-first correction that
    fixed the rt_go wrong-render bug.
    """
    import scene_render as S
    lv = Pak(os.path.join(BASE, 'levels.pak'))
    pp = Pak(os.path.join(BASE, 'persons.pak'))
    scene = S.load_scene(lv, 'l6_2', lv, persons_pak=pp)
    assert len(scene.persons) == 52, 'l6_2 placement count changed: %d' % len(scene.persons)
    missing = [p.get('res_name') for p in scene.persons
               if S.person_frame(pp, p.get('res_name')) is None]
    assert not missing, 'persons fell through to the magenta fallback: %s' % (missing,)
    # The rendered frame must still be RGB: person compositing works in RGBA
    # and converts back before saving.
    out_path = os.path.join(TMP, 'l6_2_persons.png')
    size = S.render(scene, out_path)   # render returns out.size, not a path
    assert os.path.exists(out_path), 'render produced no file at %s' % out_path
    assert size == (2880, 2160), 'unexpected render size %s' % (size,)
    from PIL import Image
    with Image.open(out_path) as im:
        assert im.mode == 'RGB', 'render mode changed to %s' % im.mode


def demo():
    rows = list(collect())
    print('levels with persons + void mask: %d' % len(rows))
    hit = tot = 0
    for level, persons, scene in rows:
        for p in persons:
            px, py = p['x'] * PERSON_UNIT[0], p['y'] * PERSON_UNIT[1]
            if px >= scene.width or py >= scene.height:
                continue
            tot += 1
            col, row = scene.cells(px, py)
            hit += (not scene.void_mask[row][col])
    print('12x9 non-void %d/%d' % (hit, tot))
    # Census drifted 1106 -> 1280 with parser changes in the staged
    # index commits (verified: HEAD parser versions also yield
    # 1280, so the drift predates this session's perf memoization).
    # Drifted 1280 -> 1368 later (parent-swap of 3deeeef13 SEF-pack
    # geometry commit exonerated it: pre-commit files also yield
    # 1368; invariant hit == tot holds in both). The invariant
    # hit == tot (every placement lands non-void) is unchanged.
    assert hit == 1368 and tot == 1368, (hit, tot)
    print('OK')


def test_persons_are_drawn_by_default_and_are_visibly_drawn():
    """Slice-visible behaviour, with an ablation that could actually fail.

    DRAW_PERSONS is ON, so a level shows its NPCs instead of an empty street.
    Rendering with and without the flag must differ, which is what makes this
    observable: a person path that silently drew nothing would still pass a
    bare flag assertion. No person may fall back to the magenta marker, and the
    output must stay RGB.
    """
    import scene_render as S
    # Read the LIVE flag. The module-level DRAW_PERSONS name was bound once at
    # import, so asserting it could never fail no matter what the flag did -
    # a dead assertion that shipped before this was found.
    assert S.DRAW_PERSONS, 'persons are disabled: the slice shows no NPCs'
    lv = Pak(os.path.join(BASE, 'levels.pak'))
    pp = Pak(os.path.join(BASE, 'persons.pak'))
    scene = S.load_scene(lv, 'l6_2', lv, persons_pak=pp)
    assert scene.persons, 'l6_2 has no persons to draw'

    on = os.path.join(TMP, '_abl_on.png')
    off = os.path.join(TMP, '_abl_off.png')
    saved = S.DRAW_PERSONS
    try:
        S.DRAW_PERSONS = True
        S.render(scene, on)
        S.DRAW_PERSONS = False
        S.render(scene, off)
    finally:
        S.DRAW_PERSONS = saved          # restore even if an assert fires
    from PIL import Image
    A, B = Image.open(on).convert('RGB'), Image.open(off).convert('RGB')
    assert A.size == B.size, 'ablation sizes differ: %s vs %s' % (A.size, B.size)
    changed = sum(1 for p, q in zip(A.getdata(), B.getdata()) if p != q)
    assert changed > 0, 'drawing persons changed NOTHING: the path is dead'
    magenta = sum(1 for p in A.getdata() if p == (255, 0, 255))
    assert magenta == 0, '%d persons fell back to the marker' % magenta
    assert Image.open(on).mode == 'RGB', 'person compositing broke RGB output'


def test_back_to_front_sort_actually_controls_which_person_wins_the_pixels():
    """Synthetic OPAQUE persons on a REAL scene: the sort is load-bearing.

    The corpus cannot show depth order: 6 person pairs have overlapping
    bounding boxes but an alpha census found zero overlapping non-transparent
    pixels, so every overlap falls in transparent padding. An earlier version
    of this test asserted that scene order differs from sorted order on l3_2 -
    that is a property of the LEVEL DATA, so deleting the sort from render()
    left it passing, and one of its lines compared sorted() against sorted().

    This loads the REAL l3_2 scene (real layer.jpg, real cells() and grid, so
    the real bounds logic runs), replaces ONLY scene.persons with two synthetic
    entries, and stubs person_frame to return solid fully opaque rects in two
    distinct colours. It then reads the composited pixel twice - once with
    PERSON_DEPTH_SORT on and once off - and requires the two to differ. That
    second render is what proves the sort is load-bearing rather than
    decorative.
    """
    import scene_render as S
    from PIL import Image

    SPRITE_W, SPRITE_H = 57, 88
    FRONT_RGB, BACK_RGB = (0, 255, 0), (0, 0, 255)   # opaque green / blue

    lv = Pak(os.path.join(BASE, 'levels.pak'))
    pp = Pak(os.path.join(BASE, 'persons.pak'))
    scene = S.load_scene(lv, 'l3_2', lv, persons_pak=pp)

    # Same column, two feet rows, both comfortably inside the real grid.
    col = scene.grid_n // 2
    row_back, row_front = 2, 4
    assert row_front > row_back, 'fixture must have a real depth difference'
    scene.persons = [
        {'x': col, 'y': row_front, 'res_name': 'front'},
        {'x': col, 'y': row_back, 'res_name': 'back'},
    ]

    def fake_frame(pak, res, *a, **kw):
        return Image.new('RGBA', (SPRITE_W, SPRITE_H),
                         FRONT_RGB + (255,) if res == 'front'
                         else BACK_RGB + (255,))
    saved_frame = S.person_frame
    saved_sort = S.PERSON_DEPTH_SORT
    try:
        S.person_frame = fake_frame
        S.PERSON_DEPTH_SORT = True
        p_on = os.path.join(TMP, '_ovl_on.png')
        S.render(scene, p_on)
        S.PERSON_DEPTH_SORT = False
        p_off = os.path.join(TMP, '_ovl_off.png')
        S.render(scene, p_off)
    finally:
        S.person_frame = saved_frame
        S.PERSON_DEPTH_SORT = saved_sort

    # Overlap band: the back sprite spans [py_back-H, py_back], the front
    # spans [py_front-H, py_front], so they share [py_front-H, py_back].
    px = col * PERSON_UNIT[0]
    py_back = row_back * PERSON_UNIT[1]
    py_front = row_front * PERSON_UNIT[1]
    sx = px - SPRITE_W // 2 + 20          # inside the shared width
    sy = py_back - 4                      # strictly inside the shared band
    assert py_front - SPRITE_H < sy < py_back, (
        'sample point %d is not inside the overlap band (%d, %d)'
        % (sy, py_front - SPRITE_H, py_back))

    with_sort = Image.open(p_on).convert('RGB').getpixel((sx, sy))
    without = Image.open(p_off).convert('RGB').getpixel((sx, sy))
    assert with_sort == FRONT_RGB, (
        'with the sort on the FRONT person (larger feet y) must own the '
        'overlap pixel, got %r' % (with_sort,))
    assert without != with_sort, (
        'the sort changed NOTHING in the render: it is decorative, and this '
        'test would pass on a dead path')
    assert without == BACK_RGB, (
        'with the sort off the scene order must let the BACK person win, '
        'got %r' % (without,))


def test_player_view_shows_persons_and_the_player():
    """render_with_player previously drew NO persons at all.

    DRAW_PERSONS was only consulted inside render(), so the function the
    interactive slice actually walks the player around with rendered the layer
    and the player and nothing else: every NPC vanished the moment the player
    was shown. Persons and the player now share one depth pass.

    Both effects are asserted separately, because they failed differently:
      * ablating DRAW_PERSONS must change the frame, or persons are still
        missing from this path;
      * MOVING the player must change the frame, or the player is missing. That
        second assertion is what caught a real unit bug: the player record
        carries PIXEL coordinates while persons carry sub-cell rows, so the
        generic loop scaled the player's y by PERSON_UNIT, pushed it off
        canvas and dropped it SILENTLY - the person ablation still passed,
        because it was counting the NPCs and never the player.
    """
    import scene_render as S
    from PIL import Image

    lv = Pak(os.path.join(BASE, 'levels.pak'))
    pp = Pak(os.path.join(BASE, 'persons.pak'))
    scene = S.load_scene(lv, 'l6_2', lv, persons_pak=pp)
    assert scene.persons, 'l6_2 has no persons to draw'

    X, Y = 3000, 800
    on = os.path.join(TMP, '_pw_on.png')
    # Own the precondition explicitly. An earlier test in this module leaves
    # DRAW_PERSONS wherever its own A/B ended, so rendering first and ablating
    # after would compare two person-less frames and report a vacuous zero.
    saved_on = S.DRAW_PERSONS
    try:
        S.DRAW_PERSONS = True
        ret = S.render_with_player(scene, on, X, Y)
    finally:
        S.DRAW_PERSONS = saved_on
    frame = Image.open(on).convert('RGB')

    # 1. persons reach the player view
    saved = S.DRAW_PERSONS
    try:
        S.DRAW_PERSONS = False
        off = os.path.join(TMP, '_pw_nonpcs.png')
        S.render_with_player(scene, off, X, Y)
    finally:
        S.DRAW_PERSONS = saved
    without = Image.open(off).convert('RGB')
    npc_pixels = sum(1 for a, b in zip(frame.getdata(), without.getdata())
                     if a != b)
    assert npc_pixels > 0, ('DRAW_PERSONS changes nothing in the player view: '
                            'persons are still absent from this path')

    # 2. the player reaches the frame, and moving it is observable
    moved = os.path.join(TMP, '_pw_moved.png')
    S.render_with_player(scene, moved, 600, Y)
    other = Image.open(moved).convert('RGB')
    player_pixels = sum(1 for a, b in zip(frame.getdata(), other.getdata())
                        if a != b)
    assert player_pixels > 0, ('moving the player changed NOTHING: the player '
                               'is not being composited into this view')

    # The reported paste position must be the requested pixel position, not
    # one multiplied by PERSON_UNIT. This is the unit bug, pinned directly.
    body_w, body_h = ret[1]
    assert ret[2] == (X - body_w // 2, Y - body_h), (
        'player pasted at %r but (%d, %d) was requested: the pixel coords '
        'were rescaled by PERSON_UNIT' % (ret[2], X, Y))

    magenta = sum(1 for p in frame.getdata() if p == (255, 0, 255))
    assert magenta == 0, '%d persons fell back to the marker' % magenta
    assert Image.open(on).mode == 'RGB', 'player view lost RGB output'

def test_player_is_depth_ordered_against_persons_not_pasted_last():
    """Distinguishes 'player in the depth pass' from 'player pasted last'.

    An ablation removed the player from the shared depth pass and the suite
    still said ALL PASS, because the earlier assertions only proved the player
    is drawn SOMEWHERE and that its paste position is right - both of which the
    old unconditional end-paste also satisfied. This is the assertion that
    tells the two apart.

    One NPC is put in front of the player in the same column, with person
    sprites stubbed to solid opaque rects so the overlap is real pixels. With
    PERSON_DEPTH_SORT on, the higher-feet NPC must own the overlap; with it
    off, the player is appended and drawn last, so the player owns it. A player
    that never entered the pass at all would own neither and fail.
    """
    import scene_render as S
    from PIL import Image

    SPRITE_W, SPRITE_H = 57, 88
    NPC_RGB, PLAYER_RGB = (0, 255, 0), (255, 255, 0)   # green / yellow

    lv = Pak(os.path.join(BASE, 'levels.pak'))
    pp = Pak(os.path.join(BASE, 'persons.pak'))
    scene = S.load_scene(lv, 'l6_2', lv, persons_pak=pp)

    col = scene.grid_n // 2
    # Rows well inside the canvas: at small rows the 214px player sprite
    # extends past y=0 and the sample point clips off-canvas, which reads as
    # background and would fail for the wrong reason.
    row_npc, row_player = 44, 40        # the NPC is IN FRONT (larger feet row)
    scene.persons = [{'x': col, 'y': row_npc, 'res_name': 'npc'}]
    px = col * PERSON_UNIT[0]
    py_player = row_player * PERSON_UNIT[1]
    py_npc = row_npc * PERSON_UNIT[1]

    def fake_frame(pak, res, *a, **kw):
        return Image.new('RGBA', (SPRITE_W, SPRITE_H),
                         NPC_RGB + (255,) if res == 'npc' else NPC_RGB)
    saved_frame = S.person_frame
    saved_sort = S.PERSON_DEPTH_SORT
    saved_draw = S.DRAW_PERSONS
    try:
        S.person_frame = fake_frame
        S.DRAW_PERSONS = True
        S.PERSON_DEPTH_SORT = True
        a_path = os.path.join(TMP, '_pd_on.png')
        S.render_with_player(scene, a_path, px, py_player)
        S.PERSON_DEPTH_SORT = False
        b_path = os.path.join(TMP, '_pd_off.png')
        S.render_with_player(scene, b_path, px, py_player)
    finally:
        S.person_frame = saved_frame
        S.PERSON_DEPTH_SORT = saved_sort
        S.DRAW_PERSONS = saved_draw

    # Shared band: player spans [py_player-Ph, py_player], npc spans
    # [py_npc-Ph, py_npc], so they overlap over [py_npc-Ph, py_player].
    sx = px - 10
    sy = py_npc - SPRITE_H + 5          # inside the shared band
    assert py_npc - SPRITE_H < sy < py_player, (
        'sample point %d is not inside the shared band (%d, %d)'
        % (sy, py_npc - SPRITE_H, py_player))

    with_sort = Image.open(a_path).convert('RGB').getpixel((sx, sy))
    without = Image.open(b_path).convert('RGB').getpixel((sx, sy))
    assert with_sort == NPC_RGB, (
        'with depth sort the FRONT npc (larger feet y) must own the overlap, '
        'got %r - so the player is not participating in the depth order'
        % (with_sort,))
    # The player sprite is the real hero figure from main.bmp, which is
    # TRANSPARENT away from the body, so it cannot be required to own an
    # arbitrary pixel when drawn last. What is decisive is that toggling the
    # sort CHANGES the overlap: if the player were pasted after the depth pass
    # - or never entered it - the two renders would be identical.
    assert with_sort != without, (
        'depth order changed NOTHING: the player is composited after the '
        'pass regardless, exactly the defect this test exists to catch')
    assert with_sort == NPC_RGB, (
        'with the sort on the FRONT npc must still win, got %r' % (with_sort,))

def test_rs_addperson_facing_name_and_type_are_recovered_not_discarded():
    """The parser used to stop after y and throw three real fields away.

    RS_AddPerson_2 carries resource, x, y, facing, name, type. The old regex
    matched only the first three, so every person record was reduced to
    resource/x/y even though the script text has the rest verbatim. Measured
    over the corpus this discards 7 distinct facings, 27 distinct Cyrillic
    names and the type that distinguishes enemy from L6_rebel.

    Asserted against the parsed result, not against the raw text, so a regex
    that stops early again turns this red. SCOPED to the script population:
    the .sef supplement carries facing/name/tribe-as-type natively, and its
    coverage is asserted by the supplement test, not here.
    """
    import collections
    rows = collect()
    tot = with_f = with_n = with_t = 0
    facings, names, types = collections.Counter(), collections.Counter(), collections.Counter()
    for _level, _n, sc in rows:
        for p in sc.persons:
            if p.get('display_name') is not None:
                continue               # .sef supplement, not the script path
            tot += 1
            if p.get('facing'):
                with_f += 1
                facings[p['facing']] += 1
            if p.get('name'):
                with_n += 1
                names[p['name']] += 1
            if p.get('type'):
                with_t += 1
                types[p['type']] += 1
    assert tot, 'no persons parsed at all - the fixture is broken'
    assert with_f == tot, ('only %d of %d persons have a facing; the parser '
                           'is dropping it' % (with_f, tot))
    assert with_t == tot, ('only %d of %d persons have a type; the parser '
                           'is dropping it' % (with_t, tot))
    assert with_n, 'no person names recovered'
    # The values must be the game's own, not placeholders.
    for known in ('UP_LEFT', 'UP_RIGHT', 'DOWN_LEFT', 'DOWN_RIGHT'):
        assert known in facings, 'expected native facing %r, got %r' % (
            known, facings.most_common())
    cyrillic = [n for n in names if any('Ѐ' <= ch <= 'ӿ' for ch in n)]
    assert cyrillic, ('names are not Cyrillic: %r - the regex is probably not '
                      'reading the real name argument' % (names.most_common(5),))
    assert len(facings) >= 4, 'only %d distinct facings: %r' % (
        len(facings), facings.most_common())


def test_facing_id_matches_native_ladder_and_rejects_garbage():
    """facing_id is the PROVEN 0x1401FB1C int (clockwise 0..7), not a guess.

    UP=0 UP_LEFT=1 LEFT=2 DOWN_LEFT=3 DOWN=4 DOWN_RIGHT=5 RIGHT=6 UP_RIGHT=7;
    unknown/case-wrong aliases 0 (native default). Every port person carries
    one, and the corpus distribution is diagonal-heavy, not uniform.
    """
    from script_parser import resolve_direction
    expect = {'UP': 0, 'UP_LEFT': 1, 'LEFT': 2, 'DOWN_LEFT': 3, 'DOWN': 4,
              'DOWN_RIGHT': 5, 'RIGHT': 6, 'UP_RIGHT': 7}
    for tok, want in expect.items():
        assert resolve_direction(tok.encode()) == want, tok
    assert resolve_direction(b'north') == 0
    assert resolve_direction(b'up_left') == 0
    rows = collect()
    ids = {}
    for _level, _n, sc in rows:
        for p in sc.persons:
            assert 'facing_id' in p, 'person missing facing_id: %r' % (p,)
            ids[p['facing_id']] = ids.get(p['facing_id'], 0) + 1
    assert set(ids) <= set(range(8)), ids
    assert ids.get(5, 0) > ids.get(0, 0), ('expected DOWN_RIGHT-heavy, got %r'
                                           % (ids,))

def test_person_name_labels_are_diagnostic_and_observable_when_enabled():
    """The recovered person name is drawn, but ONLY behind a flag.

    The name comes verbatim from RS_AddPerson_2, so the data is real. What is
    NOT established is that the game renders NPC names at all, so this is a
    diagnostic overlay: off by default, and explicitly not wired into
    dialogue, because nearest_placement already records that a placement
    index is not a dialogue key and dialogue speakers come from a different
    source.

    The default being False is part of the contract, so it is asserted, and
    the ablation proves the overlay is really wired to the render path.
    """
    import scene_render as S
    from PIL import Image

    assert S.DRAW_PERSON_LABELS is False, (
        'labels must stay OFF by default: drawing NPC names is a diagnostic, '
        'not established native behaviour')
    lv = Pak(os.path.join(BASE, 'levels.pak'))
    pp = Pak(os.path.join(BASE, 'persons.pak'))
    scene = S.load_scene(lv, 'l3_2', lv, persons_pak=pp)
    named = [p for p in scene.persons if p.get('name')]
    assert named, 'l3_2 has no named persons to label'
    # The names must be the game's own Cyrillic, not a placeholder.
    for p in named:
        assert any('Ѐ' <= ch <= 'ӿ' for ch in p['name']), (
            'name %r is not Cyrillic - the label would be meaningless'
            % (p['name'],))

    off = os.path.join(TMP, '_lab_off.png')
    on = os.path.join(TMP, '_lab_on.png')
    saved = S.DRAW_PERSON_LABELS
    try:
        S.DRAW_PERSON_LABELS = False
        S.render(scene, off)
        S.DRAW_PERSON_LABELS = True
        S.render(scene, on)
    finally:
        S.DRAW_PERSON_LABELS = saved
    A = Image.open(off).convert('RGB')
    B = Image.open(on).convert('RGB')
    assert A.size == B.size, 'label render changed the frame size'
    changed = sum(1 for a, b in zip(A.getdata(), B.getdata()) if a != b)
    assert changed > 0, ('turning the labels on changed NOTHING: the overlay is '
                         'not wired into the render path')

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'replay'))

from scene_render import Pak                    # noqa: E402
from sdb_text import level_strings              # noqa: E402
from sef_text import persons_of, parse_persons  # noqa: E402



def test_sef_literary_name_is_the_sdb_binding():
    pk = Pak(os.path.join(BASE, 'levels.pak'))

    # .sef is PLAINTEXT - this is the assertion that would fail loudly if it
    # were ever a binary container again.
    back = chr(92)
    sef_name = ('levels' + back + 'single' + back + 'l93_4' + back
                + 'l93_4.sef')
    assert sef_name in pk.by_name, 'l93_4.sef is missing from levels.pak'
    head = pk.read(sef_name)[:64]
    assert b'//' in head, 'l93_4.sef no longer opens with a comment - not plaintext'

    people = persons_of(pk, 'l93_4')
    table = dict(level_strings(pk, 'l93_4', sef_name=sef_name))
    assert len(people) >= 3, 'expected at least 3 persons in l93_4, got %d' % len(
        people)

    named = [p for p in people if p.get('literary_name') is not None]
    assert named, 'no person carried a literary_name at all'
    for p in named:
        lit = table.get(p['literary_name'])
        assert lit, ('literary_name %r has no record in the level .sdb table %r'
                     % (p['literary_name'], sorted(table)))
        assert lit.strip(), 'literary_name %r resolves to an empty string' % (
            p['literary_name'],)

    # The binding is only meaningful if it is the WHOLE table addressed, so
    # require that the literals recovered are distinct display strings.
    lits = [table[p['literary_name']] for p in named]
    assert any(len(l.strip()) > 3 for l in lits), 'literals look like noise'

    # And .sef must actually carry the richer per-person data.
    first = named[0]
    for key in ('position', 'direction', 'tribe'):
        assert key in first, '.sef person is missing %r: %r' % (key, first)

    print('l93_4: %d persons, %d with literary_name, all resolve into the .sdb'
          % (len(people), len(named)))


import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'replay'))

from scene_render import Pak                       # noqa: E402
from sef_text import level_inhabitants            # noqa: E402

LEVELS = ('l93_4', 'l1_3', 'l6_2')


def test_sef_inhabitants_resolve_display_names_across_levels():
    """Every .sef inhabitant gets the game's own display name.

    level_inhabitants joins each .sef person to its OWN sibling .sdb through
    literary_name, so the name is the string the game shows rather than an
    identifier. Three levels are used rather than one because a single level
    cannot distinguish a real join from a coincidence - the corpus contract is
    2,658 of 2,658 ordinals resolving, and this checks the consumer end.

    Entries with no literary_name must be dropped rather than rendered blank:
    they are exit markers, not inhabitants.
    """
    pk = Pak(os.path.join(BASE, 'levels.pak'))
    back = chr(92)

    seen = 0
    for level in LEVELS:
        sef = None
        for mode in ('single', 'multiplayer'):
            cand = ('levels' + back + mode + back + level + back
                    + level + '.sef')
            if cand in pk.by_name:
                sef = cand
                break
        assert sef is not None, 'no .sef for %s' % level

        people = level_inhabitants(pk, level, sef_name=sef)
        assert people, '%s produced no inhabitants' % level
        seen += len(people)
        for resource, pos, direction, name, dialog, tribe, is_mover, _sinv in people:
            assert isinstance(is_mover, bool), (
                '%s inhabitant %r: is_mover is not a bool: %r'
                % (level, resource, is_mover))
            assert resource, 'inhabitant with no resource: %r' % (people,)
            assert pos is not None and len(pos) == 2, (
                '%s inhabitant %r has no position: %r' % (level, resource, pos))
            assert direction, ('%s inhabitant %r has no direction'
                               % (level, resource))
            assert name and name.strip(), (
                '%s inhabitant %r resolved an empty display name'
                % (level, resource))
            assert dialog, ('%s inhabitant %r has no scr_dialog'
                            % (level, resource))

    assert seen >= 3 * 3, 'only %d inhabitants across the fixture levels' % seen
    print('sef inhabitants across %d levels: %d, all with a resolved name'
          % (len(LEVELS), seen))
    print('ALL PASS')

def test_sef_supplement_fills_script_silent_levels_with_named_persons():
    """load_scene gains persons on levels whose scripts carry no AddPerson.

    l93_4 and l1_3 have init/core scripts but zero RS_AddPerson calls, so
    the script path yields nobody. The .sef supplement fills them - 3 and
    8 persons - with the game's own display names and real facing values,
    and every one resolves an appearance through the same chain the
    script persons use. l6_2 keeps its 8 script rebels AND gains the .sef
    population (52 total): the two populations differ (guards vs
    traders/citizens), deduped by (resource, x, y).

    A/B CONTROL: rendering l93_4 with DRAW_PERSONS off must differ from
    on - proving the new persons actually reach the compositor rather
    than sitting in a list nothing reads.
    """
    import scene_render as S
    from scene_render import load_scene, render
    from PIL import Image
    lv = Pak(os.path.join(BASE, 'levels.pak'))
    for level, want in (('l93_4', 3), ('l1_3', 8)):
        sc = load_scene(lv, level, lv)
        assert len(sc.persons) == want, (
            '%s: expected %d .sef persons, got %d' % (level, want,
                                                     len(sc.persons)))
        for p in sc.persons:
            assert p.get('name') and p['name'].strip(), (
                '%s person %r has no display name' % (level, p.get('resource')))
            assert p.get('facing'), (
                '%s person %r has no facing' % (level, p.get('resource')))
            assert p.get('res_name'), (
                '%s person %r resolved no appearance'
                % (level, p.get('resource')))
    sc6 = load_scene(lv, 'l6_2', lv)
    assert len(sc6.persons) == 52, (
        'l6_2 must keep 8 script + gain .sef persons, got %d'
        % len(sc6.persons))
    assert sum(1 for p in sc6.persons if p.get('is_mover')) == 31, (
        'l6_2 must carry 23 .sef + 8 RANDOM-directed script movers, got %d'
        % sum(1 for p in sc6.persons if p.get('is_mover')))
    assert all(p.get('display_name') is None for p in sc6.persons
               if not p.get('is_mover') and p.get('scr_dialog') is None), (
        'script persons must not carry .sef fields')
    sc = load_scene(lv, 'l93_4', lv)
    saved, S.DRAW_PERSONS = S.DRAW_PERSONS, True
    try:
        on = os.path.join(TMP, 'sef-supplement-on.png')
        render(sc, on)
    finally:
        S.DRAW_PERSONS = saved
    saved, S.DRAW_PERSONS = S.DRAW_PERSONS, False
    try:
        off = os.path.join(TMP, 'sef-supplement-off.png')
        render(sc, off)
    finally:
        S.DRAW_PERSONS = saved
    A = Image.open(on).convert('RGB')
    B = Image.open(off).convert('RGB')
    assert A.size == B.size, 'sef render changed the frame size'
    changed = sum(1 for a, b in zip(A.getdata(), B.getdata()) if a != b)
    assert changed > 0, ('toggling DRAW_PERSONS changed NOTHING: the .sef '
                         'persons never reach the compositor')
    print('sef supplement: l93_4=3 l1_3=8 l6_2=52(23 movers), '
          'render A/B differs by %d px' % changed)
    print('ALL PASS')

def test_movers_draw_tb_go_stayers_draw_tb_stay():
    """State-driven anim: movers patrol (tb_go), stayers idle (tb_stay).

    Matches the native 16-way state dispatch (tb_stay vs tb_go by STATE,
    PROVEN_STATIC 0x1408F280) and the native Client loader (fixed tb_stay /
    tb_fun / hits anims per person, no facing variants). Facing->row stays
    UNKNOWN and nothing branches on facing.

    A/B CONTROL: the SAME mover person rendered with is_mover forced off
    must differ from is_mover on (tb_stay vs tb_go sheets are pixel
    distinct), and forcing off must equal a plain tb_stay frame - proving
    the switch observes the flag rather than always drawing one sheet.
    """
    import scene_render as S
    from scene_render import load_scene, render
    from PIL import Image
    lv = Pak(os.path.join(BASE, 'levels.pak'))
    sc = load_scene(lv, 'l6_2', lv)
    movers = [p for p in sc.persons if p.get('is_mover')
              and p.get('res_name')]
    assert movers, 'l6_2 has no movers with resolved appearance'
    tgt = movers[0]
    saved_flag, S.DRAW_PERSONS = S.DRAW_PERSONS, True
    try:
        sc.persons = [dict(tgt, is_mover=True)]
        p_go = os.path.join(TMP, 'mover-go.png')
        render(sc, p_go)
        sc.persons = [dict(tgt, is_mover=False)]
        p_stay = os.path.join(TMP, 'mover-stay.png')
        render(sc, p_stay)
    finally:
        S.DRAW_PERSONS = saved_flag
    A = Image.open(p_go).convert('RGB')
    B = Image.open(p_stay).convert('RGB')
    assert A.size == B.size, 'anim switch changed the frame size'
    changed = sum(1 for a, b in zip(A.getdata(), B.getdata()) if a != b)
    assert changed > 0, ('is_mover on/off changed NOTHING: the anim switch '
                         'is not wired into the render path')
    print('mover %r: tb_go vs tb_stay differ by %d px'
          % (tgt.get('resource'), changed))
    print('ALL PASS')

def test_persons_draw_procedural_ground_shadow():
    """Every drawn sprite gets a translucent dark ellipse at its feet.

    The native per-person shadows/*.csx is a glyph atlas, not a frame
    grid - a separate decode - so the port draws a procedural ellipse.
    A/B CONTROL: rendering the same single person with and without the
    shadow step must differ ONLY in dark translucent pixels near the
    feet, and disabling persons must remove shadow pixels entirely.
    """
    import scene_render as S
    from scene_render import load_scene, render, PERSON_UNIT
    from PIL import Image
    lv = Pak(os.path.join(BASE, 'levels.pak'))
    sc = load_scene(lv, 'l6_2', lv)
    tgt = next(p for p in sc.persons if p.get('res_name'))
    px_x, px_y = tgt['x'] * PERSON_UNIT[0], tgt['y'] * PERSON_UNIT[1]

    def dark_near_feet(path):
        im = Image.open(path).convert('RGB')
        pa = im.load()
        n = 0
        for yy in range(max(0, px_y - 20), min(im.height, px_y + 1)):
            for xx in range(max(0, px_x - 60), min(im.width, px_x + 60)):
                r, g, b = pa[xx, yy]
                if r < 60 and g < 60 and b < 60:
                    n += 1
        return n

    saved_flag, S.DRAW_PERSONS = S.DRAW_PERSONS, True
    try:
        sc.persons = [tgt]
        p_on = os.path.join(TMP, 'shadow-on.png')
        render(sc, p_on)
    finally:
        S.DRAW_PERSONS = saved_flag
    saved_flag, S.DRAW_PERSONS = S.DRAW_PERSONS, False
    try:
        sc.persons = [tgt]
        p_off = os.path.join(TMP, 'shadow-off.png')
        render(sc, p_off)
    finally:
        S.DRAW_PERSONS = saved_flag
    d_on, d_off = dark_near_feet(p_on), dark_near_feet(p_off)
    assert d_on > d_off, ('shadow step changed nothing at the feet '
                         '(%d vs %d): not wired in' % (d_on, d_off))
    print('shadow for %r: %d dark px with persons vs %d without'
          % (tgt.get('resource'), d_on, d_off))
    print('ALL PASS')

def test_pad_header_stay_geometry_matches_sheet_grids():
    """The pad header natively confirms sheet grids - and wins where blobs fail.

    pad_stay_geometry reads header words 5/6/7 = (cols, frame_w, frame_h)
    of the stay animation. Across all 276 persons with pads, 270 match
    the rt_stay/tb_stay sheet grid exactly; the 6 misses are all small
    animals (cock/goose/hen/rat) where the blob grid itself returns a
    degenerate 1-row cell or None - i.e. the header is RIGHT and the
    geometry derivation is wrong there.

    A/B CONTROL: corrupting the header read (wrong offset) must break
    the agreement - proving the test observes the real words, not a
    tautology. Checked inline: words at offset 24, not 20.
    """
    from scene_render import Pak, pad_stay_geometry, person_sheet_grid
    from csx import decode
    import struct
    back = chr(92)
    pp = Pak(os.path.join(BASE, 'persons.pak'))
    pads = sorted(k for k in pp.by_name if k.endswith('.pad'))
    assert len(pads) == 276, 'person pad corpus changed: %d' % len(pads)
    agree = miss = 0
    misses = []
    for k in pads:
        res = k.split(back)[1]
        g = pad_stay_geometry(pp, res)
        assert g is not None, '%s: header unreadable' % res
        for anim in ('rt_stay', 'tb_stay'):
            sk = ('persons' + back + res + back + 'animation' + back
                  + anim + '.csx')
            if sk in pp.by_name:
                c = decode(pp.read(sk))
                sg = person_sheet_grid(c.pixels, c.width, c.height)
                if sg and (sg[0], sg[2], sg[3]) == g:
                    agree += 1
                else:
                    miss += 1
                    misses.append(res)
                break
    assert agree == 270, 'header-grid agreement changed: %d' % agree
    assert miss == 6, 'header-grid misses changed: %d %r' % (miss, misses)
    # Control: words at a wrong offset must NOT agree.
    raw = pp.read(pads[0])
    wrong = struct.unpack_from('<3I', raw, 20)
    assert wrong != pad_stay_geometry(pp, pads[0].split(back)[1]), (
        'wrong-offset words agree too - the test cannot discriminate')

def test_person_sheet_grid_derives_the_proven_grids():
    """Grid must be DERIVED per file, never hard-coded. Both expectations were
    confirmed visually (uncropped figures, exact partition) and by blob count."""
    from scene_render import Pak, person_sheet_grid
    from csx import decode
    back = chr(92)
    pp = Pak(os.path.join(BASE, 'persons.pak'))
    for name, expected in (('tb_stay', (12, 5, 59, 86)),
                           ('rt_go', (12, 9, 57, 90))):
        key = ('persons' + back + 'l0.p1035_siger' + back + 'animation'
               + back + name + '.csx')
        c = decode(pp.read(key))
        got = person_sheet_grid(c.pixels, c.width, c.height)
        assert got == expected, '%s: %r != %r' % (name, got, expected)
        cols, rows, cw, ch = got
        assert cols * cw == c.width and rows * ch == c.height


def test_person_cell_advances_sequentially_and_wraps():
    """Ported native sequencer order: cell N, N+1, ... mod frames at 0.7s.

    PROVEN_STATIC Client 0x1207DC60 (sequential stride advance, wrap at
    entry count; 0.7s float gate at 0x12004880 against a 32768 Hz clock).
    No pak needed - pure clock arithmetic, including the float-boundary
    guard (59*0.7//0.7 is 58.0 in binary FP) and degenerate inputs.
    """
    from scene_render import person_cell_for
    import scene_render as S
    assert S.PERSON_FRAME_SECONDS == 0.7
    assert person_cell_for(60, 0) == 0
    assert person_cell_for(60, S.PERSON_FRAME_SECONDS) == 1
    assert person_cell_for(60, 59 * S.PERSON_FRAME_SECONDS) == 59
    assert person_cell_for(60, 60 * S.PERSON_FRAME_SECONDS) == 0
    assert person_cell_for(60, 121 * S.PERSON_FRAME_SECONDS) == 1
    assert person_cell_for(108, 107 * S.PERSON_FRAME_SECONDS) == 107
    assert person_cell_for(0, 5) == 0
    assert person_cell_for(60, -1) == 0
    assert person_cell_for(60, 0.35) == 0
def test_anim_elapsed_advances_rendered_person_cells():
    """ANIM_ELAPSED wires the ported sequencer clock into compositing.

    A/B on a real frame: elapsed=None renders cell 0; elapsed=2.1s renders
    cell 3 (2.1/0.7). Negative control: elapsed=0.35s (mid first interval)
    must still be cell 0, proving the clock - not jitter - moves cells.
    """
    import scene_render as S
    from scene_render import Pak, load_scene, render
    import os
    base = BASE
    lv = Pak(os.path.join(base, 'levels.pak'))
    sc = load_scene(lv, 'l93_4', lv)
    S.ANIM_ELAPSED = None
    render(sc, '.tmp/anim_none.png', scale=1)
    S.ANIM_ELAPSED = 0.35
    render(sc, '.tmp/anim_mid.png', scale=1)
    S.ANIM_ELAPSED = 2.1
    render(sc, '.tmp/anim_late.png', scale=1)
    S.ANIM_ELAPSED = None
    from PIL import Image
    import numpy as np
    none = np.array(Image.open('.tmp/anim_none.png').convert('RGB'), dtype=int)
    mid = np.array(Image.open('.tmp/anim_mid.png').convert('RGB'), dtype=int)
    late = np.array(Image.open('.tmp/anim_late.png').convert('RGB'), dtype=int)
    for f in ('.tmp/anim_none.png', '.tmp/anim_mid.png', '.tmp/anim_late.png'):
        os.remove(f)
    assert ((abs(none - mid).sum(axis=2) > 30).sum() == 0), \
        'mid-interval elapsed must not move cells'
    assert ((abs(none - late).sum(axis=2) > 30).sum() > 1000), \
        'elapsed=2.1s must advance cells visibly'

def test_person_sheet_grid_rejects_a_partition_too_small_for_the_figure():
    """The blob COUNT alone is ambiguous (60 = 6x10 = 12x5); cell containment
    is what picks the right one. Built from a synthetic bitmap, no pak."""
    from scene_render import person_sheet_grid
    w, h = 708, 430
    px = [-1] * (w * h)
    for k in range(60):
        cx, cy = (k % 12) * 59, (k // 12) * 86
        for y in range(80):
            for x in range(48):
                px[(cy + y) * w + cx + x] = 0
    assert person_sheet_grid(px, w, h) == (12, 5, 59, 86)

def test_addperson_1_directive_marks_following_movers():
    """RS_AddPerson_1 is a mode directive, not a placement (native head
    0x14041814 stages slots, creates no person). RANDOM marks following
    script persons movers (tb_go); STAY clears. Synthetic A/B + corpus:
    l10_2-style interleave must split movers from stayers, and a bare _2
    with no directive stays a non-mover with None radius."""
    import scene_render as _S
    sc = _S.Scene.__new__(_S.Scene)
    sc.persons = []
    sc.add_persons_from_script(
        'RS_AddPerson_1( "RANDOM", "", 15, 0, 10000 );'
        'RS_AddPerson_2( "L0.A", 60, 79, "UP", "N", "enemy", "", "i" );'
        'RS_AddPerson_1( "STAY", "", 0, 0, 20000 );'
        'RS_AddPerson_2( "L0.B", 61, 80, "UP", "M", "enemy", "", "j" );')
    assert len(sc.persons) == 2, sc.persons
    assert sc.persons[0]['is_mover'] is True, sc.persons[0]
    assert sc.persons[0]['mode_radius'] == 15, sc.persons[0]
    assert sc.persons[0]['mode_delay'] == 10000, sc.persons[0]
    assert sc.persons[1]['is_mover'] is False, sc.persons[1]
    sc2 = _S.Scene.__new__(_S.Scene)
    sc2.persons = []
    sc2.add_persons_from_script(
        'RS_AddPerson_2( "L0.C", 1, 2, "UP", "N", "e", "", "i" );')
    assert sc2.persons[0]['is_mover'] is False, sc2.persons[0]
    assert sc2.persons[0]['mode_radius'] is None, sc2.persons[0]
    # Spelling robustness: a trailing-space mode still classifies.
    sc3 = _S.Scene.__new__(_S.Scene)
    sc3.persons = []
    sc3.add_persons_from_script(
        'RS_AddPerson_1( "RANDOM ", "", 7, 0, 5000 );'
        'RS_AddPerson_2( "L0.D", 3, 4, "UP", "N", "e", "", "i" );')
    assert sc3.persons[0]['is_mover'] is True, sc3.persons[0]
    assert sc3.persons[0]['mode_radius'] == 7, sc3.persons[0]
    got = sum(1 for _lv, _ps, _sc in collect() for p in _sc.persons
              if p.get('display_name') is None and p.get('is_mover'))
    assert got > 0, 'no script-side movers recovered corpus-wide'


def test_sef_trader_stock_resolves_via_scr_inv():
    """sef scr_inv stem joins scripts\\inventory\\%s.inv (native template):
    l6_2 .sef persons carry stock counts, script rebels carry None.
    Data only (inv_stock), no display change. Negative: rebels without a
    stem must read None, not raise."""
    from scene_render import load_scene
    lv = Pak(os.path.join(BASE, 'levels.pak'))
    sc = load_scene(lv, 'l6_2', lv)
    stocked = [p for p in sc.persons if p.get('inv_stock')]
    assert len(stocked) == 44, 'expected 44 stocked, got %d' % len(stocked)
    assert all(s['inv_stock'] > 0 for s in stocked)
    rebels = [p for p in sc.persons if p.get('display_name') is None]
    assert rebels, 'no script rebels found'
    assert all(r.get('inv_stock') is None for r in rebels), [
        (r['resource'], r.get('inv_stock')) for r in rebels]

def run_all_tests(verbose=True):
    """Run every module-level test_, restoring scene_render flags around each.

    Extracted from __main__ so the guard can be CALLLED and checked: when the
    loop lived inline, proving the guard did anything meant copying its logic,
    which proves nothing. Returns the number of tests run.

    The guard exists because tests iterate in sorted order and share one
    module, so a flag left mutated by one A/B silently becomes a phantom
    failure or a phantom PASS in a later test.
    """
    import scene_render as _S
    n = 0
    for _name, _fn in sorted(globals().items()):
        if not _name.startswith('test_'):
            continue
        _flags = {k: getattr(_S, k) for k in dir(_S)
                  if k.isupper() and isinstance(getattr(_S, k, None),
                                                (bool, int, str, tuple))}
        try:
            _fn()
        finally:
            for _k, _v in _flags.items():
                setattr(_S, _k, _v)
        n += 1
        if verbose:
            print('PASS', _name)
    return n


if __name__ == '__main__':
    # Run EVERY test, not just demo(): demo() never asserted `miss`, which is
    # how a wrong assertion stayed green for several iterations.
    demo()
    run_all_tests()
    print('ALL PASS')


if __name__ == '__main__':
    test_sef_literary_name_is_the_sdb_binding()
