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
* The APPEARANCE CHAIN is the client's own (PROVEN_STATIC, the client's person
  loader): a person id names `scripts\\persons\\<person_id>.scr`, that script's
  `res_name:` key names the resource family, and the family carries
  `persons\\<res_name>\\<res_name>.pad` plus
  `persons\\<res_name>\\animation\\<state>.csx`. `resolve_appearance_binding`
  walks exactly that chain and verifies every step, so a binding is
  chain-resolved, not a bare constant. The port's `scene_render` already
  implements the same two-hop lookup for level persons.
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
* The controlled actor's ASSOCIATION with this family. The native party body
  is engine-built (the client resolves every person through the chain above,
  and no person script names the party; the L1_3 level entity list recovered
  from the save's `BT_ENTS` chunk holds only level persons). So the
  PACKAGED-PERSON-SCRIPT ROUTE supplies no controlled-party-actor
  association. This is NOT a proof that the controlled actor has no native
  appearance at all: the exact party body/component inputs remain UNKNOWN.
  The family here is an explicit admitted stand-in, NOT native actor
  identity. It is published as `CONTROLLED_ACTOR_BINDING`, a distinct
  PORT_ONLY admission, and it is resolved through the native chain like any
  other binding.
* `direction_row`: mapping the native heading onto one of the sheet's rows. The
  sheet's own row order is NOT established. Only the row COUNT is source-backed
  (5 idle rows, 9 movement rows). A monotone bucket is used so a direction
  change is visible; it is not a recovered compass-to-row table.
* `phase_clock`: SOURCE-BACKED (2026-12-15): the Client update
  FUN_1207dd84 advances one frame when the unsigned elapsed since the
  last advance STRICTLY exceeds the slot's duration field (record +8,
  copied to anim slot +0x18 by FUN_1207db14), then stamps last=now --
  the remainder is DISCARDED, not carried (FUN_1207dc60 steps the
  frame counter and wraps slots). The idle slot cycle is ported:
  at wrap the loop counter increments; past 3, the explicit
  idle_roll (< 0.7, FUN_12004880) switches stay -> fun (sticky,
  counter reset) -- return-to-idle after movement restarts at
  stay (native slot persistence unlocated; hits slot via the
  +0x1cc flag not modeled). The movement-tick direction-row
  mapping remains open; the row here stays the PORT_ONLY bucket
  above (the idle tick's rect row is the constant 3, FUN_1207dc60
  y0 = h*3).
* No mirror is applied. Mirroring is not used as a facing mechanism here.
* Row-major cell crop `(cell % cols, cell // cols)` is the already documented
  port assumption inherited from `person_frame`; the fill order is unverified.

