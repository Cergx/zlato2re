"""Wear appearance for the Viewer's training mode (PORT_ONLY).

The stance cycle of the equipped hero assembled from ``wear.pak``: the 12
columns of one sheet row, offered ONLY while the skirmish Training is
active and ONLY for the verified save and its verified worn set. The
static r1c1 pose stays as the fallback when the cycle cannot be assembled.
Everything here is read from already-loaded viewer state (``saved_worn``,
``saved_save_sha256``) and the local game archives: no test fixture, no
``runs`` artifact, no screenshot and no prepared PNG is opened.

Gates, in order:
  * the save sha256 must be the verified one;
  * the visible worn set (kind/group/tech per record) must be the verified
    one - a different set under the same sha is refused, never reinterpreted;
  * the pose assembly must be EXACT (one masked colour per silhouette
    pixel under every admissible order) - an AMBIGUOUS cell is refused
    before any frame is taken, because ``Assembly.frame()`` would still
    return an array with the disputed pixel silently skipped;
  * the whole silhouette must lie inside the base descriptor rectangle -
    otherwise it is refused instead of silently cropped.

Every refusal keeps the previous appearance and carries a reason; the
training itself is never blocked by an unavailable appearance. Unexpected
errors are not caught.

The admissible orders come from documented constraints for this layer set
(base below every layer, armor below elbarms and below weapon), never from
SEQ values. The profile is a CANDIDATE (the active profile is not decoded)
and the support point is the explicit PORT_ONLY convention: bottom centre
of the base descriptor rectangle. The original frame's exact support is
not established.
"""
from __future__ import annotations

import itertools

from wear_static import QUANT_MASK, WearStaticError, assemble, cut_layer

TRAINED_SAVE_SHA256 = ('a52e2e801870c332ad8eb397e4138a15345a644d9e168846db0c4de'
                       '2bc4a528c')
POSE_PROFILE = 'xbows_guns'
POSE_ACTION = 'rt_stay'
POSE_TAG = 0x1
POSE_CELL = (1, 1)

# action -> the HAD/IAD record tag that carries it. The tag is part of the
# pair: an action whose tag the archive does not carry refuses instead of
# standing in another sheet (never substitute one sheet for another).
POSE_TAGS = {'rt_stay': 0x1, 'rt_go': 0x20, 'suffer': 0x80, 'die': 0x100,
            'ss_attack': 0x400}


def action_tag(action):
    """The record tag of one action; an unknown action refuses."""
    tag = POSE_TAGS.get(action)
    if tag is None:
        raise WearStaticError('no record tag for action', action=action)
    return tag


# -- the walk sheet (rt_go) of the same set -------------------------------
# PORT_ONLY model from the sheet geometry: 12 columns x 9 rows, base
# 57x106, HAD support (28, 89), sheet word0 70 -> 53 ms per frame, step
# (5.83333349, 5). No direct consumer link proves the walk timing: the
# column follows the executor's own processed ticks and the row formula
# is a fold, both conditional.
WALK_ACTION = 'rt_go'
WALK_COLUMNS = 12
WALK_ROWS = 9
WALK_TICK_MS = 53
WALK_STEP = (5.83333349, 5.0)
WALK_SUPPORT_LOCAL = (28, 89)
WALK_FIRST_COLUMN = 0

# -- the hero counter-attack sheet (ss_attack) of the same set ----------
# PORT_ONLY model: 12 columns x 5 rows, HAD support (40, 98), one column
# per 85 ms of the presentation's own command clock, c11 from 935 to 1019
# and the end at 1020. The duration is a chosen Viewer convention (the
# HAD's own word is the only basis); the native rate is not established.
# The direction is the five-row attack model frozen from the hero->Ilon
# vector at the attempt start - never the heading, never the stance row.
ATTACK_ACTION = 'ss_attack'
ATTACK_COLUMNS = 12
ATTACK_ROWS = 5
ATTACK_FRAME_MS = 85
ATTACK_END_MS = ATTACK_COLUMNS * ATTACK_FRAME_MS


def walk_cell(heading):
    """(row, mirrored) of a walk heading, or None.

    PORT_ONLY model: k = h - 10 folds the 16 walk directions into the 9
    rows, row = min(k, 16 - k), mirrored when k > 8. Only 10..25
    (GroundMovement walk headings) select it - never the stance 0..7, a
    turn target or an unknown value.
    """
    if heading is None or not 10 <= heading <= 25:
        return None
    k = heading - 10
    return (min(k, 16 - k), k > 8)

# The stance cycle of the same pose row: 12 sheet columns (all EXACT under
# the transferred orders), one column per animation frame. The step is the
# server tick interval measured for the stance (action 0 / animation 0):
# actor+0x55c = 71 ms, and every recorded tick_clock delta of the stance is a
# multiple of 71 with frame_next = (frame_prev + dtick/71) mod 12
# (runs/movement-slot1-timing/samples.json: 1167/1169 pairs; the two misses
# are one single-sample read race that compensates exactly over two steps).
STANCE_ROW = POSE_CELL[0]
STANCE_COLUMNS = 12
STANCE_TICK_MS = 71
STANCE_FIRST_COLUMN = POSE_CELL[1]

