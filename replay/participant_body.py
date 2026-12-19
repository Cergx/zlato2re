"""Static packaged body for an RL_5 skirmish participant.

The skirmish draws the hero's BT_HERO placed children (Zemfira, Ilon) as
labelled markers (``input_play.skirmish_markers``). This module joins ONE
participant to its save child and resolves that child's appearance family
through the client chain, then decodes ONE standing frame with the
established sheet decoder.

What is SOURCE-BACKED
---------------------
* The save child -> family chain: the child record names the person id
  (``SavedChildActor.name``), that person's own script declares ``res_name``,
  and the family carries ``persons\\<res>\\<res>.pad`` plus
  ``persons\\<res>\\animation\\<state>.csx``. ``resolve_appearance_binding``
  (entity_presentation) walks and verifies exactly that chain.
* The FORWARD direction only: a known person id names its own script, and
  that script declares exactly one res_name. The REVERSE count (how many
  scripts share the family) is kept as the diagnostic ``family_scripts``
  field: several scripts may reuse one appearance family (M14 is declared by
  three), and that ambiguity of the reverse lookup does not make the forward
  binding ambiguous.
* The sheet geometry from the ``.pad`` per-action record and the pixel
  convention of ``scene_render.person_frame`` (BGRA palette, alpha = 255 - a,
  -1 transparent).
* The actor -> save child join: the child's dynamic lit-name id resolved
  through ``sdb/persons/dynamiclitnames.sdb`` to the actor label - the same
  join ``input_play.saved_participant_cells`` uses.

What is PORT_ONLY (asserted nowhere as native)
----------------------------------------------
* The actor label table (``combat_sim.AI_ACTOR_PERSON_LABELS``) is a port
  constant; no runtime field carrying it is sampled here.
* The standing ROW: the sheet's row order is not recovered. Row 3 is used
  because the native idle tick's rect row is the constant 3
  (FUN_1207dc60 y0 = h*3, entity_presentation's phase note); column 0 is
  the first frame. Both are demonstration choices, not a recovered
  direction table.
* The feet anchor (centre-x, bottom-y) is the port's person convention
  (``scene_render._composite_persons``). The frame's own lowest opaque row
  may sit a few pixels above the box bottom.

No animation, shadow or equipment is produced: the frame is one static cell.
The per-family native shadow sheets (``persons\\<res>\\shadows\\*.csx``) are a
separate glyph atlas and are not decoded here.
"""
from __future__ import annotations

from dataclasses import dataclass, replace

from dialogue_entry import person_script_member, person_script_resource
from entity_presentation import (AppearanceBinding, PresentationResourceError,
                                 resolve_appearance_binding)

STANDING_ANIM = 'tb_stay'
# Demonstration choice: the native idle tick draws rect row 3 constantly
# (FUN_1207dc60 y0 = h*3); the sheet's own row order is not recovered.
STANDING_ROW = 3
STANDING_COLUMN = 0


class ParticipantBodyError(RuntimeError):
    """The participant's body cannot be resolved from packaged data."""


@dataclass(frozen=True)
class ParticipantBody:
    """Resolved static body of ONE skirmish participant."""

    actor: str
    person_id: str
    res_name: str
    family: str
    frame: object
    anchor: tuple
    cell: int
    row: int
    column: int
    cols: int
    rows: int
    duration_ms: int
    chain: tuple
    members: dict
    family_scripts: int = 0
    classification: str = 'PORT_ONLY'
    note: str = ''
    anim: str = STANDING_ANIM
    mirrored: bool = False

    def provenance(self):
        return {
            'actor': self.actor,
            'person_id': self.person_id,
            'res_name': self.res_name,
            'family': self.family,
            'chain': list(self.chain),
            'members': {role: dict(info)
                        for role, info in self.members.items()},
            'anim': self.anim,
            'row': self.row,
            'column': self.column,
            'mirrored': self.mirrored,
            'cell': self.cell,
            'grid': [self.cols, self.rows],
            'frame_size': [self.frame.width, self.frame.height],
            'duration_ms': self.duration_ms,
            'anchor': list(self.anchor),
            'family_scripts': self.family_scripts,
            'classification': self.classification,
            'note': self.note,
        }


