"""Render a GoldenLand 2 level from archived data.

Pipeline (all links evidenced in AUTONOMOUS_RE_STATE.md):
    levels.pak -> levels/lvl/<level>.lvl   block walk, exact closure
      BLK_MPSZ -> (W, H)                   lightmap dimensions
      BLK_MHDR -> cols x rows macro-cell grid, 24x18 sub-cells each, where
                   cols = ceil(W/24) and rows = ceil(H/18) (175/175 levels).
                   NOT n x n - that form held for only 99/175 and l1_3 is
                   square by coincidence, which is how the error survived.
      BLK_MDSC -> placements [f0 flag][f1 id][f2 x][f3 y]
    levels/pack/<level>/bitmaps/layer.jpg  the baked scene, exactly W x H

A placement at (f2, f3) addresses pixel (f2, f3) of layer.jpg.

Stdlib + Pillow only.
"""
import io
import os
import struct
import re
import sys
_REPLAY_DIR = os.path.dirname(os.path.abspath(__file__))
if _REPLAY_DIR not in sys.path:
    sys.path.insert(0, _REPLAY_DIR)
from host_data import pak_data_dir

from lvl_reader import Level
from pak_reader import Pak

SUB_X, SUB_Y = 24, 18

# --- persons: DRAWN BY DEFAULT; frame order and timing remain UNKNOWN -------
# RS_AddPerson_N in a level's OWN init.scr/core.scr carries
# (resource, x, y, facing, name, type). The x/y unit is STRONG_INFERENCE from
# corpus evidence, NOT native proof: 12x9 is the UNIQUE scale at which all 66
# in-bounds persons across 29 levels land on a non-void cell of their own map
# (1x1 71.6%, 6x6 83.3%, 8x6 89.4%, 12x9 100%, 18x12 90.7%, 24x18 86.4%).
# 24x18 px is REFUTED. The 12x9 unit stays STRONG_INFERENCE - drawing by default
# does not promote it to proven. DRAW_PERSONS is ON: persons are real level content and
# a slice with no NPCs in it is not the game. What remains UNKNOWN is ONLY the
# frame order and timing, and that is already isolated to PERSON_ANIM and
# PERSON_CELL below, so drawing cell 0 of tb_stay is a visible placeholder
# rather than a claim. Both constants stay switchable and the render path
# consults them, so any change is observable in the output, not promised.
PERSON_UNIT = (12, 9)

# Native hero footprint (pairStruct template list, RL_5 live): 3x3 cells
# around the control cell. Collision is tested on the CONTROL cell only;
# footprint cells are tested against occupancy (pass_grid), not collision
# (pathfind._expand_round). Kept for occupancy consumers; walk Player
# admission is center-cell (see Player._blocked_native).
HERO_FOOTPRINT = tuple((dx, dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1))
DRAW_PERSONS = True
# Back-to-front compositing by feet row. STRONG_INFERENCE, not native proof:
# the native z-order for persons is not recovered, but feet-row order is the
# standard for this genre and is what makes occlusion plausible. A named
# switchable constant, not an inline sorted(), so a later iteration can flip
# it and read the diff off the output. Stable sort, so two persons on the
# SAME row keep their scene order; which of them stands in front is UNKNOWN.
PERSON_DEPTH_SORT = True
# The player figure is drawn whenever render_with_player is called, even on a
# level with no persons. Kept as a named switch so it stays observable.
_PLAYER_ALWAYS = True
# DIAGNOSTIC ONLY, OFF by default. Draws the person name recovered from
# RS_AddPerson_2 next to each NPC. This is a debugging aid, NOT the game's NPC
# labelling: no native evidence says the game renders these names, and it is
# deliberately NOT wired into dialogue. nearest_placement already records that
# a placement index is not a dialogue key, and dialogue speakers come from a
# different source, so binding a name to a speaker here would be a guess.
# A named switch so turning it on is observable in the output.
DRAW_PERSON_LABELS = False
PERSON_MARK = (255, 0, 255)
LABEL_MARK = (255, 255, 0)
FF = 0xFFFFFFFF