# The verified visible worn set of the trained save: (kind, group, tech).
# Any difference (extra, missing or renamed layer) refuses the appearance.
TRAINED_WORN = (
    ('armor', 'Dospeh_serebro', 'ARM_1_05_2'),
    ('elbarms', 'Ponogi_platina', 'ELB_1_06_1'),
    ('helmet', 'Diadem_goluboy', 'HLM_1_05_2'),
    ('weapon', 'Arbalet_platina', 'CBW_2_08_1'),
)

# Documented order constraints for this layer set.
ORDER_CONSTRAINTS = (('base', 'bottom'), ('armor', 'below', 'elbarms'),
                     ('armor', 'below', 'weapon'))

# The verified stance direction table (evidence/wear-heading-table-20261218):
# for the settled idle headings 0..7, row = min(h, 8 - h) and the frame is
# mirrored when h > 4. Walk headings 10..25, turns and unknown values have no
# stance direction - they never enter this table.
STANCE_DIRECTIONS = 8
# Local HAD support inside the base-rect crop: h1[6], h1[7] of the base HAD
# record. The base origin (157, 131) plus this is the canvas support
# (182, 219) used by the arrival registration.
HAD_SUPPORT_LOCAL = (25, 88)
# Explicitly labelled TRANSFER hypothesis: the weapon was observed above the
# helmet at the probed poses; assuming it for every rt_stay cell is a model
# assumption, not a native observation (EXACT below means EXACT in the model).
ORDER_TRANSFER = (('helmet', 'below', 'weapon'),)

# The PORT_ONLY hero-reaction model: the stance's labelled transfer
# hypothesis plus the two documented relations elbarms below weapon and
# armor below helmet. The resulting orders are conditionally unique in the
# model - never a proven native order.
REACTION_TAGS = {'suffer': POSE_TAGS['suffer'], 'die': POSE_TAGS['die']}
REACTION_ORDER_CONSTRAINTS = ORDER_TRANSFER + (
    ('elbarms', 'below', 'weapon'), ('armor', 'below', 'helmet'))
REACTION_COLUMNS = 12

_BACK = chr(92)
_WEAR_PAK = []
from collections import OrderedDict

_CACHE = OrderedDict()
_PLACED = OrderedDict()
_DIRECTIONS = OrderedDict()
# Bounded LRU limits: one full set needs 14 direction rows (9 rt_go + 5
# rt_stay) and 2 descriptor sets, so ordinary use of one set never evicts
# itself; a changed set or archive ages out entry by entry instead of a
# full clear.
_DIRECTIONS_LIMIT = 24
_PLACED_LIMIT = 16
_CACHE_LIMIT = 4


class StaticFrame(object):
    """Presentation stand-in that always returns one assembled frame.

    ``compose_movement_view`` only asks a presentation for ``frame()``, so
    the locomotion producer keeps running untouched while the drawn frame
    stays static. No animation is recovered or claimed.
    """

    def __init__(self, frame, anchor=None):
        self._frame = frame
        self._anchor = anchor

    def frame(self):
        return self._frame

    def anchor(self):
        """Optional (x, y) of the sprite that sits at the world position."""
        return self._anchor


def admissible_orders(kinds):
    """Orders satisfying the documented constraints; no SEQ sorting.

    A constraint applies only when both of its ends are present: a set
    without the armor or the weapon layer is not an error, and the base
    stays below every layer whenever it is part of the set.
    """
    kinds = tuple(sorted(kinds))
    orders = []
    for order in itertools.permutations(kinds):
        rank = {kind: index for index, kind in enumerate(order)}
        if 'base' in rank and rank['base'] != 0:
            continue
        if 'armor' in rank and 'elbarms' in rank \
                and rank['armor'] > rank['elbarms']:
            continue
        if 'armor' in rank and 'weapon' in rank \
                and rank['armor'] > rank['weapon']:
            continue
        orders.append(order)
    return orders


def stance_cell(heading):
    """(row, mirrored) of a settled idle heading, or None outside 0..7."""
    if heading is None or not 0 <= heading < STANCE_DIRECTIONS:
        return None
    return min(heading, STANCE_DIRECTIONS - heading), heading > 4


def stance_anchor(width, mirrored):
    """The sprite pixel that sits at the world position.

    Straight: the HAD support column. Mirrored: the whole frame is flipped
    once, so the pixel at the world position is the mirror of the support
    across the axis - canvas support - 1 - which in the flipped frame is
    ``width - support_x``. The axis pixel is not lost: 54 - 25 = 29, not
    54 - 1 - 25 = 28.
    """
    x, y = HAD_SUPPORT_LOCAL
    if not mirrored:
        return (x, y)
    if not 0 <= x <= width:
        raise WearStaticError('support outside the frame', support=x,
                              width=width)
    return (width - x, y)


def reaction_orders(kinds):
    """The two admissible orders of the reaction model (PORT_ONLY).

    Obtained through the same existing constraint filter as the stance -
    no global order change and no sort by cell or SEQ name.
    """
    return stance_orders(kinds, REACTION_ORDER_CONSTRAINTS)


def reaction_support_local(wear, action, profile=POSE_PROFILE):
    """(x, y) HAD support of the reaction action's base record.

    Read from the action's own HAD entry - never the stance's or Ilon's
    pad support.
    """
    from wear_formats import had_blocks, parse_had
    had = parse_had(wear.read(_BACK.join(['wear', profile,
                                         profile + '.had'])))
    record = _record_block(had.records, action_tag(action),
                           'base HAD action %s' % action)
    (h1, _t1), _ = had_blocks(record)
    return (h1[6], h1[7])