def family_script_counts(pak_scripts):
    """{lowercased res_name: number of person scripts declaring it}."""
    counts = {}
    prefix = 'scripts' + chr(92) + 'persons' + chr(92)
    for member in pak_scripts.by_name:
        if not (member.startswith(prefix) and member.endswith('.scr')):
            continue
        text = pak_scripts.read(member).decode('cp1251', 'replace')
        for line in text.splitlines():
            if line.strip().startswith('res_name:'):
                family = line.split(':', 1)[1].strip().strip('"').lower()
                counts[family] = counts.get(family, 0) + 1
    return counts


def pad_anchor(persons_pak, family, anim):
    """(ax, ay) support of one .pad action record (+24/+28), or None.

    The action tag comes from the shared scene_render.ANIM_ACTION table.
    The record walk is bounded by the file's own declared end and the
    anchor must lie inside the frame, so malformed data is refused
    instead of producing an out-of-canvas placement.
    """
    import struct
    from scene_render import ANIM_ACTION
    back = chr(92)
    action = ANIM_ACTION.get(anim)
    if action is None or persons_pak is None:
        return None
    key = 'persons' + back + family + back + family + '.pad'
    if key not in persons_pak.by_name:
        return None
    raw = persons_pak.read(key)
    if len(raw) < 16 or raw[:4] != b'PAD ':
        return None
    end = struct.unpack_from('<I', raw, 4)[0]
    if end > len(raw):
        return None
    off = 12
    while off + 44 <= end:
        got, size = struct.unpack_from('<2I', raw, off)
        if size < 40 or off + 4 + size > end:
            return None
        if got == action:
            width, height = struct.unpack_from('<2I', raw, off + 16)
            ax, ay = struct.unpack_from('<2i', raw, off + 24)
            if not (0 <= ax < width and 0 <= ay < height):
                return None
            return ax, ay
        off += 4 + size
    return None


def resolve_participant_body(actor, person_id, persons_pak, scripts_pak,
                             family_counts, row=STANDING_ROW,
                             column=STANDING_COLUMN, anim=STANDING_ANIM,
                             pad_support=False):
    """One standing frame for `actor`, or a ParticipantBodyError reason.

    `family_counts` is `family_script_counts` for the same scripts archive.
    Its value for this family is kept as the diagnostic ``family_scripts``;
    it gates nothing: the binding is the FORWARD one (this child's person id
    -> its own script -> its res_name), which a shared family does not
    affect. The archive is scanned once per loaded archive pair by the
    caller, never per frame.
    """
    if persons_pak is None or scripts_pak is None:
        raise ParticipantBodyError('the appearance archives are unavailable')
    if person_script_member(person_id) not in scripts_pak.by_name:
        raise ParticipantBodyError(
            'person script is not packaged: %s' % person_script_member(person_id))
    family = person_script_resource(scripts_pak, person_id).lower()
    shared = (family_counts or {}).get(family, 0)
    binding = AppearanceBinding(
        person_id=person_id, res_name=family, classification='PORT_ONLY',
        note='static participant body; row/column are demonstration choices')
    try:
        resolved = resolve_appearance_binding(binding, scripts_pak,
                                              persons_pak)
    except PresentationResourceError as exc:
        # A family the archives do not ship (broken/modded install): the
        # participant keeps its marker instead of breaking the composition.
        raise ParticipantBodyError(str(exc)) from exc
    return _participant_frame(actor, person_id, persons_pak, family,
                              resolved, shared, anim, row, column,
                              pad_support=pad_support)


WALK_ANIM = 'tb_go'
WALK_DIRECTIONS = 16
_GEOMETRY = {}


