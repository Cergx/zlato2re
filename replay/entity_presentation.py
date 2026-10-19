"""Resource-backed locomotion presentation for the RL_5 controlled entity.

Scope (RE-C027, PORT_ONLY presentation integration)
---------------------------------------------------
This module replaces the RL_5 viewer's static hero-generator cutout with frames
decoded from ONE explicitly admitted packaged visual exemplar, selected by the
controlled mover's own calculated phase and facing. It is a **presentation
consumer only**: it observes movement state and never writes back to
`ground_movement.GroundMovement`.

What is SOURCE-BACKED (established, not invented here)
------------------------------------------------------
* The sprite sheets are the shipped `persons.pak` members
  `persons\\l0.p1035_siger\\animation\\{tb_stay,tb_go}.csx`, decoded with the
  repository's existing CSX decoder and pixel convention (BGRA palette,
  alpha = 255 - a, -1 transparent) exactly as `scene_render.person_frame` does.
  A test asserts this module's cached crop is pixel-identical to
  `scene_render.person_frame` for the admitted resource, so the "decode once"
  cache cannot silently drift from the established decoder.
* Frame geometry comes from the `.pad` per-action RECORD
  (`scene_render.pad_record`): columns, direction rows, frame w/h and the
  record's own duration field. That walk is exact on 912/912 shipped atlases.
* Animation choice follows the engine's own state dispatch already used for
  scene persons: `tb_stay` while stationary, `tb_go` while translating.
* The facing INPUT is the mover's calculated native heading (0..7 idle
  vocabulary, 10..25 while turning/walking), which `GroundMovement` already
  produces and other evidence already records (`heading 6` at the Iteration1006
  arrival, `reviews/archive/RE-C026/`).
* The feet anchor (centre-x, bottom-y) is the existing person compositing
  convention in `scene_render._composite_persons`.

What is explicitly PORT_ONLY (asserted nowhere as native)
--------------------------------------------------------
* The exemplar's association with controlled entity 1. `rl_5` declares no
  persons at all (0 placements), so no scene-declared appearance exists; the
  family is an admitted stand-in, NOT native actor identity.
* `direction_row`: mapping the native heading onto one of the sheet's rows. The
  sheet's own row order is NOT established. Only the row COUNT is source-backed
  (5 idle rows, 9 movement rows). A monotone bucket is used so a direction
  change is visible; it is not a recovered compass-to-row table.
* `phase_clock`: one frame per elapsed `.pad` duration-field milliseconds,
  restarting when the animation state changes. Whether that record field is a
  per-frame interval or a whole-animation duration is UNVERIFIED, so the
  per-frame reading is a labelled convention.
* No mirror is applied. Mirroring is not used as a facing mechanism here.
* Row-major cell crop `(cell % cols, cell // cols)` is the already documented
  port assumption inherited from `person_frame`; the fill order is unverified.

Failure policy: absent or invalid admitted inputs raise `PresentationResourceError`
with the exact missing key/record. The producer never substitutes unrelated art
or a success placeholder.
"""
from __future__ import annotations

EXEMPLAR_RES_NAME = 'l0.p1035_siger'
ANIM_IDLE = 'tb_stay'
ANIM_WALK = 'tb_go'

# The native direction vocabulary actually produced by GroundMovement:
#   idle heading  0..7   (arrival maps the 16-value walk heading through the
#                          retained 14020E64 walk->idle table)
#   turning/walking heading 10..25
IDLE_DIRECTIONS = 8
WALK_DIRECTIONS = 16

PROVENANCE = {
    'res_name': 'PORT_ONLY',
    'sheet_keys': 'SOURCE',
    'frame_geometry': 'SOURCE',
    'anim_selection': 'SOURCE',
    'anchor': 'SOURCE',
    'heading_input': 'SOURCE',
    'direction_row': 'PORT_ONLY',
    'phase_clock': 'PORT_ONLY',
    'mirror': 'PORT_ONLY',
}

_BACK = chr(92)


def sheet_key(res_name, anim):
    return ('persons' + _BACK + res_name + _BACK + 'animation' + _BACK
            + anim + '.csx')


class PresentationResourceError(RuntimeError):
    """The admitted presentation resource is absent or unusable."""


def direction_index(heading):
    """(index, span) of the native heading in its own direction vocabulary."""
    if heading is None:
        raise PresentationResourceError('movement heading is unavailable')
    if 10 <= heading <= 25:
        return heading - 10, WALK_DIRECTIONS
    if 0 <= heading < IDLE_DIRECTIONS:
        return heading, IDLE_DIRECTIONS
    raise PresentationResourceError(
        'movement heading %r is outside the observed idle 0..7 / walk 10..25 '
        'vocabularies' % (heading,))


def direction_row(heading, rows):
    """PORT_ONLY monotone bucket of the native heading onto a sheet row."""
    if rows < 1:
        raise PresentationResourceError('animation carries no direction rows')
    index, span = direction_index(heading)
    row = (index * rows) // span
    return min(row, rows - 1)