def reaction_frame(wear, action, heading, column, worn=None):
    """(frame, anchor) of one reaction column, or a named refusal.

    PORT_ONLY model: the direction is the LAST valid stance orientation,
    frozen at the result and folded with the same 0..7 table as the
    stance - the hero is never turned toward the attacker and no movement
    heading is changed. The anchor is the action's own HAD support,
    mirrored once as W - ax in a mirrored direction. The row is assembled
    whole (12 EXACT columns, one order model): an ambiguous cell refuses
    the whole reaction, never a partial cycle.

    ``worn`` accepts the save's worn records or an already resolved layer
    set - the same two forms the worn signature handles.
    """
    cell = stance_cell(heading)
    if cell is None:
        raise WearStaticError('no valid stance orientation to freeze',
                              heading=heading)
    if worn and hasattr(worn[0], 'item_reference'):
        from item_labels import load_item_labels
        from wear_resource import resource_directories
        from wear_slots import load_wear_slots
        worn = worn_layer_set(worn, load_item_labels(), load_wear_slots(),
                              resource_directories(wear))
    worn_entries = worn
    row, mirrored = cell
    entry = _direction_row(
        _row_key(wear, worn_entries, action, row),
        lambda: assemble_cycle(
            wear, worn_entries, row=row, columns=REACTION_COLUMNS,
            order_constraints=REACTION_ORDER_CONSTRAINTS, action=action))
    if mirrored:
        frames, rect, _meta = _mirrored(entry)
    else:
        frames, rect, _meta = entry['straight']
    ax, ay = reaction_support_local(wear, action)
    if mirrored:
        ax = rect[2] - ax
    return frames[column], (ax, ay)


def stance_orders(kinds, constraints=ORDER_TRANSFER):
    """Admissible orders restricted by the labelled transfer hypothesis.

    Every remaining order is kept: no single convenient permutation is
    chosen and no global SEQ sort is introduced. The result is EXACT in
    the model only; it is not a native observation.
    """
    orders = admissible_orders(kinds)
    for constraint in constraints:
        if len(constraint) != 3 or constraint[1] != 'below':
            raise WearStaticError('unsupported order constraint',
                                  constraint=constraint)
        upper, lower = constraint[0], constraint[2]
        orders = [order for order in orders
                  if upper not in order or lower not in order
                  or order.index(lower) > order.index(upper)]
    return orders


def layer_kind_for_group(directories, group):
    """The unique wear.pak kind directory of a group, or a named refusal."""
    found = set()
    for profile_kind in directories.get(group.lower(), ()):
        found.add(profile_kind.split('/')[1])
    if not found:
        raise WearStaticError('missing resource', group=group)
    if len(found) > 1:
        raise WearStaticError('ambiguous kind for group', group=group,
                              kinds=sorted(found))
    return found.pop()


def worn_layer_set(worn, labels, slots, directories):
    """Sorted (kind, group, tech) of every worn record that has a group."""
    entries = []
    for record in worn or ():
        label = labels.get(record.item_reference) or {}
        tech = label.get('tech')
        if not tech:
            raise WearStaticError('unknown worn item',
                                  uid=record.item_reference)
        entry = slots.get(tech) or {}
        group = entry.get('group')
        if not group:
            # Not a wear.pak layer (e.g. a ring): it has no visible sheet
            # and is not part of the appearance set.
            continue
        kind = layer_kind_for_group(directories, group)
        entries.append((kind, group, tech))
    return tuple(sorted(entries))


def wear_pak():
    """The local wear archive, loaded once, only when the feature resolves."""
    from pak_reader import Pak
    from host_data import pak_data_dir
    if not _WEAR_PAK:
        import os
        _WEAR_PAK.append(Pak(os.path.join(pak_data_dir(), 'wear.pak')))
    return _WEAR_PAK[0]


def _tiling(sheet, columns, rows, what):
    if columns <= 0 or rows <= 0 or sheet.width % columns \
            or sheet.height % rows:
        raise WearStaticError('sheet does not tile', what=what,
                              sheet=(sheet.width, sheet.height),
                              grid=(columns, rows))
    # cut_layer's contract: (columns, rows, frame_w, frame_h)
    return columns, rows, sheet.width // columns, sheet.height // rows


def _record_block(records, tag, what):
    for record in records:
        if record.tag == tag:
            return record
    raise WearStaticError('missing record', what=what, tag=tag)