Failure policy: absent or invalid admitted inputs raise `PresentationResourceError`
with the exact missing key/record. The producer never substitutes unrelated art
or a success placeholder.
"""
from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass

ANIM_IDLE = 'tb_stay'
ANIM_IDLE_FUN = 'tb_fun'
ANIM_WALK = 'tb_go'
# Combat sheets preloaded best-effort at load (family-variant subsets);
# see ANIM_ACTION in scene_render for the .pad flag map.
COMBAT_ANIMS = ('cast', 'suffer', 'die', 'hits0', 'hits1', 'hits2',
                'hits3', 'ss_attack', 'tb_fun', 'rt_fun')

# The native direction vocabulary actually produced by GroundMovement:
#   idle heading  0..7   (arrival maps the 16-value walk heading through the
#                          retained 14020E64 walk->idle table)
#   turning/walking heading 10..25
IDLE_DIRECTIONS = 8
WALK_DIRECTIONS = 16

PROVENANCE = {
    'appearance_chain': 'SOURCE',
    'package_members': 'SOURCE',
    'frame_geometry': 'SOURCE',
    'anim_selection': 'SOURCE',
    'heading_input': 'SOURCE',
    'controlled_actor_association': 'PORT_ONLY',
    'anchor': 'PORT_ONLY',
    'direction_row': 'PORT_ONLY',
    'phase_clock': 'PORT_ONLY',
    'mirror': 'PORT_ONLY',
}

_BACK = chr(92)

# The client's own person-script key syntax (PROVEN_STATIC: the client reads
# `scripts\persons\%s.scr` and searches the script for the `res_name:` key).
_RES_NAME_RE = re.compile(r'res_name\s*:\s*"([^"]*)"')


@dataclass(frozen=True)
class AppearanceBinding:
    """Immutable provenance of ONE actor -> appearance-resource binding.

    `person_id` is the native person id the client's loader resolves: it reads
    `scripts\\persons\\<person_id>.scr`, takes that script's `res_name:` key
    and loads `persons\\<res_name>\\<res_name>.pad` plus
    `persons\\<res_name>\\animation\\<state>.csx`.

    `res_name` is the family the chain MUST resolve to. A chain that resolves
    to a different family is a MISMATCHED binding and is rejected - the
    resolver never falls back to another family or to a global default.
    """

    person_id: str
    res_name: str
    idle_state: str = ANIM_IDLE
    walk_state: str = ANIM_WALK
    classification: str = 'PORT_ONLY'
    note: str = ''


# The RL_5 controlled actor's binding. The native party body is engine-built
# and no person script names the party, so the controlled actor has no native
# appearance resource; this family is an explicitly admitted stand-in, reached
# through the native chain from person id `l0.p142_siger` (person id
# `l0.p898_victor` resolves to the SAME family, `res_name: L0.P1035_Siger`).
CONTROLLED_ACTOR_BINDING = AppearanceBinding(
    person_id='l0.p142_siger',
    res_name='l0.p1035_siger',
    classification='PORT_ONLY',
    # The published note is PART OF THE RECORDED PROVENANCE: it is baked into
    # the committed run artifacts (viewer-result.json "published".note) and
    # into evidence/product-iteration-1015.json. It is therefore kept
    # byte-identical to the text those artifacts carry; the narrowed claim
    # (the packaged-person-script route supplies no controlled-party-actor
    # association; the exact party body/component inputs remain UNKNOWN) lives
    # in this module's docstring, in replay/README.md and in the evidence
    # record, not in a string that the recorded runs would contradict.
    note=('admitted stand-in for the RL_5 controlled actor; the family is '
          'chain-resolved from scripts\\persons\\l0.p142_siger.scr '
          '(res_name: L0.P1035_Siger), also reached from l0.p898_victor'))


def resolve_appearance_binding(binding, scripts_pak, persons_pak):
    """Resolve ONE binding through the native client chain, or fail closed.

    Returns a dict with the exact package members (path, byte size, SHA-256)
    and the chain steps. Raises `PresentationResourceError` when a step is
    absent or when the chain resolves to a family other than the one the
    binding declares: the binding is never silently replaced.
    """
    if scripts_pak is None or persons_pak is None:
        raise PresentationResourceError(
            'the native appearance chain needs both the scripts and the '
            'persons archive')
    script_key = ('scripts' + _BACK + 'persons' + _BACK
                  + binding.person_id.lower() + '.scr')
    if script_key not in scripts_pak.by_name:
        raise PresentationResourceError(
            'person script %r is absent: the binding cannot be resolved '
            'through the native chain' % script_key)
    text = scripts_pak.read(script_key).decode('cp1251', 'replace')
    match = _RES_NAME_RE.search(text)
    if not match:
        raise PresentationResourceError(
            'person script %r carries no res_name: key' % script_key)
    res = match.group(1)
    if res.lower() != binding.res_name.lower():
        raise PresentationResourceError(
            'binding mismatch: person %r resolves to res_name %r but the '
            'binding declares %r' % (binding.person_id, res, binding.res_name))
    family = res.lower()
    pad_key = 'persons' + _BACK + family + _BACK + family + '.pad'
    if pad_key not in persons_pak.by_name:
        raise PresentationResourceError(
            'missing .pad descriptor %r for family %r' % (pad_key, family))
    members = {'pad': pad_key}
    for role, state in (('idle', binding.idle_state),
                        ('walk', binding.walk_state)):
        key = ('persons' + _BACK + family + _BACK + 'animation' + _BACK
               + state + '.csx')
        if key not in persons_pak.by_name:
            raise PresentationResourceError(
                'missing %s animation sheet %r for family %r'
                % (role, key, family))
        members[role] = key
    digests = {}
    for role, key in members.items():
        data = persons_pak.read(key)
        digests[role] = {'member': key, 'size': len(data),
                         'sha256': hashlib.sha256(data).hexdigest()}
    return {
        'binding': binding,
        'person_script': script_key,
        'res_name': res,
        'family': family,
        'chain': (
            'scripts\\persons\\%s.scr' % binding.person_id.lower(),
            'res_name: -> %s' % res,
            'persons\\%s\\%s.pad' % (family, family),
            'persons\\%s\\animation\\%s.csx' % (family, binding.idle_state),
            'persons\\%s\\animation\\%s.csx' % (family, binding.walk_state),
        ),
        'members': digests,
    }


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

    def __init__(self, binding):
        if not isinstance(binding, AppearanceBinding):
            raise PresentationResourceError(
                'an AppearanceBinding is required; this module no longer '
                'associates a resource family with the controlled entity')
        self.binding = binding
        self.res_name = binding.res_name.lower()
        self._resolved = None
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
        self._idle_loops = 0
        self._fun_active = False

    # -- resource side -----------------------------------------------------
    def load(self, persons_pak, scripts_pak):
        """Resolve the binding through the native chain, then decode its sheets.

        The binding is resolved BEFORE any decoding: an absent or mismatched
        chain raises `PresentationResourceError` and no sheet is decoded, so a
        rejected binding can never reach the display.
        """
        self._resolved = resolve_appearance_binding(
            self.binding, scripts_pak, persons_pak)
        self.res_name = self._resolved['family']
        from csx import decode as csx_decode
        import scene_render as sr
        def decode_anim(anim, required):
            key = sheet_key(self.res_name, anim)
            if key not in persons_pak.by_name:
                if required:
                    raise PresentationResourceError(
                        'missing animation sheet %r' % key)
                return False
            record = sr.pad_record(persons_pak, self.res_name, anim)
            if record is None:
                if required:
                    raise PresentationResourceError(
                        'missing .pad action record for %s/%s'
                        % (self.res_name, anim))
                return False
            cols, rows, frame_w, frame_h, duration_ms = record
            sheet = csx_decode(persons_pak.read(key))
            grid = sr.person_grid(persons_pak, self.res_name, anim, sheet)
            if grid is None or tuple(grid) != (cols, rows, frame_w, frame_h):
                if required:
                    raise PresentationResourceError(
                        'sheet geometry disagrees with its .pad record '
                        'for %s/%s: %r vs %r'
                        % (self.res_name, anim, grid, record))
                return False
            self._sheets[anim] = sheet
            self._records[anim] = {'cols': cols, 'rows': rows,
                                   'frame_w': frame_w, 'frame_h': frame_h,
                                   'duration_ms': duration_ms}
            return True
        for anim in (self.binding.idle_state, self.binding.walk_state):
            decode_anim(anim, required=True)
        # Combat sheets are family-variant (hits0 vs hits1, ss_attack only
        # on some families): preload every one the family actually ships,
        # skip the rest. update(action=...) selects among decoded records.
        for anim in COMBAT_ANIMS:
            if anim not in self._records:
                decode_anim(anim, required=False)
        # Idle-cycle sheet (optional, family-variant like combat).
        if ANIM_IDLE_FUN not in self._records:
            decode_anim(ANIM_IDLE_FUN, required=False)
        self._pak = persons_pak
        return self

    def geometry(self, anim=None):
        if anim is None:
            return {a: dict(r) for a, r in self._records.items()}
        return dict(self._records[anim])

    # -- observation side --------------------------------------------------
    def update(self, moving, turning, heading, tick_ms, action=None,
               idle_roll=None):
        """Advance presentation from the mover's calculated state.

        Returns True when the produced frame changed. `tick_ms` is the mover's
        own processed clock; no world tick is invented here. `action`
        optionally selects a preloaded combat sheet (cast/suffer/die/...)
        instead of walk/idle; requesting an action the family does not
        ship raises PresentationResourceError (fail-closed, no fallback).
        `idle_roll` is the explicit scaled draw for the native idle
        cycle (FUN_12004880(0.7): pass iff draw < 0.7); required
        once the idle loop counter exceeds 3 with tb_fun decoded.
        Moving/turning or an action sheet clears the idle cycle
        (return-to-idle restarts at tb_stay; native slot persistence
        across movement is unlocated).
        """
        if self._pak is None:
            raise PresentationResourceError('load() must run before update()')
        if action is not None:
            if action not in self._records:
                raise PresentationResourceError(
                    'combat action %r not decoded for %s (have %s)'
                    % (action, self.res_name, sorted(self._records)))
            anim = action
            self._fun_active = False
            self._idle_loops = 0
        elif moving or turning:
            anim = self.binding.walk_state
            self._fun_active = False
            self._idle_loops = 0
        else:
            anim = (ANIM_IDLE_FUN if self._fun_active
                    and ANIM_IDLE_FUN in self._records
                    else self.binding.idle_state)
        cols = self._records[anim]['cols']
        rows = self._records[anim]['rows']
        pace_ms = self._records[anim]['duration_ms']
        row = direction_row(heading, rows)
        anim_changed = anim != self._anim
        if self._epoch_ms is None or anim_changed:
            # Deterministic, bounded transition: a state change restarts the
            # phase at its first frame. A row change alone does not restart it.
            self._epoch_ms = tick_ms
            self._col = 0
        row_changed = row != self._row
        self._anim, self._heading = anim, heading
        self._tick_ms = tick_ms
        self._row = row
        # Native gate (FUN_1207dd84): advance ONE frame when the elapsed
        # STRICTLY exceeds the duration field, then stamp last=now
        # (remainder discarded, never carried).
        frame_changed = False
        if tick_ms - self._epoch_ms > pace_ms:
            wrapped = self._col == cols - 1
            self._col = (self._col + 1) % cols
            self._epoch_ms = tick_ms
            frame_changed = True
            if wrapped and anim in (self.binding.idle_state,
                                    ANIM_IDLE_FUN):
                # Idle cycle (FUN_1207dc60): loop counter increments
                # at wrap; past 3, a passing 0.7 roll switches to the
                # fun slot (sticky) and resets the counter.
                self._idle_loops += 1
                if (self._idle_loops > 3
                        and ANIM_IDLE_FUN in self._records):
                    if idle_roll is None:
                        raise PresentationResourceError(
                            'idle cycle roll required after >3 idle '
                            'loops (pass idle_roll draw in [0,1))')
                    if idle_roll < 0.7:
                        self._idle_loops = 0
                        if not self._fun_active:
                            self._fun_active = True
                            fun = self._records[ANIM_IDLE_FUN]
                            self._anim = ANIM_IDLE_FUN
                            self._row = direction_row(
                                heading, fun['rows'])
                            self._col = 0
                            return True
        return bool(anim_changed or row_changed or frame_changed)

    def state(self):
        return {
            'res_name': self.res_name,
            'binding': self.binding_provenance(),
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
            'idle_loops': self._idle_loops,
            'fun_active': self._fun_active,
            'tick_ms': self._tick_ms,
            'elapsed_ms': (max(0, self._tick_ms - self._epoch_ms)
                           if self._epoch_ms is not None else None),
            'pace_ms': self._records[self._anim]['duration_ms'] if self._anim else None,
            'cell': self._row * self._records[self._anim]['cols'] + self._col
            if self._anim else None,
            'provenance': dict(PROVENANCE),
        }

    def binding_provenance(self):
        """The resolved binding: chain steps, exact members, classification."""
        resolved = self._resolved
        if resolved is None:
            return {'person_id': self.binding.person_id,
                    'declared_res_name': self.binding.res_name,
                    'classification': self.binding.classification,
                    'resolved': False,
                    'note': self.binding.note}
        return {
            'person_id': self.binding.person_id,
            'declared_res_name': self.binding.res_name,
            'res_name': resolved['res_name'],
            'family': resolved['family'],
            'person_script': resolved['person_script'],
            'chain': list(resolved['chain']),
            'members': {role: dict(info)
                        for role, info in resolved['members'].items()},
            'idle_state': self.binding.idle_state,
            'walk_state': self.binding.walk_state,
            'classification': self.binding.classification,
            'resolved': True,
            'note': self.binding.note,
        }

    def describe(self):
        tag = self.binding.classification
        if self._anim is None:
            return '%s presentation %s (person %s): no state yet' % (
                tag, self.res_name, self.binding.person_id)
        return ('%s presentation %s (person %s): %s row %d/%d frame %d/%d '
                '(heading %s -> row PORT_ONLY bucket; pacing PORT_ONLY)' % (
                    tag, self.res_name, self.binding.person_id, self._anim,
                    self._row, self._records[self._anim]['rows'], self._col,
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