class Scene:
    def __init__(self, name, lightmap):
        self.name = name
        self.width, self.height = lightmap
        self.grid_n = 0
        self.placements = []
        # Set by travel.load_destination_scene when the target .sef contains
        # the exact named points_entrance record; values remain native cell
        # inputs and direction enum, not viewer-pixel coordinates.
        self.entry_point = None
        # Door collision layer (native Server setter semantics);
        # built by _load_scene_uncached when the level resolves.
        # Cloned per _scene_copy shell: door state is per-scene
        # mutable and must never leak across cached scene copies.
        self.door_layer = None

        # --- persons (SWITCHABLE EXPERIMENT, not a proven default) ---
        # RS_AddPerson_N in a level's OWN init.scr/core.scr carries
        # (resource, x, y, facing, name, type). The x/y unit is STRONG_INFERENCE,
        # not native proof: 12x9 is the UNIQUE scale at which all 618 in-bounds
        # persons across 82 levels land on a non-void cell of their own map
        # (1x1 71.6%, 6x6 83.3%, 8x6 89.4%, 12x9 100%, 18x12 90.7%,
        # 24x18 86.4% - measured on the script population; the .sef
        # supplement shares the frame, miss stays 0 over 618). 24x18 px is
        # REFUTED. Kept behind a flag per charter:
        # unresolved behaviour stays diagnostic.
        self.persons = []
        # Script keys that do not exist are NORMAL (core.scr is rare); only an
        # actual read/decode failure belongs in persons_failed. Keeping them apart
        # stops the diagnostic from reading as alarming noise nobody checks.
        self.persons_absent = []
        self.persons_failed = []

    # RS_AddPerson_N("resource", x, y, "FACING", "name", "type", ...)
    # RS_AddPerson_2 carries SIX string args: resource, x, y, facing, name,
    # type, then more. The old regex stopped after y and silently DISCARDED
    # facing, name and type - real data the game uses. Measured across the
    # corpus: 77 calls, 7 distinct facings, 36 distinct names, types like
    # enemy and L6_rebel. Optional tail so a shorter call still parses.
    PERSON_RE = re.compile(
        r'RS_AddPerson_(\d)\s*\(\s*"([^"]*)"\s*,\s*(-?\d+)\s*,\s*(-?\d+)'
        r'(?:\s*,\s*"([^"]*)")?(?:\s*,\s*"([^"]*)")?(?:\s*,\s*"([^"]*)")?')

    # RS_AddPerson_1 is a MODE directive (PROVEN_STATIC head 0x14041814
    # stages slots, creates no person): ("STAY"|"RANDOM", "", radius, 0,
    # delay). 21 forms corpus-wide; RANDOM ~ .sef route_type RANDOM_RADIUS.
    DIRECTIVE_RE = re.compile(
        r'RS_AddPerson_1\s*\(\s*"([^"]*)"\s*,\s*"([^"]*)"\s*,\s*(-?\d+)'
        r'\s*,\s*(-?\d+)\s*,\s*(-?\d+)\s*\)')
    def add_persons_from_script(self, text):
        """Parse a level script's RS_AddPerson_N calls into scene.persons.

        Coordinates are stored RAW (unscaled) so a regression can observe any
        change to the scale.
        """
        # Mode directive state: the last RS_AddPerson_1 before each _2.
        # RANDOM marks following persons movers (tb_go); STAY clears.
        # Match objects are kept (no re-search); PERSON_RE cannot match _1
        # text anyway ("" never matches -?\d+), so spans never overlap.
        _spans = [(m.start(), None, m) for m in
                  self.PERSON_RE.finditer(text)]
        for m in self.DIRECTIVE_RE.finditer(text):
            _spans.append((m.start(), (m.group(1).strip().upper(),
                                       int(m.group(3)), int(m.group(5))),
                           None))
        _spans.sort()
        _mode = None
        for _s, _d, _m in _spans:
            if _m is None:
                _mode = _d
                continue
            m = _m
            from script_parser import resolve_direction as _resolve_dir
            _facing = m.group(5)
            self.persons.append({'resource': m.group(2),
                                 'x': int(m.group(3)),
                                 'y': int(m.group(4)),
                                 # Recovered, not inferred: the script text
                                 # carries these verbatim. Which sprite cell
                                 # a facing maps to is still UNKNOWN, so
                                 # nothing in the renderer branches on it yet.
                                 'facing': _facing,
                                 # Native int (PROVEN 0x1401FB1C ladder,
                                 # called at AddPerson_2+0xF5): observable,
                                 # no row mapping invented.
                                 'facing_id': _resolve_dir(
                                     _facing.encode('ascii', 'replace')),
                                 'name': m.group(6),
                                 'type': m.group(7),
                                 'is_mover': bool(_mode) and _mode[0] == 'RANDOM',
                                 'mode_radius': _mode[1] if _mode else None,
                                 'mode_delay': _mode[2] if _mode else None})
        return self.persons

    RES_NAME_RE = re.compile(r'res_name\s*:\s*"([^"]*)"')

    def resolve_person_appearance(self, scripts_pak, persons_pak, person_id):
        """Two-hop lookup: person id -> scripts\\persons\\<id>.scr -> res_name
        -> persons\\<res_name.lower()>\\

        Returns the res_name, or None when the id has no person definition.
        Defensive by contract: a missing key records into persons_absent and
        returns None - it must never let Pak.read raise KeyError, because spawn
        directives and other non-person tokens can reach here.
        """
        back = chr(92)
        key = ('scripts' + back + 'persons' + back
               + person_id.lower() + '.scr')
        if key not in scripts_pak.by_name:
            self.persons_absent.append(('appearance', person_id))
            return None
        text = scripts_pak.read(key).decode('cp1251', 'replace')
        m = self.RES_NAME_RE.search(text)
        if not m:
            self.persons_absent.append(('no_res_name', person_id))
            return None
        res = m.group(1).lower()
        prefix = 'persons' + back + res + back
        files = [e.name for e in persons_pak.entries
                 if e.name.lower().startswith(prefix + 'animation' + back)]
        if not files:
            self.persons_absent.append(('no_animation', person_id + '->' + res))
            return None
        return res

    def cells(self, x, y):
        """Macro-cell containing sub-cell (x, y)."""
        return (x // SUB_X, y // SUB_Y)


    def solid(self, cx, cy):
        """True when all 4 sub-cells of tile (cx, cy) are statically
        blocked under the native MHDR bit (builder FUN_00426490 +
        test FUN_00426234 param 0x100; see replay/tile_grid.py).
        The earlier 'not established' verdict used a row-major tile
        read; MHDR file order is column-major (tx*rows+ty), proven
        by exact reproduction of the RL_5 native fixture patch.
        Raises when the level carries no MHDR payload."""
        data = getattr(self, 'mhdr_data', None)
        if not data:
            raise NotImplementedError('cell walkability needs BLK_MHDR')
        rows = self.grid_rows
        dword0 = struct.unpack_from('<I', data, 8 + (cx * rows + cy) * 24)[0]
        return (dword0 & 0xF00) == 0xF00

    def cell_blocked(self, cx, cy):
        """Native static collision bit for one 12x9px cell."""
        data = getattr(self, 'mhdr_data', None)
        if not data:
            raise NotImplementedError('cell walkability needs BLK_MHDR')
        if not (0 <= cx < 2 * self.grid_n and 0 <= cy < 2 * self.grid_rows):
            return True
        dword0 = struct.unpack_from(
            '<I', data, 8 + ((cx // 2) * self.grid_rows + (cy // 2)) * 24)[0]
        return bool(dword0 & (0x100 << ((cy & 1) * 2 + (cx & 1))))


class Player:
    """Player position on the decoded background.

    Walk-mode collision contract (placed_terminal/walk_admission
    anchors and checkpoint fixtures were proven under this
    predicate): the layer.jpg void mask. The native MHDR static
    bit (Scene.cell_blocked) and door layer (scene.door_layer)
    are stricter/different and are available to consumers that
    opt in explicitly; switching Player to them requires
    re-deriving walk anchors under the native predicate (named
    follow-up, not done silently). See battery triage
    evidence/passability-battery-triage-20261216.json.
    """

    STEP = SUB_X // 2

    def __init__(self, scene, x, y, native=False):
        self.scene = scene
        self.x, self.y = x, y
        # Opt-in native admission (center + HERO_FOOTPRINT cells via the
        # scene door layer / MHDR static bit). Default False keeps the
        # void-mask contract every walk anchor/checkpoint was proven under.
        self.native = native

    def _blocked_native(self, x, y):
        # Native admission (FUN_140100d8 twin, pathfind._expand_round):
        # the CONTROL cell (cand0) is tested against the collision
        # bitfield; footprint cells are tested against OCCUPANCY only
        # (pass_grid), never against collision. Walk Player carries no
        # occupancy grid (same scope as the void-mask contract), so
        # footprint cells impose no constraint here.
        cx, cy = x // PERSON_UNIT[0], y // PERSON_UNIT[1]
        doors = getattr(self.scene, 'door_layer', None)
        if doors is not None:
            return doors.blocked(cx, cy)
        return self.scene.cell_blocked(cx, cy)

    def blocked(self, x, y):
        if self.native:
            return self._blocked_native(x, y)
        """True when the player FOOTPRINT leaves the level.

        The sprite is 147x214 px but a macro-cell is only 24x18, so testing the
        single anchor cell lets the body hang over void. Every cell the body
        box covers is tested instead.

        The void mask is derived from layer.jpg itself: a macro-cell whose
        centre sample is at or below VOID_LUM (2.0) is black surround. Bin
        counts for l1_3: 12712 cells mean exactly 0.0, 329 more fall in
        (0, 2.0], and 4257 fall in (2.0, 8.0]. Rendering those two bands
        shows the (0, 2.0] cells are edge fringe only and the (2.0, 8.0]
        cells are interior floor, so the threshold is not clipping it.
        """
        x0, y0 = x - PLAYER_W // 2, y - PLAYER_H
        x1, y1 = x + PLAYER_W // 2, y
        if x0 < 0 or y0 < 0 or x1 >= self.scene.width or y1 >= self.scene.height:
            return True
        if self.scene.void_mask is None:
            return False
        for cy in range(y0 // SUB_Y, y1 // SUB_Y + 1):
            row = self.scene.void_mask[cy]
            for cx in range(x0 // SUB_X, x1 // SUB_X + 1):
                if row[cx]:
                    return True
        return False

    def step(self, dx, dy):
        """Move one step, axis by axis, refusing out-of-frame positions.

        Native mode steps cell-aligned (PERSON_UNIT), matching the
        native cell-grid executor; intermediate unaligned px samples
        would test footprint sets the native mover never occupies.
        A native diagonal step moves both axes atomically onto the
        destination cell (control-cell admission only): live L1_3
        sampling shows direct diagonal cell transitions, including
        corner squeezes where both orthogonal neighbours are blocked
        (native _expand_round has no corner rule).
        """
        if self.native and dx and dy:
            nx = self.x + dx * PERSON_UNIT[0]
            ny = self.y + dy * PERSON_UNIT[1]
            if self.blocked(nx, ny):
                return []
            self.x, self.y = nx, ny
            return [(nx, ny)]
        sx, sy = PERSON_UNIT if self.native else (self.STEP, self.STEP)
        moved = []
        for ax, ay in ((dx, 0), (0, dy)):
            if not ax and not ay:
                continue
            nx, ny = self.x + ax * sx, self.y + ay * sy
            if not self.blocked(nx, ny):
                self.x, self.y = nx, ny
                moved.append((self.x, self.y))
        return moved




_APPEARANCE_PAKS = None




def _appearance_paks():
    """Open (once) the paks needed to resolve person appearance.

    persons.pak is ~327 MB and Pak.__init__ reads the whole file, so this is
    memoized: load_scene runs once per level and would otherwise re-read
    hundreds of megabytes per call.
    """
    global _APPEARANCE_PAKS
    if _APPEARANCE_PAKS is None:
        data = pak_data_dir()
        _APPEARANCE_PAKS = (Pak(os.path.join(data, 'scripts.pak')),
                            Pak(os.path.join(data, 'persons.pak')))
    return _APPEARANCE_PAKS

def pad_grid(pak, res_name, width, height):
    """Grid derived DIRECTLY from the .pad, or None.

    The pad header is authoritative for frames, not a hint:
      u16 @52 == frame_count * 8      (validated corpus-wide, 254/272)
      u32 @24 == columns              (12 for humans, 16 for small animals)
    so rows = frames / cols, and the cell is width/cols by height/rows.
    No blob counting and no enumeration are involved. Derived this way the grid
    is valid for 268 of 276 tb_stay persons; the blob helper alone got 4 of
    those wrong (returning None, or a degenerate 185px-tall cell).
    """
    import struct
    back = chr(92)
    key = 'persons' + back + res_name + back + res_name + '.pad'
    if key not in pak.by_name:
        return None
    raw = pak.read(key)
    if len(raw) < 54 or raw[:4] != b'PAD ':
        return None
    cols = struct.unpack_from('<I', raw, 24)[0]     # u32[5]
    frames = struct.unpack_from('<H', raw, 52)[0] // 8
    if not (cols and frames and frames % cols == 0 and width % cols == 0):
        return None
    rows = frames // cols
    if not rows or height % rows:
        return None
    return cols, rows, width // cols, height // rows


# Global .pad action-flag -> animation-sheet map. Locomotion flags
# (rt_stay/rt_go/tb_stay/tb_go) were the original four; combat flags
# bound 2026-12-14 by exact sheet-geometry matches on two families
# (Zemfira 7/7, Siger 11/11 records): 2 rt_fun, 8 tb_fun, 64 cast,
# 128 suffer, 256 die, 1024 ss_attack, 65536 hits0, 131072 hits1.
ANIM_ACTION = {'rt_stay': 0x1, 'rt_fun': 0x2, 'tb_stay': 0x4,
               'tb_fun': 0x8, 'tb_go': 0x10, 'rt_go': 0x20,
               'cast': 0x40, 'suffer': 0x80, 'die': 0x100,
               'ss_attack': 0x400, 'hits0': 0x10000, 'hits1': 0x20000,
               'hits2': 0x40000, 'hits3': 0x80000}


def pad_record(pak, res_name, anim):
    """(cols, rows, frame_w, frame_h, duration_ms) for one ANIMATION.

    Walks the .pad per-action records (action flag, record size, duration,
    frame count, frame w/h, anchor, movement, hotspot table) and returns
    the record matching anim's action flag. Row count comes from the
    record's own hotspot table (table_size / 8 / frame_count) - idle
    sheets carry 5 direction rows, movement sheets 9.

    This replaces the per-person scalar reads: u32[5]/u16@52 describe only
    the FIRST block, so applied to another animation they are actively
    wrong (88 scalar disagreements across the corpus, e.g. tb_go read as
    (12,5,43,117) instead of (12,9,43,65)). The record walk is exact on
    912/912 shipped animation atlases: width == n * frame_w and
    height == rows * frame_h everywhere.
    """
    import struct
    back = chr(92)
    action = ANIM_ACTION.get(anim)
    if action is None:
        return None
    key = 'persons' + back + res_name + back + res_name + '.pad'
    if key not in pak.by_name:
        return None
    raw = pak.read(key)
    if len(raw) < 16 or raw[:4] != b'PAD ':
        return None
    end = struct.unpack_from('<I', raw, 4)[0]
    if end > len(raw):
        return None
    off = 12
    while off < end:
        if off + 44 > end:
            return None
        got, size = struct.unpack_from('<2I', raw, off)
        if size < 40 or off + 4 + size > end:
            return None
        if got == action:
            dur, n, w, h = struct.unpack_from('<4I', raw, off + 8)
            tsz = struct.unpack_from('<I', raw, off + 40)[0]
            if not n or not w or not h:
                return None
            rows = tsz // 8 // n
            if not rows:
                return None
            return n, rows, w, h, dur
        off += 4 + size
    return None


def person_sheet_grid(pixels, width, height, min_area=200,
                      pad_cols=None):
    """Derive (cols, rows, cell_w, cell_h) for a person CSX sprite sheet.

    CSX carries NO frame field, so the grid is a consumer convention and must be
    derived per file - frame width and row count both vary between animations
    (tb_stay is 12x5 of 59x86, rt_go is 12x9 of 57x90). Counting opaque
    connected components gives the figure count directly; divisor guessing
    produced three wrong answers in a row here, so it is not relied on.

    The blob COUNT alone is not enough: 60 factors as 6x10 as well as 12x5. The
    extra constraint is that a cell must be able to CONTAIN the largest blob,
    which rejects 6x10 (118x43 cannot hold a 48x80 figure) and 18x6 (38x135 is
    too narrow). Returns None when no exact partition satisfies both.
    """
    opaque = [[pixels[y * width + x] != -1 for x in range(width)]
              for y in range(height)]
    seen = [[False] * width for _ in range(height)]
    count = 0
    max_w = max_h = 0
    blobs = []
    for y0 in range(height):
        for x0 in range(width):
            if not opaque[y0][x0] or seen[y0][x0]:
                continue
            seen[y0][x0] = True
            stack = [(x0, y0)]
            xs = []
            ys = []
            while stack:
                x, y = stack.pop()
                xs.append(x)
                ys.append(y)
                for dx in (-1, 0, 1):
                    for dy in (-1, 0, 1):
                        nx, ny = x + dx, y + dy
                        if (0 <= nx < width and 0 <= ny < height
                                and opaque[ny][nx] and not seen[ny][nx]):
                            seen[ny][nx] = True
                            stack.append((nx, ny))
            if len(xs) >= min_area:
                count += 1
                max_w = max(max_w, max(xs) - min(xs) + 1)
                max_h = max(max_h, max(ys) - min(ys) + 1)
                blobs.append((min(xs), min(ys), max(xs), max(ys)))
    if not count:
        return None
    # Blob COUNT OVER-COUNTS FRAMES: a figure holding a detached weapon or
    # shield yields two components, so count is not a frame count and the
    # constraint "count % cols == 0" is simply WRONG - it discards the correct
    # grid for exactly the sheets that need it. The spatial containment of each
    # blob inside a single cell is the reliable constraint instead: a detached
    # part that straddles a cell boundary is impossible in a real sheet.
    # pad_cols, when supplied from the .pad header, is the native column count
    # for THIS sheet's animation and is preferred over the blob count: blobs
    # over-count frames (a detached weapon is a second component), so the two
    # disagree exactly on split-figure sheets. Only trusted when it divides the
    # width, which is what makes it applicable to this sheet at all.
    pinned = pad_cols if (pad_cols and width % pad_cols == 0) else None

    def _enumerate(only_cols):
        out = []
        for cols in ([only_cols] if only_cols else range(1, width + 1)):
            if width % cols:
                continue
            cw = width // cols
            if cw < max_w:
                continue
            for rows in range(1, height + 1):
                if height % rows or cols * rows > count or cols * rows < 1:
                    continue
                ch = height // rows
                if ch < max_h:
                    continue
                cells = [[0] * cols for _ in range(rows)]
                split = False
                for bx0, by0, bx1, by1 in blobs:
                    cx0, cx1 = bx0 // cw, bx1 // cw
                    cy0, cy1 = by0 // ch, by1 // ch
                    if cx0 != cx1 or cy0 != cy1:   # blob crosses a cell boundary
                        split = True
                        break
                    cells[cy0][cx0] += 1
                if split or any(c == 0 for row in cells for c in row):
                    continue      # a real sheet has a figure in EVERY cell
                out.append((cols, rows, cw, ch))
        out.sort(key=lambda g: (g[0], g[1]), reverse=True)
        return out

    # The pad column count is a PREFERENCE, not a restriction: try it first and
    # fall back to the blob enumeration if no partition satisfies the spatial
    # constraints. Restricting outright turned 7 wrong grids into 7 no-grids,
    # a net loss of renderable persons, so a preference is strictly better.
    cands = _enumerate(pinned) or _enumerate(None)
    return cands[0] if cands else None


# Which animation to draw, and which cell within it. BOTH ARE PLACEHOLDERS:
# frame order, direction and timing come from the undecoded .pad, so this is a
# named default that is visibly labelled, NOT native ground truth.
PERSON_ANIM = 'tb_stay'
PERSON_CELL = 0
ANIM_ELAPSED = None
# Native frame pacing (PROVEN_STATIC: Client 0x1207DC60 sequencer advances
# the frame index sequentially with stride multiply and wrap; 0x12004880
# gates on a seconds float, 0.7 pushed at 0x1207DCDD, against a 32768 Hz
# tick clock x 3.0518e-05). The renderer stays deterministic (PERSON_CELL),
# so this pure function is the ported clock-surface for animated consumers.
PERSON_FRAME_SECONDS = 0.7


def person_cell_for(frame_count, elapsed):
    """Sequential cell index at `elapsed` seconds, wrapping at frame_count.

    Matches the native order (cell N, N+1, ... mod frames); the 3-count in
    the sequencer paces multi-stage transitions, not the per-frame step,
    so the port steps one cell per PERSON_FRAME_SECONDS.
    """
    if not frame_count or elapsed < 0:
        return 0
    # 1e-9 absorbs float error at exact multiples (59*0.7//0.7 is 58.0
    # in binary floating point); mid-interval values are unaffected.
    return int(elapsed / PERSON_FRAME_SECONDS + 1e-9) % frame_count

def pad_cols(pak, res_name):
    """Native column count from persons/<res>/<res>.pad u32[5], or None.

    The .pad header carries a column count that agrees with the blob-derived
    grid on 253/268 tb_stay sheets and disagrees only where a figure splits into
    several components. It is NOT universal across every animation sheet, so it
    is used only for the animation it describes and only when it divides width.
    """
    import struct
    back = chr(92)
    key = 'persons' + back + res_name + back + res_name + '.pad'
    if key not in pak.by_name:
        return None
    raw = pak.read(key)
    if len(raw) < 28 or raw[:4] != b'PAD ':
        return None
    return struct.unpack_from('<I', raw, 24)[0]   # u32[5], not u32[4]


def pad_stay_geometry(pak, res_name):
    """(cols, frame_w, frame_h) of the person's STAY animation from the pad.

    The 13-word header carries the stay-anim grid at words 5/6/7
    (PROVEN_STATIC: Client 0x1207DB14-adjacent header walk; exact match on
    rt_stay grids 3/3 probed persons). Independent of the per-action
    record walk (pad_record) and of blob geometry: a native cross-check.
    Returns None when the file is absent or short.
    """
    import struct
    back = chr(92)
    key = 'persons' + back + res_name + back + res_name + '.pad'
    if key not in pak.by_name:
        return None
    raw = pak.read(key)
    if len(raw) < 56 or raw[:4] != b'PAD ':
        return None
    return struct.unpack_from('<3I', raw, 24)

def person_grid(pak, res_name, anim, sheet):
    """The one place a person sheet grid is chosen. Both the renderer and the
    tests call this, so a change to the selection cannot leave the frozen
    corpus contract green while the renderer behaves differently.

    The .pad per-action RECORD is authoritative: it carries this animation's
    own frame count, frame size and row count, verified exact on 912/912
    shipped atlases. Blob derivation is the fallback for sheets with no
    record (unknown anim names, missing .pad); the per-person scalar readers
    pad_grid/pad_cols are superseded for grid purposes and kept only for the
    frozen corpus test that pins their historical values.
    """
    rec = pad_record(pak, res_name, anim)
    if rec is not None:
        n, rows, w, h, _dur = rec
        if (sheet.width == n * w and sheet.height == rows * h):
            return n, rows, w, h
    return (person_sheet_grid(sheet.pixels, sheet.width, sheet.height,
                              pad_cols=pad_cols(pak, res_name))
            or pad_grid(pak, res_name, sheet.width, sheet.height))


def person_frame(pak, res_name, anim=None, cell=None):
    """Return an RGBA Image of one cell of a person animation sheet, or None.

    res_name is the lowercased res_name from the person .scr definition.
    Uses the EXISTING csx decoder and the ESTABLISHED consumer convention
    (BGRA palette, alpha inverted as 255-a, -1 transparent).
    """
    from PIL import Image
    # Resolve the module constants INSIDE the function: binding them as default
    # args would freeze their values at def time, so setting PERSON_CELL at
    # runtime would be silently ignored.
    anim = PERSON_ANIM if anim is None else anim
    cell = PERSON_CELL if cell is None else cell
    from pak_reader import Pak as _Pak
    cacheable = isinstance(pak, _Pak)
    ckey = (id(pak), res_name, anim, cell) if cacheable else None
    if cacheable:
        hit = _PERSON_FRAME_CACHE.get(ckey)
        if hit is not None and hit[0] is pak:
            return hit[1].copy() if hit[1] is not None else None
    back = chr(92)
    key = ('persons' + back + res_name + back + 'animation' + back
           + anim + '.csx')
    if key not in pak.by_name:
        return None
    from csx import decode as _csx_decode
    c = _csx_decode(pak.read(key))
    grid = person_grid(pak, res_name, anim, c)
    if not grid:
        return None
    cols, rows, fw, fh = grid
    if not (0 <= cell < cols * rows):
        return None
    im = Image.new('RGBA', (fw, fh), (0, 0, 0, 0))
    px = im.load()
    # Row-major crop (cell % cols, cell // cols) is a PORT ASSUMPTION, not a
    # native contract: Client frame records are service-filled vtable objects
    # (STATIC__FRAME_RECORDS_ARE_OBJECTS), fill order host-side UNKNOWN.
    # Sequential advance matches the native stride+wrap; in-sheet (x, y)
    # order is unverified - see OPEN fill-order trigger in the ledger.
    ox, oy = (cell % cols) * fw, (cell // cols) * fh
    for y in range(fh):
        for x in range(fw):
            v = c.pixels[(oy + y) * c.width + ox + x]
            if v == -1:
                continue
            pal = c.palette[v]
            px[x, y] = (pal[2], pal[1], pal[0], 255 - pal[3])
    if cacheable:
        if len(_PERSON_FRAME_CACHE) >= 64:
            _PERSON_FRAME_CACHE.clear()
        _PERSON_FRAME_CACHE[ckey] = (pak, im)
        return im.copy()
    return im


_PERSON_FRAME_CACHE = {}

_SCENE_CACHE = {}


def load_scene(pak_levels, level_name, pak_pack, scripts_pak=None,
               persons_pak=None):
    """Memoized scene build: journey panels reload the same level scene
    on every prepare. Only real Pak instances are cached (keyed by
    identity, with references held); fault-injection wrappers that
    re-read per access bypass the cache."""
    from pak_reader import Pak
    cacheable = (
        isinstance(pak_levels, Pak) and isinstance(pak_pack, Pak)
        and (scripts_pak is None or isinstance(scripts_pak, Pak))
        and (persons_pak is None or isinstance(persons_pak, Pak)))
    if not cacheable:
        return _load_scene_uncached(pak_levels, level_name, pak_pack,
                                    scripts_pak, persons_pak)
    key = (id(pak_levels), level_name, id(pak_pack),
           id(scripts_pak), id(persons_pak))
    cached = _SCENE_CACHE.get(key)
    if cached is not None and cached[0] is pak_levels and cached[1] is pak_pack:
        return _scene_copy(cached[2])
    scene = _load_scene_uncached(pak_levels, level_name, pak_pack,
                                 scripts_pak, persons_pak)
    if len(_SCENE_CACHE) >= 8:
        _SCENE_CACHE.clear()
    _SCENE_CACHE[key] = (pak_levels, pak_pack, scene)
    return _scene_copy(scene)


def _scene_copy(scene):
    """Fresh Scene shell over the cached template's immutable bulk.

    Callers mutate the returned Scene (travel sets entry_point; tests
    replace persons), so mutable containers are copied: persons and
    placements (list + dicts), absent/failed lists, void_mask rows and
    the cells_index outer dict. Cell dicts, units lists and
    lightmap_bytes (bytes) are shared: no consumer outside this module
    writes cells_index at all (verified by grep), and bytes are
    immutable. A full deepcopy cost ~0.19s per call and pushed the
    terminal suite back over its time budget; this copy is ~ms.
    """
    out = object.__new__(Scene)
    out.__dict__ = dict(scene.__dict__)
    out.persons = [dict(p) for p in scene.persons]
    out.placements = [dict(p) for p in scene.placements]
    out.persons_absent = list(scene.persons_absent)
    out.persons_failed = list(scene.persons_failed)
    out.cells_index = dict(scene.cells_index)
    if scene.void_mask is not None:
        out.void_mask = [list(row) for row in scene.void_mask]
    if scene.door_layer is not None:
        out.door_layer = scene.door_layer.clone()
    return out


def _load_scene_uncached(pak_levels, level_name, pak_pack, scripts_pak=None,
               persons_pak=None):
    """Build a Scene from the archives. level_name e.g. 'l1_3'.

    scripts_pak / persons_pak are optional and default to memoized handles on
    the project Data directory. They are keyword args so callers that already
    own Pak objects keep owning them - the caller-owns-the-paks convention is
    preserved - while the common case does not re-read a 327 MB persons.pak
    once per level.
    """
    back = chr(92)
    key = 'levels' + back + 'lvl' + back + level_name + '.lvl'
    if key not in pak_levels:
        # Sub-area without its own .lvl member (e.g. l10_1_1 inside
        # l10_1): bind the parent level geometry under the requested
        # name, the same binding PlacedSession.resource_blobs uses.
        from travel import geometry_parent_level
        parent_key = ('levels' + back + 'lvl' + back
                      + geometry_parent_level(level_name, pak_levels) + '.lvl')
        if parent_key in pak_levels:
            key = parent_key
        else:
            raise KeyError(key)
    lvl = Level(pak_levels.read(key))
    mpsz = lvl.first('BLK_MPSZ')
    if mpsz is None:
        raise ValueError('%s has no BLK_MPSZ' % level_name)
    w, h = struct.unpack_from('<2I', mpsz.data, 0)

    mhdr = lvl.first('BLK_MHDR')
    cols = struct.unpack_from('<I', mhdr.data, 0)[0] if mhdr else 0

    scene = Scene(level_name, (w, h))
    scene.grid_n = cols
    try:
        from door_layer import DoorLayer
        scene.door_layer = DoorLayer(level_name)
    except Exception:
        scene.door_layer = None

    # BLK_MHDR layout verified by exact closure over the WHOLE corpus, 175/175.
    #
    # CORRECTION: it is NOT an n x n grid. The leading u32 is the COLUMN count

    # and the row count follows from the block length:
    #     len == 8 + cols * rows * 24,  rows = (len - 8) / 24 / cols
    # cells % cols == 0 holds for 175 of 175 levels; the old n*n form closed for
    # only 99 - it happened to hold for l1_3 (174x174), which is why the original
    # reading looked right. 76 levels are non-square (l13_2 43x46, l2_2_1 104x69,
    # l16 84x82).
    #
    # Each 24-byte cell is FOUR 6-byte units of [i32 value][i16 index];
    # index -1 (0xffff) = absent. Reading a cell as one <3h triple splits the
    # i32 value across two fields, which is why 'value'/'flag' were garbage.
    scene.grid_rows = 0
    scene.cells_index = {}
    scene.mhdr_data = mhdr.data if mhdr else None
    if mhdr and cols:
        body = len(mhdr.data) - 8
        assert body % 24 == 0, 'BLK_MHDR body not a multiple of 24'
        cells = body // 24
        assert cells % cols == 0, 'BLK_MHDR cells not divisible by cols'
        rows = cells // cols
        assert len(mhdr.data) == 8 + cols * rows * 24, 'BLK_MHDR size mismatch'
        scene.grid_rows = rows
        for cy in range(rows):
            for cx in range(cols):
                # Column-major file order (tx*rows+ty): the EXE
                # builder streams tiles tileX-outer/tileY-inner
                # (FUN_00426490); RL_5 fixture exact fit, see
                # tile_grid.py. The old row-major read transposed
                # every non-origin tile on non-square levels.
                off = 8 + (cx * rows + cy) * 24
                units = []
                for u in range(4):
                    base = off + u * 6
                    value = struct.unpack_from('<i', mhdr.data, base)[0]
                    index = struct.unpack_from('<h', mhdr.data, base + 4)[0]
                    units.append((value, index))
                # 'units' is the source of truth; the native static
                # walkability predicate lives in Scene.cell_blocked
                # (dword0 byte1 bits), not in unit absence.
                scene.cells_index[(cx, cy)] = {
                    'units': units,
                    'value': units[0][0],
                }

    mdsc = lvl.first('BLK_MDSC')
    if mdsc:
        cnt = struct.unpack_from('<I', mdsc.data, 0)[0]
        d = mdsc.data
        for i in range(cnt):
            # Signed: MDSC placement coordinates are legitimately negative
            # (measured over 5036 records: x -310..5419 with 111 negatives,
            # y -332..4234 with 160). The old <4I + ">0x7FFFFFFF" test read a
            # negative coordinate as a huge unsigned value and silently
            # DROPPED those 271 real placements.
            f0, f1, f2, f3 = struct.unpack_from('<4i', d, 4 + i * 16)
            if f2 == -1 and f3 == -1:
                continue                      # true sentinel, no coordinate
            scene.placements.append({'flag': f0, 'id': f1, 'x': f2, 'y': f3})

    img_key = 'levels' + back + 'pack' + back + level_name + back + 'bitmaps' + back + 'layer.jpg'
    if img_key not in pak_pack:
        # Sub-area bound to parent geometry above: reuse the parent
        # lightmap when the sub-area has none of its own.
        from travel import geometry_parent_level
        parent_img_key = ('levels' + back + 'pack' + back
                          + geometry_parent_level(level_name, pak_levels) + back
                          + 'bitmaps' + back + 'layer.jpg')
        if parent_img_key in pak_pack:
            img_key = parent_img_key
    scene.lightmap_bytes = pak_pack.read(img_key) if img_key in pak_pack else None

    # Void mask: the black surround outside the level, derived from layer.jpg.
    # Measured, not assumed - a macro-cell whose centre sample is at or below
    # VOID_LUM is void. l1_3 gives 13041 void cells of 30276.
    scene.void_mask = None
    if scene.lightmap_bytes is not None and cols and scene.grid_rows:
        from PIL import Image as _Image
        lum = _Image.open(io.BytesIO(scene.lightmap_bytes)).convert('L')
        lp = lum.load()
        mask = []
        for cy in range(scene.grid_rows):
            row = []
            for cx in range(cols):
                tot = cnt = 0
                # The grid is ceil(W/24) x ceil(H/18), so the last row/column
                # can extend a few pixels past the image. Clamp rather than
                # index off the end - measured: l66 needs 1728 px of width
                # against a 1705 px image, l16 needs 1476 against 1472.
                x_hi = min(cx * SUB_X + 18, w)
                y_hi = min(cy * SUB_Y + 13, h)
                for yy in range(cy * SUB_Y + 5, y_hi):
                    for xx in range(cx * SUB_X + 6, x_hi):
                        tot += lp[xx, yy]
                        cnt += 1
                row.append(bool(cnt) and tot / cnt <= VOID_LUM)
            mask.append(row)
        scene.void_mask = mask

    # Persons come from this level's OWN scripts/<init|core>.scr. The resource
    # name embeds a FOREIGN map id (l6_2/init.scr names "L1_2.P130_..."), so it
    # is not used to identify the level; x/y are read in THIS level's frame.
    # 'single' first: the multiplayer tree carries the SAME AddPerson calls for
    # most levels, so reading both would double-count every person.
    # SUPPLEMENTED, not replaced: levels whose scripts carry no AddPerson
    # calls (l93_4, l1_3) get their persons from the .sef instead. The .sef
    # coordinates share the script-person frame - 55/55 .sef inhabitants
    # across l93_4/l1_3/l6_2 land non-void at PERSON_UNIT, exactly like the
    # 62/62 script persons - and every .sef resource resolves through the
    # same appearance chain (55/55). Where BOTH sources exist (l6_2: 8
    # script rebels + 44 .sef inhabitants) they are DIFFERENT populations -
    # script rebels vs traders/citizens/guards - so both are kept.
    absent, failed = [], []
    for side in ('single', 'multiplayer'):
        found = False
        for stem in ('init', 'core'):
            skey = ('levels' + back + side + back + level_name + back
                    + 'scripts' + back + stem + '.scr')
            if skey not in pak_levels.by_name:
                absent.append((side, stem))
                continue
            try:
                scene.add_persons_from_script(
                    pak_levels.read(skey).decode('cp1251', 'replace'))
                found = True
            except Exception as exc:
                # Recorded, never swallowed: a decode/path regression must not
                # look identical to a level that genuinely has no persons.
                failed.append((side, stem, repr(exc)))
        if found:
            break
    # .sef SUPPLEMENT: the level's own .sef (sibling of the .sdb, so the
    # display-name binding cannot drift by mode) carries route_type per
    # person, which the script calls lack. Entries already present by
    # (resource, x, y) are skipped; the rest are APPENDED even when script
    # persons exist - the two populations differ (l6_2: 8 script guards +
    # sef traders/citizens, 23 of them movers). Units are proven shared:
    # .sef inhabitants land non-void at PERSON_UNIT like script persons.
    # Record keys use the same names the renderer already consumes -
    # resource/x/y/facing/name - plus the .sdb display name, dialogue asset
    # and mover flag for consumers.
    try:
        from sef_text import level_inhabitants as _inhab
        _sef = None
        for _side in ('single', 'multiplayer'):
            _cand = ('levels' + back + _side + back + level_name
                     + back + level_name + '.sef')
            if _cand in pak_levels.by_name:
                _sef = _cand
                break
        if _sef is not None:
            _seen = {(p['resource'], p['x'], p['y'])
                     for p in scene.persons}
            for (_res, _pos, _dir, _dname, _dlg, _tribe, _mov,
                    _sinv) in _inhab(
                    pak_levels, level_name, sef_name=_sef):
                if (_res, _pos[0], _pos[1]) in _seen:
                    continue
                _seen.add((_res, _pos[0], _pos[1]))
                from script_parser import resolve_direction as _resolve_dir2
                scene.persons.append({'resource': _res,
                                      'x': _pos[0], 'y': _pos[1],
                                      'facing': _dir, 'name': _dname,
                                      'facing_id': _resolve_dir2(str(_dir).encode(
                                          'ascii', 'replace')),
                                      'type': _tribe,
                                      'display_name': _dname,
                                      'scr_dialog': _dlg,
                                      'scr_inv': _sinv,
                                      'is_mover': _mov})
    except Exception as exc:
        failed.append(('sef', repr(exc)))
    # EXTEND, do not assign: resolve_person_appearance may already have
    # appended to scene.persons_absent, and an assignment would silently
    # discard those records.
    scene.persons_absent.extend(absent)
    scene.persons_failed = failed

    # Resolve appearance for each person. persons_absent accumulates, so the
    # diagnostic survives. Handles are memoized: persons.pak is ~327 MB and
    # load_scene runs once per level.
    if scene.persons:
        if scripts_pak is None or persons_pak is None:
            try:
                sp, pp = _appearance_paks()
            except Exception as exc:
                scene.persons_failed.append(('appearance_paks', repr(exc)))
                sp = pp = None
        else:
            sp, pp = scripts_pak, persons_pak
        if sp is not None:
            from inv_reader import parse_inv as _parse_inv
            for p in scene.persons:
                p['res_name'] = scene.resolve_person_appearance(sp, pp,
                                                                p['resource'])
                # SEF scr_inv stem -> scripts\inventory\%s.inv resource.
                # Keep its row count as metadata; the viewer separately
                # shows raw tuples without assigning field semantics.
                _sinv = p.get('scr_inv')
                _ikey = ('scripts' + back + 'inventory' + back + _sinv
                         + '.inv') if _sinv else None
                if _ikey and _ikey in sp.by_name:
                    try:
                        p['inv_stock'] = len(
                            _parse_inv(sp.read(_ikey))['items'])
                    except Exception:
                        p['inv_stock'] = None
                else:
                    p['inv_stock'] = None
    return scene


VOID_LUM = 2.0


PLAYER_W, PLAYER_H = 147, 214


DEBUG_MARK = (0, 255, 0)

def person_draw_layers(scene, player=None, extra_persons=()):
    """The ordered person draw list of _composite_persons.

    Scene persons, then the player, then the pixel-space extras, stable
    sorted on feet Y in pixels (persons carry a sub-cell row, so it is
    scaled; the player and the extras carry pixels already).
    """
    _persons = list(scene.persons) if DRAW_PERSONS else []
    if player is not None and _PLAYER_ALWAYS:
        _persons.append(player)
    # Pixel-space decoded sprites (e.g. skirmish participant bodies):
    # same feet anchor and the same feet-Y order as the player. The
    # native order between participants is NOT recovered; the sort is
    # the port's person convention and ties keep insertion order.
    _persons.extend(extra_persons)
    if PERSON_DEPTH_SORT:
        _persons.sort(key=lambda q: q['y']
                      if q.get('_is_player') or q.get('_pixel_space')
                      else q['y'] * PERSON_UNIT[1])
    return _persons


def person_visibility_mask(size, scene, player=None, extra_persons=(),
                           target_actor=None, *, coverage=None):
    """Mask (mode L, `size`) of the target body's VISIBLE opaque pixels.

    The same draw list, stable feet-Y order, anchors and integer
    placement as _composite_persons: a pixel is set when the target layer
    is opaque there and no LATER layer is (every front body blocks it),
    so a click can be routed by what is really drawn, not by a
    rectangle, a cell distance or an RGB colour.
    """
    from PIL import Image, ImageChops
    mask = Image.new('L', size, 0)
    if target_actor is None:
        return mask
    layers = person_draw_layers(scene, player, extra_persons)
    target_alpha = None
    after = Image.new('L', size, 0)
    pp = None
    for p in layers:
        if p.get('_is_player') or p.get('_pixel_space'):
            sp = p['_sprite']
            if sp.mode != 'RGBA':
                sp = sp.convert('RGBA')
            anchor = p.get('_anchor') or (sp.width // 2, sp.height)
            at = (p['x'] - anchor[0], p['y'] - anchor[1])
        else:
            px, py = p['x'] * PERSON_UNIT[0], p['y'] * PERSON_UNIT[1]
            if px >= size[0] or py >= size[1]:
                continue
            res = p.get('res_name')
            if not res:
                continue
            if pp is None:
                pp = _appearance_paks()[1]
            anim = 'tb_go' if p.get('is_mover') else 'tb_stay'
            sprite = (person_frame(pp, res, anim=anim, cell=PERSON_CELL)
                      or person_frame(pp, res))
            if sprite is None:
                continue
            sp = sprite if sprite.mode == 'RGBA' else sprite.convert('RGBA')
            at = (max(px - sp.width // 2, 0), max(py - sp.height, 0))
        layer = Image.new('L', size, 0)
        alpha = sp.getchannel('A')
        layer.paste(alpha, at)
        if coverage is not None:
            # Union of all nontransparent bodies, independent of which
            # actor owns the hit mask. Reuse this exact draw placement.
            coverage.paste(255, (*at, at[0] + sp.width, at[1] + sp.height), alpha)
        if target_alpha is None and p.get('actor') == target_actor:
            target_alpha = layer
            continue
        if target_alpha is not None:
            after = ImageChops.lighter(after, layer)
    if target_alpha is None:
        return mask
    return ImageChops.subtract(target_alpha, after)


def _composite_persons(out, scene, player=None, scale=None, extra_persons=()):
    from PIL import Image, ImageDraw
    # The player must be admitted independently of the persons. Gating the
    # whole block on scene.persons made the player vanish on any person-less
    # level: render() and render_with_player() then produced identical frames
    # and moving the player changed nothing. The player is not a person and
    # does not depend on there being any.
    if player is not None or (DRAW_PERSONS and scene.persons):
        if out.mode != 'RGBA':
            out = out.convert('RGBA')
        # Draw the REAL sprite when one resolves, else the neutral marker.
        # Composited 1:1 - the existing out.resize() at the end handles the
        # downscale, so the sprite must NOT be pre-resized or upscaled.
        # px/py are the 12x9 placement point, used as the sprite's FEET anchor.
        # PERSON_ANIM/PERSON_CELL are named PLACEHOLDERS: frame order and
        # timing are UNKNOWN until the .pad is decoded.
        pp = _appearance_paks()[1]
        cache = {}
        rad = 5 * (scale or 1)
        wid = 2 * (scale or 1)
        pd = ImageDraw.Draw(out)
        # HONEST SCOPE: this changes NOTHING for any level currently in the
        # corpus. 6 person pairs have overlapping bounding boxes, but an
        # alpha-level census found ZERO overlapping non-transparent pixels, so
        # every one of those overlaps falls in transparent padding. An earlier
        # version of this comment claimed a visible occlusion bug; that was a
        # bounding-box artefact and is retracted.
        #
        # Stable sort, so two persons on the SAME row keep their scene order:
        # which of them stands in front is UNKNOWN and is not guessed here.
        # The player is admitted independently of the persons, but the
        # persons still respect DRAW_PERSONS on their own: gating the block
        # on scene.persons alone dropped the player on person-less levels,
        # and exempting the whole block from DRAW_PERSONS stopped the flag
        # ablating anything.
        _persons = person_draw_layers(scene, player, extra_persons)
        for p in _persons:
            if p.get('_is_player') or p.get('_pixel_space'):
                # Handled BEFORE the sub-cell path: the player is already in
                # pixel space and must NOT be multiplied by PERSON_UNIT.
                sp = p['_sprite']
                if sp.mode != 'RGBA':
                    sp = sp.convert('RGBA')
                # Optional explicit support point (HAD for the trained hero);
                # the default stays the measured feet convention. The depth
                # sort still uses p['y'] only.
                anchor = p.get('_anchor') or (sp.width // 2, sp.height)
                out.alpha_composite(sp, (p['x'] - anchor[0],
                                         p['y'] - anchor[1]))
                continue
            px, py = p['x'] * PERSON_UNIT[0], p['y'] * PERSON_UNIT[1]
            if px >= out.width or py >= out.height:
                continue
            col, row = scene.cells(px, py)
            if not (0 <= col < scene.grid_n and 0 <= row < scene.grid_rows):
                continue
            res = p.get('res_name')
            if res and res not in cache:
                # State-driven anim, NOT facing: movers patrol (tb_go),
                # stayers idle (tb_stay). Matches the native 16-way state
                # dispatch (tb_stay vs tb_go by STATE). Falls back to tb_stay
                # when the go sheet is absent; facing->row stays UNKNOWN.
                # Sequencer clock (PROVEN_STATIC 0x1207DC60 + 0.7s gate):
                # ANIM_ELAPSED=None keeps the deterministic default cell 0;
                # a set clock advances cells via person_cell_for. Frame count
                # comes from the anim's own grid (person_grid), not the
                # per-person pad scalar (wrong for non-first animations).
                anim = 'tb_go' if p.get('is_mover') else 'tb_stay'
                _cell = PERSON_CELL
                if ANIM_ELAPSED is not None:
                    _rec = pad_record(pp, res, anim)
                    _cell = person_cell_for(_rec[0] * _rec[1], ANIM_ELAPSED) if _rec else PERSON_CELL
                cache[res] = (person_frame(pp, res, anim=anim, cell=_cell)
                              or person_frame(pp, res))
            sprite = cache.get(res) if res else None
            if sprite is not None:
                # Procedural ground shadow, NOT the native shadow sheet:
                # per-person shadows/*.csx are a glyph atlas (3-entry
                # palette, marks not frame grids), a separate decode, so the
                # port draws a translucent dark ellipse at the feet instead.
                # ponytail: flat ellipse; decode the sheet if native-exact
                # shadows ever matter.
                _sw, _sh = sprite.width // 2, max(sprite.height // 12, 3)
                _sh_im = Image.new('RGBA', (_sw * 2, _sh * 2), (0, 0, 0, 0))
                ImageDraw.Draw(_sh_im).ellipse([0, 0, _sw * 2, _sh * 2],
                                               fill=(0, 0, 0, 90))
                out.alpha_composite(
                    _sh_im, (max(px - _sw, 0), max(py - _sh * 2, 0)))
                out.alpha_composite(
                    sprite if sprite.mode == 'RGBA' else sprite.convert('RGBA'),
                    (max(px - sprite.width // 2, 0),
                     max(py - sprite.height, 0)))
            else:
                pd.ellipse([px - rad, py - rad, px + rad, py + rad],
                           outline=PERSON_MARK, width=wid)
            if DRAW_PERSON_LABELS and p.get('name'):
                pd.text((px + rad + 2, py - rad), p['name'],
                        fill=LABEL_MARK)
    return out


def render(scene, path, scale=None, debug=False):
    """Render the level scene.

    The layer image already contains the finished scene, so the normal output is
    the layer plus whatever the caller adds. Debug placement rectangles are
    scaffolding and are drawn ONLY when debug=True - they used to be drawn
    unconditionally and shipped in the vertical-slice frame.
    """
    from PIL import Image, ImageDraw

    if scene.lightmap_bytes is None:
        raise ValueError('no layer.jpg for %s' % scene.name)
    base = Image.open(io.BytesIO(scene.lightmap_bytes)).convert('RGB')
    if base.size != (scene.width, scene.height):
        raise ValueError('layer.jpg is %s but MPSZ says %s'
                         % (base.size, (scene.width, scene.height)))

    out = base.copy()
    if debug:
        draw = ImageDraw.Draw(out)
        for p in scene.placements:
            x, y = p['x'], p['y']
            draw.rectangle([x, y, x + SUB_X - 1, y + SUB_Y - 1],
                           outline=DEBUG_MARK, width=1)

    out = _composite_persons(out, scene)

    if scale and scale != 1:
        out = out.resize((out.width // scale, out.height // scale), Image.NEAREST)
    # Restore RGB: alpha_composite above requires RGBA, but the shipped frame
    # has always been RGB and the tests compare against 3-tuples.
    if out.mode == 'RGBA':
        out = out.convert('RGB')
    out.save(path)
    return out.size


# Player body, in main.bmp screen coordinates. Region measured by reading the
# creation screen: the full-body figure spans x 67..213, y 360..573.
PLAYER_BOX = (67, 360, 214, 574)


def load_player_bmp(data):
    """Crop the player figure out of the hero_generator creation screen."""
    from PIL import Image

    img = Image.open(io.BytesIO(data)).convert('RGBA')
    body = img.crop(PLAYER_BOX)
    # The screen is 8bpp and its backdrop (4,4,4) also occurs INSIDE the figure
    # (4116 of 10347 backdrop-coloured pixels are enclosed by it). Keying flat
    # would punch holes in the sprite, so only backdrop reachable from the crop
    # border is cleared.
    bg = body.getpixel((0, 0))[:3]
    px = body.load()
    w, h = body.size
    outside = [[False] * w for _ in range(h)]
    stack = []

    def seed(x, y):
        if not outside[y][x] and px[x, y][:3] == bg:
            outside[y][x] = True
            stack.append((x, y))

    for x in range(w):
        seed(x, 0)
        seed(x, h - 1)
    for y in range(h):
        seed(0, y)
        seed(w - 1, y)
    while stack:
        x, y = stack.pop()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = x + dx, y + dy
            if 0 <= nx < w and 0 <= ny < h and not outside[ny][nx] \
                    and px[nx, ny][:3] == bg:
                outside[ny][nx] = True
                stack.append((nx, ny))
    cleared = 0
    for yy in range(h):
        for xx in range(w):
            if outside[yy][xx]:
                px[xx, yy] = (0, 0, 0, 0)
                cleared += 1
    # Measured on this crop: 10347 pixels share the backdrop colour, of which
    # 6231 are reachable from the border and 4116 are trapped inside the figure.
    assert cleared == 6231, 'chroma key cleared %d, expected 6231' % cleared
    return body


def render_with_player(scene, path, player_x, player_y, scale=None, debug=False):
    """Render the scene with the player figure composited at (x, y).

    player_x/player_y are pixel coordinates in the same space as BLK_MDSC
    placements. The figure's feet anchor at that point.
    """
    from PIL import Image, ImageDraw

    if scene.lightmap_bytes is None:
        raise ValueError('no layer.jpg for %s' % scene.name)
    base = Image.open(io.BytesIO(scene.lightmap_bytes)).convert('RGB')
    if base.size != (scene.width, scene.height):
        raise ValueError('layer.jpg is %s but MPSZ says %s'
                         % (base.size, (scene.width, scene.height)))

    out = base.copy()
    draw = ImageDraw.Draw(out)
    if debug:
        for p in scene.placements:
            x, y = p['x'], p['y']
            draw.rectangle([x, y, x + SUB_X - 1, y + SUB_Y - 1],
                           outline=DEBUG_MARK, width=1)

    base_dir = pak_data_dir()
    hp = Pak(os.path.join(base_dir, 'engineres.pak'))
    bmp = hp.read('engineres' + '\\' + 'hero_generator' + '\\' + 'main.bmp')
    body = load_player_bmp(bmp)

    px = player_x - (body.width // 2)
    py = player_y - body.height
    # Persons AND the player share one depth order, keyed on feet y in PIXEL
    # space. Persons carry their sub-cell row, so scale it; the player is
    # already in pixels. The player was previously pasted after everything,
    # which put it permanently in front of every NPC, and persons were not
    # drawn here AT ALL: the player view showed an empty street.
    _player_rec = {'_sprite': body, 'y': player_y,
                   'x': player_x, '_is_player': True}
    out = out.convert('RGBA')
    out = _composite_persons(out, scene, player=_player_rec, scale=scale)
    out = out.convert('RGB')

    if scale and scale != 1:
        out = out.resize((out.width // scale, out.height // scale), Image.NEAREST)
    out.save(path)
    return out.size, body.size, (px, py)


def _self_check():
    base = pak_data_dir()
    lv = Pak(os.path.join(base, 'levels.pak'))
    pk = lv
    scene = load_scene(lv, 'l1_3', pk)
    print('%s: cols=%d rows=%d lightmap=%dx%d placements=%d'
          % (scene.name, scene.grid_n, scene.grid_rows, scene.width,
             scene.height, len(scene.placements)))
    assert scene.width == 4176 and scene.height == 3132, (scene.width, scene.height)
    # l1_3 is 174x174 - square by coincidence, which is how the old n*n reading
    # survived. The square case is asserted here, but the NON-square case is what
    # actually discriminates, so it is asserted too.
    assert scene.grid_n == 174 and scene.grid_rows == 174, \
        ('l1_3 grid', scene.grid_n, scene.grid_rows)
    assert len(scene.placements) == 61, ('placements', len(scene.placements))
    assert len(scene.void_mask) == scene.grid_rows, \
        ('void mask rows', len(scene.void_mask), scene.grid_rows)
    assert len(scene.void_mask[0]) == scene.grid_n, \
        ('void mask cols', len(scene.void_mask[0]), scene.grid_n)
    for p in scene.placements:
        assert p['x'] < scene.width and p['y'] < scene.height, p
        col, row = scene.cells(p['x'], p['y'])
        assert col < scene.grid_n and row < scene.grid_rows, (col, row)

    # A non-square level discriminates every square assumption. l13_2 is 43x46.
    ns = load_scene(lv, 'l13_2', pk)
    assert ns.grid_n == 43 and ns.grid_rows == 46, \
        ('l13_2 grid should be 43x46', ns.grid_n, ns.grid_rows)
    assert ns.grid_n != ns.grid_rows, 'control needs a non-square level'
    assert len(ns.void_mask) == 46 and len(ns.void_mask[0]) == 43, \
        ('l13_2 void mask shape', len(ns.void_mask), len(ns.void_mask[0]))
    print('l13_2 non-square control: %dx%d OK' % (ns.grid_n, ns.grid_rows))
    out = render(scene, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                     '..', '.tmp', 'scene_l1_3.png'), scale=4)
    print('rendered ->', out)
    print('scene_render self-check passed (%d placements)' % len(scene.placements))


if __name__ == '__main__':
    _self_check()