def _geometry(persons_pak, family, anim):
    """The .pad record (cols, rows, w, h, duration), cached per archive."""
    import scene_render as sr
    key = (id(persons_pak), family, anim)
    hit = _GEOMETRY.get(key)
    if hit is not None:
        return hit
    record = sr.pad_record(persons_pak, family, anim)
    if record is not None:
        if len(_GEOMETRY) > 16:
            _GEOMETRY.clear()
        _GEOMETRY[key] = record
    return record


def walk_direction(velocity, rows):
    """(row, mirrored) of one walk direction, or None when unsupported.

    PORT_ONLY model (clearly labelled, not native): the direction index
    starts at the UP axis and rotates through the LEFT side,
    ``k = round(atan2(-vx, -vy) * 16 / (2*pi)) mod 16``, with
    ``row = min(k, 16 - k)`` and ``mirrored = k > 8``. The CURRENT segment
    velocity is used (never the vector to the target). This reproduces the
    one strong saved-capture identification: a left-and-down vector
    (~166 deg on screen) selected rt_go row 5 straight, k = 5. The persons
    row order is NOT recovered natively, so the model is a PORT convention;
    a row the sheet does not have is refused (never wrapped by ``% rows``).
    """
    import math
    vx, vy = velocity
    if not vx and not vy:
        return None
    k = int(round(math.atan2(-vx, -vy) * WALK_DIRECTIONS
                  / (2 * math.pi))) % WALK_DIRECTIONS
    row = min(k, WALK_DIRECTIONS - k)
    if not 0 <= row < rows:
        return None
    return row, k > WALK_DIRECTIONS // 2


def resolve_participant_walk(actor, person_id, persons_pak, scripts_pak,
                             family_counts, velocity, steps,
                             pad_support=False):
    """One executed walk step of the participant, or a refusal reason.

    PORT_ONLY policy, separate from the 53 ms movement tempo: the sheet
    is tb_go while the walker moves, the column is the participant's OWN
    processed step count modulo the sheet's columns (phase carried across
    commands, never refresh counts), the row follows the current segment
    velocity. Geometry, alpha and support checks are the standing pose's.
    """
    family = person_script_resource(scripts_pak, person_id).lower()
    cell = walk_cell(persons_pak, family, velocity, steps)
    if cell is None:
        raise ParticipantBodyError('no walk cell for this direction')
    body = resolve_participant_body(
        actor, person_id, persons_pak, scripts_pak, family_counts,
        row=cell[0], column=cell[1], anim=WALK_ANIM,
        pad_support=pad_support)
    if cell[2]:
        from PIL import Image
        flipped = body.frame.transpose(Image.FLIP_LEFT_RIGHT)
        anchor = body.anchor
        if anchor is not None:
            # A PIL flip reflects inside the frame box: the support of the
            # flipped frame is W-ax. Applied exactly once, here.
            anchor = (flipped.width - anchor[0], anchor[1])
        body = replace(body, frame=flipped, anchor=anchor, mirrored=True)
    return body


def walk_cell(persons_pak, family, velocity, steps):
    """(row, column, mirrored) of the PORT_ONLY walk rule, or None.

    No tb_go record, a zero velocity, an unsupported row or an empty
    sheet gives None.
    """
    if persons_pak is None:
        return None
    record = _geometry(persons_pak, family, WALK_ANIM)
    if record is None:
        return None
    cols, rows = record[0], record[1]
    direction = walk_direction(velocity, rows)
    if direction is None or cols < 1:
        return None
    return direction[0], steps % cols, direction[1]


ATTACK_ANIM = 'ss_attack'
ATTACK_DIRECTIONS = 8