class EntityPresentation:
    """Frame producer for the controlled entity (observe-only)."""

    def __init__(self, res_name=EXEMPLAR_RES_NAME):
        self.res_name = res_name
        self._pak = None
        self._sheets = {}
        self._records = {}
        self._frames = {}
        self._anim = None
        self._heading = None
        self._epoch_ms = None
        self._col = 0
        self._row = 0
        self._tick_ms = None

    # -- resource side -----------------------------------------------------
    def load(self, persons_pak):
        """Decode both admitted sheets ONCE and validate their geometry."""
        if persons_pak is None:
            raise PresentationResourceError(
                'persons archive is required to resolve %s' % self.res_name)
        from csx import decode as csx_decode
        import scene_render as sr
        for anim in (ANIM_IDLE, ANIM_WALK):
            key = sheet_key(self.res_name, anim)
            if key not in persons_pak.by_name:
                raise PresentationResourceError('missing animation sheet %r' % key)
            record = sr.pad_record(persons_pak, self.res_name, anim)
            if record is None:
                raise PresentationResourceError(
                    'missing .pad action record for %s/%s' % (self.res_name, anim))
            cols, rows, frame_w, frame_h, duration_ms = record
            sheet = csx_decode(persons_pak.read(key))
            grid = sr.person_grid(persons_pak, self.res_name, anim, sheet)
            if grid is None or tuple(grid) != (cols, rows, frame_w, frame_h):
                raise PresentationResourceError(
                    'sheet geometry disagrees with its .pad record for %s/%s: '
                    '%r vs %r' % (self.res_name, anim, grid, record))
            self._sheets[anim] = sheet
            self._records[anim] = {'cols': cols, 'rows': rows,
                                   'frame_w': frame_w, 'frame_h': frame_h,
                                   'duration_ms': duration_ms}
        self._pak = persons_pak
        return self

    def geometry(self, anim=None):
        if anim is None:
            return {a: dict(r) for a, r in self._records.items()}
        return dict(self._records[anim])

    # -- observation side --------------------------------------------------
    def update(self, moving, turning, heading, tick_ms):
        """Advance presentation from the mover's calculated state.

        Returns True when the produced frame changed. `tick_ms` is the mover's
        own processed clock; no world tick is invented here.
        """
        if self._pak is None:
            raise PresentationResourceError('load() must run before update()')
        anim = ANIM_WALK if (moving or turning) else ANIM_IDLE
        cols = self._records[anim]['cols']
        rows = self._records[anim]['rows']
        pace_ms = self._records[anim]['duration_ms']
        row = direction_row(heading, rows)
        if self._epoch_ms is None or anim != self._anim:
            # Deterministic, bounded transition: a state change restarts the
            # phase at its first frame. A row change alone does not restart it.
            self._epoch_ms = tick_ms
        row_changed = row != self._row
        anim_changed = anim != self._anim
        self._anim, self._heading = anim, heading
        self._tick_ms = tick_ms
        self._row = row
        elapsed = max(0, tick_ms - self._epoch_ms)
        col = (elapsed // pace_ms) % cols
        frame_changed = col != self._col
        self._col = col
        return bool(anim_changed or row_changed or frame_changed)

    def state(self):
        return {
            'res_name': self.res_name,
            'anim': self._anim,
            'direction_index': (direction_index(self._heading)[0]
                                if self._heading is not None else None),
            'direction_span': (direction_index(self._heading)[1]
                               if self._heading is not None else None),
            'heading': self._heading,
            'row': self._row,
            'col': self._col,
            'cols': self._records[self._anim]['cols'] if self._anim else None,
            'rows': self._records[self._anim]['rows'] if self._anim else None,
            'epoch_ms': self._epoch_ms,
            'tick_ms': self._tick_ms,
            'elapsed_ms': (max(0, self._tick_ms - self._epoch_ms)
                           if self._epoch_ms is not None else None),
            'pace_ms': self._records[self._anim]['duration_ms'] if self._anim else None,
            'cell': self._row * self._records[self._anim]['cols'] + self._col
            if self._anim else None,
            'provenance': dict(PROVENANCE),
        }

    def describe(self):
        if self._anim is None:
            return 'PORT_ONLY presentation %s: no state yet' % self.res_name
        return ('PORT_ONLY presentation %s: %s row %d/%d frame %d/%d (heading %s -> '
                'row PORT_ONLY bucket; pacing PORT_ONLY)' % (
                    self.res_name, self._anim, self._row,
                    self._records[self._anim]['rows'], self._col,
                    self._records[self._anim]['cols'], self._heading))

    # -- frame side --------------------------------------------------------
    def frame(self):
        """RGBA frame for the current state, cropped from the cached decode."""
        if self._anim is None:
            raise PresentationResourceError('no presentation state; call update() first')
        anim = self._anim
        key = (anim, self._row, self._col)
        cached = self._frames.get(key)
        if cached is not None:
            return cached
        from PIL import Image
        sheet = self._sheets[anim]
        rec = self._records[anim]
        cols, rows = rec['cols'], rec['rows']
        fw, fh = rec['frame_w'], rec['frame_h']
        cell = self._row * cols + self._col
        if not (0 <= cell < cols * rows):
            raise PresentationResourceError(
                'cell %d outside %s/%s grid %dx%d' % (cell, self.res_name, anim,
                                                      cols, rows))
        im = Image.new('RGBA', (fw, fh), (0, 0, 0, 0))
        px = im.load()
        ox, oy = (cell % cols) * fw, (cell // cols) * fh
        pixels, palette, width = sheet.pixels, sheet.palette, sheet.width
        for y in range(fh):
            base = (oy + y) * width + ox
            for x in range(fw):
                v = pixels[base + x]
                if v == -1:
                    continue
                pal = palette[v]
                px[x, y] = (pal[2], pal[1], pal[0], 255 - pal[3])
        self._frames[key] = im
        return im