def descriptors(wear, profile=POSE_PROFILE, action=POSE_ACTION,
                worn_entries=None):
    """[(kind, sheet, (columns, rows, frame_w, frame_h), x, y)] for the pose.

    HAD owns the base origin/grid, IAD owns each worn layer's; the offsets
    are the descriptors' own values, never a bounding-box guess.

    Decoded once per (archive object, profile, action, worn set): the
    returned tuples and sheets are shared read-only, ``cut_layer`` builds
    fresh layers from them, so a refresh never re-reads the archive.
    ``_WEAR_PAK`` keeps the archive object alive, so its id is stable for
    every entry of the cache.
    """
    cache_key = (id(wear), profile, action, tuple(worn_entries or ()))
    hit = _PLACED.get(cache_key)
    if hit is not None:
        return _lru_hit(_PLACED, cache_key)
    from csx import decode as decode_csx
    from wear_formats import had_blocks, iad_blocks, parse_had, parse_iad

    entries = worn_entries or ()
    tag = action_tag(action)
    had = parse_had(wear.read(_BACK.join(['wear', profile,
                                         profile + '.had'])))
    base_record = _record_block(had.records, tag,
                                'base HAD action %s' % action)
    (h1, t1), _ = had_blocks(base_record)
    base = decode_csx(wear.read(_BACK.join(['wear', profile, 'animation',
                                           action + '.csx'])))
    grid = _tiling(base, h1[1], len(t1) // h1[1], 'base')
    placed = [('base', base, grid, h1[2], h1[3])]
    for kind, group, _tech in entries:
        member = _BACK.join(['wear', profile, kind, group.lower(),
                             group.lower() + '.iad'])
        if member not in wear.by_name:
            raise WearStaticError('missing resource', member=member)
        iad = parse_iad(wear.read(member))
        block = _record_block(iad, tag,
                              'worn IAD %s action %s' % (group, action))
        (h1, t1), _ = iad_blocks(block)
        sheet_member = _BACK.join(['wear', profile, kind, group.lower(),
                                   'animation', action + '.csx'])
        if sheet_member not in wear.by_name:
            raise WearStaticError('missing resource', member=sheet_member)
        sheet = decode_csx(wear.read(sheet_member))
        grid = _tiling(sheet, h1[0], len(t1) // h1[0], kind)
        placed.append((kind, sheet, grid, h1[3], h1[4]))
    _lru_put(_PLACED, cache_key, placed, _PLACED_LIMIT)
    return placed


def _assemble_placed(placed, cell, order_constraints=(), diagnose=True):
    """(assembly, base_rect, silhouette_bbox) of one cell of placed layers."""
    layers = []
    for kind, sheet, grid, x, y in placed:
        layers.append(cut_layer(sheet, grid, kind, cell[0], cell[1], x, y))
    if order_constraints:
        orders = stance_orders([layer.kind for layer in layers],
                               order_constraints)
    else:
        orders = admissible_orders([layer.kind for layer in layers])
    if not orders:
        raise WearStaticError('no admissible orders', cell=cell)
    assembly = assemble(layers, orders, diagnose=diagnose)
    base = [layer for layer in layers if layer.kind == 'base'][0]
    base_rect = (base.x, base.y, int(base.pixels.shape[1]),
                 int(base.pixels.shape[0]))
    points = list(assembly.colours) + [tuple(a['canvas'])
                                      for a in assembly.ambiguous]
    bbox = (min(p[0] for p in points), min(p[1] for p in points),
            max(p[0] for p in points), max(p[1] for p in points))
    return assembly, base_rect, bbox


def assemble_pose(wear, profile=POSE_PROFILE, action=POSE_ACTION,
                  cell=POSE_CELL, worn_entries=None, order_constraints=()):
    """(assembly, base_rect, silhouette_bbox) for one explicit cell."""
    placed = descriptors(wear, profile, action, worn_entries)
    return _assemble_placed(placed, cell, order_constraints)


def _pose_frame(assembly, base_rect, bbox):
    """The base-rect RGBA frame of a publishable pose.

    Every published pose must be EXACT, keep the whole silhouette inside the
    base rectangle and have binary alpha; anything else is refused with its
    reason instead of being cropped, clamped or blended.
    """
    import numpy as np
    from PIL import Image
    if assembly.status != 'EXACT':
        raise WearStaticError(
            'ambiguous assembly - no frame is published',
            ambiguous=len(assembly.ambiguous),
            first=(assembly.ambiguous[0]['canvas']
                   if assembly.ambiguous else None))
    bx, by, bw, bh = base_rect
    if not (bx <= bbox[0] and by <= bbox[1]
            and bbox[2] < bx + bw and bbox[3] < by + bh):
        raise WearStaticError(
            'silhouette outside the base rectangle - refused instead of '
            'cropped', silhouette=bbox, base=base_rect)
    frame = assembly.frame()[by:by + bh, bx:bx + bw]
    alpha = frame[..., 3]
    if not bool(((alpha == 0) | (alpha == 255)).all()):
        raise WearStaticError('non-binary alpha in the assembled frame',
                              values=sorted(int(v) for v in
                                            np.unique(alpha))[:4])
    return Image.fromarray(frame, 'RGBA')


def _lru_hit(cache, key):
    """Touch a cache hit; plain dicts (test isolation) have no order."""
    if hasattr(cache, 'move_to_end'):
        cache.move_to_end(key)
    return cache[key]


def _lru_put(cache, key, value, limit):
    """Insert and evict the oldest entries beyond the bound."""
    cache[key] = value
    while len(cache) > limit:
        if isinstance(cache, OrderedDict):
            cache.popitem(last=False)
        else:
            del cache[next(iter(cache))]


def _worn_signature(worn):
    """A stable identity of the layer set: entries or resolved tuples."""
    out = []
    for item in worn or ():
        if hasattr(item, 'item_reference'):
            out.append((item.item_reference, item.kind))
        else:
            kind, group = item[0], item[1]
            out.append((group, kind))
    return tuple(out)


def _row_key(wear, worn, action, row):
    return (id(wear), _worn_signature(worn), action, row)


def _direction_row(key, build):
    """The canonical straight row shared by every window and direction.

    One assembly per (archive, worn set, action, row); the mirrored view is
    the whole straight row reflected once, so a mirrored direction asked
    first still fills the straight entry and both directions share it.
    Storage is a bounded LRU - using one set never evicts it - and a
    raising builder (read failure, AMBIGUOUS) inserts nothing, so a
    temporary refusal is retried instead of being cached.
    """
    entry = _DIRECTIONS.get(key)
    if entry is not None:
        return _lru_hit(_DIRECTIONS, key)
    built = build()
    if len(built) == 2:
        built = (built[0], built[1], None)
    entry = {'straight': built, 'mirror': None}
    _lru_put(_DIRECTIONS, key, entry, _DIRECTIONS_LIMIT)
    return entry


def _mirrored(entry):
    """The whole-row reflection, computed once per row and shared."""
    if entry['mirror'] is None:
        from PIL import Image
        frames, rect, meta = entry['straight']
        entry['mirror'] = (tuple(frame.transpose(Image.FLIP_LEFT_RIGHT)
                                 for frame in frames), rect, meta)
    return entry['mirror']


def assemble_cycle(wear, worn_entries=None, row=STANCE_ROW,
                   columns=STANCE_COLUMNS, order_constraints=(),
                   action=POSE_ACTION, meta_cell=None):
    """(frames, base_rect) - every column of the stance row, base-rect crops.

    One decode serves all columns; each column must pass the same
    publication checks as the static pose, and all columns must share the
    one base rectangle (never centred per column). ``meta_cell``
    optionally names one (row, column) whose raw assembly is returned as a
    third item - the static pose reuses that column instead of assembling
    it again.
    """
    placed = descriptors(wear, action=action, worn_entries=worn_entries)
    frames, rects = [], []
    meta = None
    for column in range(columns):
        assembly, base_rect, bbox = _assemble_placed(placed, (row, column),
                                                     order_constraints,
                                                     diagnose=False)
        frames.append(_pose_frame(assembly, base_rect, bbox))
        rects.append(base_rect)
        if meta_cell is not None and (row, column) == tuple(meta_cell):
            meta = (assembly, base_rect, bbox)
        if len(set(rects)) != 1:
            raise WearStaticError(
                'cycle frames have different base rectangles',
                rectangles=rects)
    if meta_cell is not None:
        return tuple(frames), rects[0], meta
    return tuple(frames), rects[0]


def training_wear_presentation(enabled, training, save_sha256, worn):
    """(StaticFrame | None, detail | None) - the Viewer's exact decision.

    The substitution exists only with the flag AND an active training. A
    refusal returns no frame (the previous appearance is kept) with the
    reason detail; it never raises for a known refusal and never blocks
    the training.
    """
    if not enabled or not training:
        return None, None
    resolved = training_wear_frame(save_sha256, worn)
    if resolved['sprite'] is None:
        return None, resolved['details']
    return StaticFrame(resolved['sprite']), resolved['details']


def _details(active, reason=None, extra='', pose='static pose'):
    if active:
        return ('Training wear ON: wear.pak %s %s/%s r%dc%d '
                '(PORT_ONLY; profile CANDIDATE; RGB565 masked colour; '
                'support = base-rect bottom-centre convention, native '
                'support not established)%s'
                % (pose, POSE_PROFILE, POSE_ACTION, POSE_CELL[0],
                   POSE_CELL[1], extra))
    return 'Training wear OFF, previous appearance kept: %s%s' % (reason,
                                                                 extra)


def _cycle_details(columns, tick_ms, first):
    return _details(
        True, pose='stance cycle',
        extra='; %d columns (r%dc0-r%dc%d), first published r%dc%d, '
              '%d ms per server tick, phase from the movement clock'
              % (columns, STANCE_ROW, STANCE_ROW, columns - 1, STANCE_ROW,
                 first, tick_ms))


def attack_cycle(save_sha256, worn, row, mirrored):
    """(frames, base_rect) of one ss_attack direction row.

    The whole row is assembled once per (archive, worn set, action, row)
    through the same order model the reactions use (the two admissible
    orders of REACTION_ORDER_CONSTRAINTS, whose visible colour agrees on
    every cell of this sheet) and mirrored as a whole frame when the
    direction is mirrored. A refusal raises before anything is cached.
    """
    resolved = training_wear_frame(save_sha256, worn)
    if resolved.get('sprite') is None or '_wear' not in resolved:
        raise WearStaticError('appearance unavailable: %s'
                              % resolved.get('reason'))
    key = _row_key(resolved['_wear'], resolved['_entries'], ATTACK_ACTION,
                   row)
    entry = _direction_row(
        key, lambda: assemble_cycle(resolved['_wear'], resolved['_entries'],
                                    row=row, columns=ATTACK_COLUMNS,
                                    order_constraints=REACTION_ORDER_CONSTRAINTS,
                                    action=ATTACK_ACTION))
    frames, rect, _meta = _mirrored(entry) if mirrored else entry['straight']
    return frames, rect


def attack_frame(save_sha256, worn, row, mirrored, column):
    """(frame, anchor) of one displayed attack column.

    The anchor is the base HAD support local to the frame; a mirrored
    direction reflects it once as W - ax (the frame's own base-rect
    width), exactly like the reaction's support.
    """
    frames, rect = attack_cycle(save_sha256, worn, row, mirrored)
    ax, ay = reaction_support_local(wear_pak(), ATTACK_ACTION)
    if mirrored:
        ax = rect[2] - ax
    return frames[column], (ax, ay)


def stance_cycle(save_sha256, worn, heading):
    """(frames, base_rect) of one heading's stance, cached per direction.

    The frames are the 12 EXACT columns of the direction's row, mirrored as
    a whole frame once when the heading's direction is mirrored. The cache
    key is the save/worn signature and the direction, so a refresh never
    re-decodes and two windows never share a phase.
    """
    from PIL import Image
    cell = stance_cell(heading)
    if cell is None:
        raise WearStaticError('heading %r has no stance direction'
                              % (heading,))
    row, mirrored = cell
    resolved = training_wear_frame(save_sha256, worn)
    if resolved.get('sprite') is None or '_wear' not in resolved:
        raise WearStaticError('appearance unavailable: %s'
                              % resolved.get('reason'))
    key = _row_key(resolved['_wear'], resolved['_entries'], POSE_ACTION, row)
    entry = _direction_row(
        key, lambda: assemble_cycle(resolved['_wear'], resolved['_entries'],
                                    row=row,
                                    order_constraints=ORDER_TRANSFER))
    frames, rect, _meta = _mirrored(entry) if mirrored else entry['straight']
    return frames, rect


class StancePhase(object):
    """The stance cycle phase of ONE window, driven by ONE clock.

    ``update`` is a pure function of the clock it is given:
    ``column = (first + (clock - base) // tick_ms) % columns``. The number
    of refresh calls, ``frame()`` calls, window resizes, camera pans or
    Debug toggles cannot advance it; several skipped ticks are counted by
    the elapsed time, without drift; a stopped clock holds the column.

    The decoded frames are shared with every other window and never
    mutated here - only this object's base/column change. The base is
    recaptured (first column again) when the bound save or worn set
    changes (a wallet replacement), and the column drops back to the first
    while the training is inactive (OFF, death): the next ON starts at the
    reproducible r1c1 port convention.

    Walking is NOT claimed: the drawn pose is the stance in every case,
    the phase keeps running on the same clock while the mover walks, and
    returning to idle does not restart it (no direction is guessed, no
    walk animation is invented).
    """

    def __init__(self, tick_ms=STANCE_TICK_MS, first=STANCE_FIRST_COLUMN):
        self.tick_ms = tick_ms
        self.first = first
        self._frames = ()
        self._key = None
        self._base = None
        self._column = first
        self._detail = None
        self._direction = (STANCE_ROW, False)
        self._directions = {}
        self._heading = None
        self._save = None
        self._worn = ()
        self._reason = None

    def activate(self, save_sha256, worn, heading=None):
        """Bind this window to the save's cycle; a changed save restarts.

        ``heading`` selects the stance direction; the direction's frames are
        loaded HERE (outside the phase update), so a first-time load never
        counts as elapsed stance time.
        """
        resolved = training_wear_frame(save_sha256, worn)
        frames = resolved.get('cycle') or ()
        key = (save_sha256,
               tuple((r.item_reference, r.kind) for r in worn or ()))
        if frames is not self._frames or key != self._key:
            self._frames = frames
            self._key = key
            self._base = None
            self._column = self.first
            self._direction = (STANCE_ROW, False)
            self._directions = {}
            self._heading = None
            self._reason = None
        self._directions.update(resolved.get('directions') or {})
        self._save = save_sha256
        self._worn = worn
        self._detail = resolved.get('cycle_detail') \
            or resolved.get('details')
        if heading is not None:
            cell = stance_cell(heading)
            if cell is not None:
                self._heading = heading
                if cell not in self._directions:
                    self._load_direction(heading, cell)
                self._direction = cell
        return bool(self._frames)

    def update(self, clock_ms, active, heading=None):
        """Advance from the clock; True when the drawn column changed.

        ``heading`` is the GroundMovement heading after the movement
        completed. Only the settled idle values 0..7 select a stance
        direction; walk headings (10..25), turns and unknown values keep
        the last valid stance (the r1 straight pose until one is seen).
        A direction change never restarts the phase.
        """
        if not active:
            changed = (self._base is not None or self._column != self.first
                       or self._direction != (STANCE_ROW, False))
            self._base = None
            self._column = self.first
            self._direction = (STANCE_ROW, False)
            self._heading = None
            return changed
        if heading is not None:
            cell = stance_cell(heading)
            if cell is not None:
                self._heading = heading
                self._direction = cell
        if clock_ms is None or not self._frames:
            return False
        if self._base is None or clock_ms < self._base:
            self._base = clock_ms
            return self._set(self.first)
        column = (self.first + (clock_ms - self._base) // self.tick_ms) \
            % len(self._frames)
        return self._set(column)

    def _load_direction(self, heading, cell):
        """True when the direction's frames were loaded just now."""
        if cell in self._directions:
            return False
        try:
            frames, _rect = stance_cycle(self._save, self._worn, heading)
        except WearStaticError as exc:
            # keep the previous appearance, report the concrete reason
            self._reason = str(exc)
            return False
        self._directions[cell] = frames
        self._reason = None
        return True

    def _set(self, column):
        if column == self._column:
            return False
        self._column = column
        return True

    def frame(self):
        frames = self.frames
        return frames[self._column] if frames else None

    @property
    def frames(self):
        return self._directions.get(self._direction, self._frames)

    @property
    def direction(self):
        return self._direction

    @property
    def heading(self):
        return self._heading

    def anchor(self):
        """The HAD support point of the current frame (row, reflection)."""
        frames = self.frames
        width = frames[0].width if frames else 54
        return stance_anchor(width, self._direction[1])

    @property
    def column(self):
        return self._column if self._frames else None

    @property
    def detail(self):
        if self._detail is None:
            return None
        row, mirrored = self._direction
        extra = ('; stance heading %s -> row %d %s'
                 % (self._heading if self._heading is not None else 'unknown',
                    row, 'mirrored' if mirrored else 'straight'))
        extra += ('; order transfer CONDITIONAL (weapon above helmet '
                  'assumed for every cell, EXACT in the model only)')
        if self._reason:
            extra += '; direction kept, load refused: %s' % self._reason
        return self._detail + extra


def walk_anchor(width, mirrored):
    """The canvas support point of a walk frame: the rt_go HAD local point.

    Straight: (28, 89). Mirrored: the whole frame is reflected once, so
    the support reflects too: (57 - 28, 89) = (29, 89).
    """
    x, y = WALK_SUPPORT_LOCAL
    return (width - x if mirrored else x, y)


def walk_cycle(save_sha256, worn, heading):
    """(frames, base_rect) of one walk heading, cached per direction.

    Same publication checks as the stance cycle; the sheet is rt_go with
    its own record tag and its own HAD support. A direction is decoded
    once and mirrored as a whole frame.
    """
    from PIL import Image
    cell = walk_cell(heading)
    if cell is None:
        raise WearStaticError('heading %r has no walk direction'
                              % (heading,))
    row, mirrored = cell
    resolved = training_wear_frame(save_sha256, worn)
    if resolved.get('sprite') is None or '_wear' not in resolved:
        raise WearStaticError('appearance unavailable: %s'
                              % resolved.get('reason'))
    key = _row_key(resolved['_wear'], resolved['_entries'], WALK_ACTION, row)
    entry = _direction_row(
        key, lambda: assemble_cycle(resolved['_wear'], resolved['_entries'],
                                    row=row, columns=WALK_COLUMNS,
                                    order_constraints=ORDER_TRANSFER,
                                    action=WALK_ACTION))
    frames, rect, _meta = _mirrored(entry) if mirrored else entry['straight']
    return frames, rect


class WalkPhase(object):
    """The walk cycle phase of ONE window, driven by the executor ticks.

    PORT_ONLY model: ``column = (first + ticks) % columns`` where
    ``ticks`` is the executor's OWN processed tick count for this command
    (GroundMovement.processed_ticks), never refresh counts, wall-clock
    frame time or route length. ``update`` is a pure function of that
    number; the row is walk_cell(heading) while the mover walks, and a
    turn before the first step keeps the last valid frame.

    The phase argument is the number of PUBLISHED walking steps of this
    command (turn ticks and the turning-clear tick are not steps): the
    first published step shows ``first`` and each further step advances
    one column, ``column = (first + steps - 1) % columns``. This binding
    to the actual walk start is a port hypothesis (PORT_ONLY); no native
    frame-to-tick binding was observed. The decoded frames are shared and
    never mutated here.
    """

    def __init__(self, first=WALK_FIRST_COLUMN):
        self.first = first
        self._frames = ()
        self._key = None
        self._column = first
        self._detail = None
        self._direction = (0, False)
        self._directions = {}
        self._heading = None
        self._save = None
        self._worn = ()
        self._reason = None

    def activate(self, save_sha256, worn, heading=None):
        """Bind this window to the save's walk sheet; a changed save resets."""
        resolved = training_wear_frame(save_sha256, worn)
        frames = resolved.get('cycle') or ()
        key = (save_sha256,
               tuple((r.item_reference, r.kind) for r in worn or ()))
        if frames is not self._frames or key != self._key:
            self._frames = frames
            self._key = key
            self._column = self.first
            self._direction = (0, False)
            self._directions = {}
            self._heading = None
            self._reason = None
        self._save = save_sha256
        self._worn = worn
        if frames is not None and not self._directions:
            # Decode every walk direction once per save/worn key, off the
            # visible segment: a segment change never decodes inside a
            # frame (measured cold/warm costs live in the walk manifest).
            for direction in range(10, 26):
                cell = walk_cell(direction)
                if cell is not None and cell not in self._directions:
                    self._load_direction(direction, cell)
        self._detail = resolved.get('cycle_detail') \
            or resolved.get('details')
        if heading is not None:
            cell = walk_cell(heading)
            if cell is not None:
                self._heading = heading
                if cell not in self._directions:
                    self._load_direction(heading, cell)
                self._direction = cell

    def update(self, ticks, active, heading=None):
        """Advance from the executor's tick count; True when the column changed."""
        if not active:
            changed = self._column != self.first
            self._column = self.first
            self._heading = None
            return changed
        if heading is not None:
            cell = walk_cell(heading)
            if cell is not None:
                self._heading = heading
                if cell not in self._directions:
                    self._load_direction(heading, cell)
                self._direction = cell
        if ticks is None or not self._directions:
            return False
        return self._set((self.first + max(0, int(ticks) - 1)) % WALK_COLUMNS)

    def _load_direction(self, heading, cell):
        try:
            frames, _rect = walk_cycle(self._save, self._worn, heading)
        except WearStaticError as exc:
            self._reason = str(exc)
            return False
        self._directions[cell] = frames
        self._reason = None
        return True

    def _set(self, column):
        if column == self._column:
            return False
        self._column = column
        return True

    def frame(self):
        frames = self.frames
        return frames[self._column] if frames else None

    @property
    def frames(self):
        return self._directions.get(self._direction, ())

    @property
    def direction(self):
        return self._direction

    def anchor(self):
        frames = self.frames
        width = frames[0].width if frames else 57
        return walk_anchor(width, self._direction[1])

    @property
    def column(self):
        return self._column if self.frames else None

    @property
    def detail(self):
        base = ('Training walk: wear.pak %s %s r%dc%d PORT_ONLY '
                '(order transfer CONDITIONAL; row fold and initial phase '
                'PORT_ONLY; support = rt_go HAD local point)'
                % (POSE_PROFILE, WALK_ACTION, self._direction[0],
                   self._column))
        if self._detail:
            base = self._detail + '; ' + base
        if self._reason:
            base += '; direction kept, load refused: %s' % self._reason
        return base

def training_wear_frame(save_sha256, worn):
    """{'sprite'|None, 'reason', 'details', 'pose', 'base_rect', ...}.

    Cached by (save sha, worn signature): a changed save or worn set can
    never receive a stale frame; an unchanged one never re-parses the
    archive during a refresh.
    """
    signature = (save_sha256, tuple((r.item_reference, r.kind)
                                    for r in worn or ()))
    hit = _CACHE.get(signature)
    if hit is not None:
        return _lru_hit(_CACHE, signature)
    result = _resolve(save_sha256, worn)
    if result.get('transient'):
        # A temporary read failure is retried on the next refresh, never
        # pinned in the cache for this save and worn set.
        return result
    _lru_put(_CACHE, signature, result, _CACHE_LIMIT)
    return result


def _resolve(save_sha256, worn):
    result = {'sprite': None, 'reason': None, 'pose': None, 'base_rect': None,
              'silhouette_pixels': None, 'profile': POSE_PROFILE,
              'worn_layers': None, 'cycle': (), 'cycle_reason': None,
              'cycle_detail': None}
    if save_sha256 is None:
        result['reason'] = 'no save loaded'
        result['details'] = _details(False, result['reason'])
        return result
    if save_sha256 != TRAINED_SAVE_SHA256:
        result['reason'] = ('save sha256 %s is not the verified %s'
                            % (save_sha256[:12], TRAINED_SAVE_SHA256[:12]))
        result['details'] = _details(False, result['reason'])
        return result
    from item_labels import load_item_labels
    from wear_resource import resource_directories
    from wear_slots import load_wear_slots
    try:
        wear = wear_pak()
        entries = worn_layer_set(worn, load_item_labels(),
                                 load_wear_slots(),
                                 resource_directories(wear))
        if TRAINED_WORN and entries != TRAINED_WORN:
            raise WearStaticError(
                'worn set differs from the verified set',
                measured=','.join('%s/%s' % (k, g) for k, g, _t in entries),
                expected=','.join('%s/%s' % (k, g) for k, g, _t in
                                 TRAINED_WORN))
        result['worn_layers'] = [[k, g] for k, g, _t in entries]
        result['_wear'] = wear
        result['_entries'] = entries
        # The canonical stance row is assembled once and shared: the
        # static pose IS its column 1, so resolving the appearance never
        # assembles that column twice, and every window reuses the row.
        # The cycle is an extension, never a condition of the static pose:
        # an unavailable cycle is reported and the static pose is then
        # assembled on its own.
        try:
            entry = _direction_row(
                _row_key(wear, entries, POSE_ACTION, STANCE_ROW),
                lambda: assemble_cycle(wear, worn_entries=entries,
                                       meta_cell=POSE_CELL))
        except WearStaticError as exc:
            result['cycle_reason'] = str(exc)
            assembly, base_rect, bbox = assemble_pose(wear,
                                                      worn_entries=entries)
        else:
            frames, cycle_rect, meta = entry['straight']
            assembly, base_rect, bbox = meta
            result['cycle'] = frames
            del cycle_rect
        result['pose'] = {'profile': POSE_PROFILE, 'action': POSE_ACTION,
                          'cell': list(POSE_CELL),
                          'admissible_orders': assembly.orders}
        result['base_rect'] = list(base_rect)
        result['sprite'] = _pose_frame(assembly, base_rect, bbox)
        result['silhouette_pixels'] = len(assembly.colours)
        if result['cycle']:
            result['cycle_detail'] = _cycle_details(
                len(result['cycle']), STANCE_TICK_MS, STANCE_FIRST_COLUMN)
        elif result['cycle_reason']:
            result['cycle_detail'] = ('stance cycle unavailable: %s'
                                      % result['cycle_reason'])
    except WearStaticError as exc:
        result['reason'] = str(exc)
        result['details'] = _details(False, result['reason'])
        return result
    except OSError as exc:
        # An expected read failure of the optional appearance resources
        # (missing archive, denied access, truncated sheet): the previous
        # appearance is kept with the concrete reason and the failure is
        # retried later. Programming errors still propagate.
        result['reason'] = '%s while reading the wear resources: %s' % (
            type(exc).__name__, exc)
        result['details'] = _details(False, result['reason'])
        result['transient'] = True
        return result
    result['details'] = _details(
        True, extra='; save %s; %d silhouette pixels'
                    % (save_sha256[:12], result['silhouette_pixels']))
    return result
