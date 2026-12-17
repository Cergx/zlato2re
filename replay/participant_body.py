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

from dataclasses import dataclass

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

    def provenance(self):
        return {
            'actor': self.actor,
            'person_id': self.person_id,
            'res_name': self.res_name,
            'family': self.family,
            'chain': list(self.chain),
            'members': {role: dict(info)
                        for role, info in self.members.items()},
            'anim': STANDING_ANIM,
            'row': self.row,
            'column': self.column,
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


def resolve_participant_body(actor, person_id, persons_pak, scripts_pak,
                             family_counts, row=STANDING_ROW,
                             column=STANDING_COLUMN):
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
    import scene_render as sr
    record = sr.pad_record(persons_pak, family, STANDING_ANIM)
    if record is None:
        raise ParticipantBodyError(
            'no .pad action record for %s/%s' % (family, STANDING_ANIM))
    cols, rows, frame_w, frame_h, duration = record
    if not (0 <= row < rows and 0 <= column < cols):
        raise ParticipantBodyError(
            'cell %d,%d outside %s/%s grid %dx%d'
            % (column, row, family, STANDING_ANIM, cols, rows))
    cell = row * cols + column
    frame = sr.person_frame(persons_pak, family, anim=STANDING_ANIM,
                            cell=cell)
    if frame is None:
        raise ParticipantBodyError(
            'sheet %s/%s does not decode' % (family, STANDING_ANIM))
    if (frame.width, frame.height) != (frame_w, frame_h):
        raise ParticipantBodyError(
            'decoded frame %dx%d disagrees with the .pad record %dx%d'
            % (frame.width, frame.height, frame_w, frame_h))
    return ParticipantBody(
        actor=actor, person_id=person_id, res_name=resolved['res_name'],
        family=family, frame=frame,
        anchor=(frame.width // 2, frame.height), cell=cell, row=row,
        column=column, cols=cols, rows=rows, duration_ms=duration,
        chain=tuple(resolved['chain']), members=dict(resolved['members']),
        family_scripts=shared,
        note=('row %d/column %d chosen for the demonstration; the sheet row '
              'order is not recovered' % (row, column)))
