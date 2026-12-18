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

_BACK = chr(92)
_WEAR_PAK = []
_CACHE = {}
_PLACED = {}


class StaticFrame(object):
    """Presentation stand-in that always returns one assembled frame.

    ``compose_movement_view`` only asks a presentation for ``frame()``, so
    the locomotion producer keeps running untouched while the drawn frame
    stays static. No animation is recovered or claimed.
    """

    def __init__(self, frame):
        self._frame = frame

    def frame(self):
        return self._frame


def admissible_orders(kinds):
    """Orders satisfying the documented constraints; no SEQ sorting."""
    kinds = tuple(sorted(kinds))
    orders = []
    for order in itertools.permutations(kinds):
        rank = {kind: index for index, kind in enumerate(order)}
        if rank.get('base') != 0:
            continue
        if rank['armor'] > rank['elbarms']:
            continue
        if rank['armor'] > rank['weapon']:
            continue
        orders.append(order)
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
        return hit
    from csx import decode as decode_csx
    from wear_formats import had_blocks, iad_blocks, parse_had, parse_iad

    entries = worn_entries or ()
    had = parse_had(wear.read(_BACK.join(['wear', profile,
                                         profile + '.had'])))
    base_record = _record_block(had.records, POSE_TAG, 'base HAD')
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
        block = _record_block(iad, POSE_TAG, 'worn IAD %s' % group)
        (h1, t1), _ = iad_blocks(block)
        sheet_member = _BACK.join(['wear', profile, kind, group.lower(),
                                   'animation', action + '.csx'])
        if sheet_member not in wear.by_name:
            raise WearStaticError('missing resource', member=sheet_member)
        sheet = decode_csx(wear.read(sheet_member))
        grid = _tiling(sheet, h1[0], len(t1) // h1[0], kind)
        placed.append((kind, sheet, grid, h1[3], h1[4]))
    if len(_PLACED) > 8:
        _PLACED.clear()
    _PLACED[cache_key] = placed
    return placed


def _assemble_placed(placed, cell):
    """(assembly, base_rect, silhouette_bbox) of one cell of placed layers."""
    layers = []
    for kind, sheet, grid, x, y in placed:
        layers.append(cut_layer(sheet, grid, kind, cell[0], cell[1], x, y))
    orders = admissible_orders([layer.kind for layer in layers])
    if not orders:
        raise WearStaticError('no admissible orders', cell=cell)
    assembly = assemble(layers, orders)
    base = [layer for layer in layers if layer.kind == 'base'][0]
    base_rect = (base.x, base.y, int(base.pixels.shape[1]),
                 int(base.pixels.shape[0]))
    points = list(assembly.colours) + [tuple(a['canvas'])
                                      for a in assembly.ambiguous]
    bbox = (min(p[0] for p in points), min(p[1] for p in points),
            max(p[0] for p in points), max(p[1] for p in points))
    return assembly, base_rect, bbox


def assemble_pose(wear, profile=POSE_PROFILE, action=POSE_ACTION,
                  cell=POSE_CELL, worn_entries=None):
    """(assembly, base_rect, silhouette_bbox) for one explicit cell."""
    placed = descriptors(wear, profile, action, worn_entries)
    return _assemble_placed(placed, cell)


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


def assemble_cycle(wear, worn_entries=None, row=STANCE_ROW,
                   columns=STANCE_COLUMNS):
    """(frames, base_rect) - every column of the stance row, base-rect crops.

    One decode serves all columns; each column must pass the same
    publication checks as the static pose, and all columns must share the
    one base rectangle (never centred per column).
    """
    placed = descriptors(wear, worn_entries=worn_entries)
    frames, rects = [], []
    for column in range(columns):
        assembly, base_rect, bbox = _assemble_placed(placed, (row, column))
        frames.append(_pose_frame(assembly, base_rect, bbox))
        rects.append(base_rect)
        if len(set(rects)) != 1:
            raise WearStaticError(
                'cycle frames have different base rectangles',
                rectangles=rects)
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

    def activate(self, save_sha256, worn):
        """Bind this window to the save's cycle; a changed save restarts."""
        resolved = training_wear_frame(save_sha256, worn)
        frames = resolved.get('cycle') or ()
        key = (save_sha256,
               tuple((r.item_reference, r.kind) for r in worn or ()))
        if frames is not self._frames or key != self._key:
            self._frames = frames
            self._key = key
            self._base = None
            self._column = self.first
        self._detail = resolved.get('cycle_detail') \
            or resolved.get('details')
        return bool(self._frames)

    def update(self, clock_ms, active):
        """Advance from the clock; True when the drawn column changed."""
        if not active:
            changed = self._base is not None or self._column != self.first
            self._base = None
            self._column = self.first
            return changed
        if clock_ms is None or not self._frames:
            return False
        if self._base is None or clock_ms < self._base:
            self._base = clock_ms
            return self._set(self.first)
        column = (self.first + (clock_ms - self._base) // self.tick_ms) \
            % len(self._frames)
        return self._set(column)

    def _set(self, column):
        if column == self._column:
            return False
        self._column = column
        return True

    def frame(self):
        return self._frames[self._column] if self._frames else None

    @property
    def column(self):
        return self._column if self._frames else None

    @property
    def frames(self):
        return self._frames

    @property
    def detail(self):
        return self._detail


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
        return hit
    result = _resolve(save_sha256, worn)
    if result.get('transient'):
        # A temporary read failure is retried on the next refresh, never
        # pinned in the cache for this save and worn set.
        return result
    if len(_CACHE) > 8:
        _CACHE.clear()
    _CACHE[signature] = result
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
        assembly, base_rect, bbox = assemble_pose(wear, worn_entries=entries)
        result['pose'] = {'profile': POSE_PROFILE, 'action': POSE_ACTION,
                          'cell': list(POSE_CELL),
                          'admissible_orders': assembly.orders}
        result['base_rect'] = list(base_rect)
        result['worn_layers'] = [[k, g] for k, g, _t in entries]
        result['sprite'] = _pose_frame(assembly, base_rect, bbox)
        result['silhouette_pixels'] = len(assembly.colours)
        # The cycle is an extension, never a condition of the static pose:
        # an unavailable cycle is reported and the static pose stays.
        try:
            frames, cycle_rect = assemble_cycle(wear, worn_entries=entries)
        except WearStaticError as exc:
            result['cycle_reason'] = str(exc)
        else:
            if cycle_rect != base_rect:
                result['cycle_reason'] = (
                    'cycle base rectangle %r differs from the pose %r'
                    % (cycle_rect, base_rect))
            else:
                result['cycle'] = frames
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