def attack_direction(vector, rows):
    """(row, mirrored) of the PORT_ONLY five-row attack model.

    The direction index starts at the UP axis and rotates through the LEFT
    side, ``k = round(atan2(-dx, -dy) * 8 / (2*pi)) mod 8``, with
    ``row = min(k, 8 - k)`` and ``mirrored = k > 4``. The vector is
    participant -> target in WORLD coordinates frozen at the attempt start.
    It is a Viewer convention, not a recovered native row order; a zero
    vector or a row the sheet does not have is refused.
    """
    import math
    dx, dy = vector
    if not dx and not dy:
        return None
    k = int(round(math.atan2(-dx, -dy) * ATTACK_DIRECTIONS
                  / (2 * math.pi))) % ATTACK_DIRECTIONS
    row = min(k, ATTACK_DIRECTIONS - k)
    if not 0 <= row < rows:
        return None
    return row, k > ATTACK_DIRECTIONS // 2


def attack_cell(persons_pak, family, vector, frame):
    """(row, column, mirrored) of one attack display frame, or None.

    The column is the Viewer's frame index of the PORT_ONLY schedule
    (clamped to the sheet), the row the frozen-vector orientation.
    """
    if persons_pak is None:
        return None
    record = _geometry(persons_pak, family, ATTACK_ANIM)
    if record is None:
        return None
    cols, rows = record[0], record[1]
    direction = attack_direction(vector, rows)
    if direction is None or cols < 1:
        return None
    return direction[0], min(frame, cols - 1), direction[1]


def resolve_participant_attack(actor, person_id, persons_pak, scripts_pak,
                               family_counts, vector, frame,
                               pad_support=False):
    """One attack-display frame of the participant, or a refusal.

    Only the frame and the support of the ONE bound body are replaced; the
    world cell, float position, camera, occupancy and hit test stay the
    walker's.
    """
    family = person_script_resource(scripts_pak, person_id).lower()
    cell = attack_cell(persons_pak, family, vector, frame)
    if cell is None:
        raise ParticipantBodyError('no attack cell for this direction')
    body = resolve_participant_body(
        actor, person_id, persons_pak, scripts_pak, family_counts,
        row=cell[0], column=cell[1], anim=ATTACK_ANIM,
        pad_support=pad_support)
    if cell[2]:
        from PIL import Image
        flipped = body.frame.transpose(Image.FLIP_LEFT_RIGHT)
        anchor = body.anchor
        if anchor is not None:
            # Once, here: a PIL flip reflects inside the frame box.
            anchor = (flipped.width - anchor[0], anchor[1])
        body = replace(body, frame=flipped, anchor=anchor, mirrored=True)
    return body


REACTION_ANIM = 'suffer'

# PORT_ONLY presentation profile of a CONFIRMED participant action: the
# appearance family its person script really declares and the .pad column
# count of that action. The count is a display duration only - it is never
# native timing. Where the archive is loaded the profile is reconciled with
# the packaged sheet (resolve_participant_reaction); the isolated
# controller has no archive and uses the declared count.
DECLARED_ACTION_PROFILE = {
    ('L0.P357_Evil_Ghost', 'die'): ('l0.m14_ghost_guard', 16),
}


def declared_action_columns(person_id, anim):
    """The declared PORT_ONLY column count of one confirmed action, or None.

    The declaration is per bound participant and action; an unknown pair
    returns None so no count is ever spread to another action or family.
    """
    entry = DECLARED_ACTION_PROFILE.get((person_id, anim))
    return None if entry is None else entry[1]


def reconcile_action_profile(person_id, family, anim, cols):
    """Refuse when a declared profile disagrees with the real sheet."""
    entry = DECLARED_ACTION_PROFILE.get((person_id, anim))
    if entry is None:
        return
    declared_family, declared = entry
    if family != declared_family or cols != declared:
        raise ParticipantBodyError(
            'declared PORT_ONLY profile %s/%s (%s, %d columns) disagrees '
            'with the sheet %s/%s (%d columns)'
            % (person_id, anim, declared_family, declared,
               family, anim, cols))


def reaction_direction(vector, rows):
    """(row, mirrored) of the shot target's reaction, or None.

    ``vector`` is the frozen TARGET -> SHOOTER one (the opposite of the
    shot vector, negated once by the caller that records it), folded with
    the SAME five-row PORT_ONLY model as the attack direction - one
    direction model, never the stance row, never the heading. A zero
    vector is refused.
    """
    if not vector:
        return None
    return attack_direction(vector, rows)


def resolve_participant_reaction(actor, person_id, persons_pak,
                                 scripts_pak, family_counts, vector,
                                 column, pad_support=False,
                                 anim=REACTION_ANIM):
    """One suffer column of the shot target's reaction, or a refusal.

    Only the frame and the support of the ONE bound body are replaced;
    the walker, heading, cell, depth order, camera and hit test stay
    untouched. The column is the shot command's own display column, so
    the reaction reuses its clock and never starts a timer. The support
    is the .pad anchor of the action when the packaged support is on,
    mirrored once as W - ax in a mirrored direction.
    """
    family = person_script_resource(scripts_pak, person_id).lower()
    record = _geometry(persons_pak, family, anim)
    if record is None:
        raise ParticipantBodyError(
            'no .pad action record for %s/%s' % (family, anim))
    cols, rows = record[0], record[1]
    # The declared PORT_ONLY profile is checked against the real sheet,
    # never silently trusted where the archive is available.
    reconcile_action_profile(person_id, family, anim, cols)
    direction = reaction_direction(vector, rows)
    if direction is None:
        raise ParticipantBodyError('no reaction direction for this vector')
    row, mirrored = direction
    body = resolve_participant_body(
        actor, person_id, persons_pak, scripts_pak, family_counts,
        row=row, column=min(max(column, 0), cols - 1), anim=anim,
        pad_support=pad_support)
    if mirrored:
        from PIL import Image
        flipped = body.frame.transpose(Image.FLIP_LEFT_RIGHT)
        anchor = body.anchor
        if anchor is not None:
            # Once, here: a PIL flip reflects inside the frame box.
            anchor = (flipped.width - anchor[0], anchor[1])
        body = replace(body, frame=flipped, anchor=anchor, mirrored=True)
    return body


def _participant_frame(actor, person_id, persons_pak, family, resolved,
                       shared, anim, row, column, pad_support=False):
    """One published cell of `anim` with its .pad geometry checks."""
    import scene_render as sr
    record = _geometry(persons_pak, family, anim)
    if record is None:
        raise ParticipantBodyError(
            'no .pad action record for %s/%s' % (family, anim))
    cols, rows, frame_w, frame_h, duration = record
    if not (0 <= row < rows and 0 <= column < cols):
        raise ParticipantBodyError(
            'cell %d,%d outside %s/%s grid %dx%d'
            % (column, row, family, anim, cols, rows))
    cell = row * cols + column
    frame = sr.person_frame(persons_pak, family, anim=anim, cell=cell)
    if frame is None:
        raise ParticipantBodyError(
            'sheet %s/%s does not decode' % (family, anim))
    if (frame.width, frame.height) != (frame_w, frame_h):
        raise ParticipantBodyError(
            'decoded frame %dx%d disagrees with the .pad record %dx%d'
            % (frame.width, frame.height, frame_w, frame_h))
    if pad_support:
        anchor = pad_anchor(persons_pak, family, anim)
        if anchor is None:
            raise ParticipantBodyError(
                'no usable .pad anchor for %s/%s' % (family, anim))
    else:
        anchor = (frame.width // 2, frame.height)
    return ParticipantBody(
        actor=actor, person_id=person_id, res_name=resolved['res_name'],
        family=family, frame=frame,
        anchor=anchor, cell=cell, row=row,
        column=column, cols=cols, rows=rows, duration_ms=duration,
        chain=tuple(resolved['chain']), members=dict(resolved['members']),
        family_scripts=shared, anim=anim,
        note=('row %d/column %d chosen for the demonstration; the sheet row '
              'order is not recovered' % (row, column)))
