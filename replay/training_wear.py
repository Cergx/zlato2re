"""Static wear appearance for the Viewer's training mode (PORT_ONLY).

One fixed pose of the equipped hero assembled from ``wear.pak``, offered
ONLY while the skirmish Training is active and ONLY for the verified save
and its verified worn set. Everything here is read from already-loaded
viewer state (``saved_worn``, ``saved_save_sha256``) and the local game
archives: no test fixture, no ``runs`` artifact, no screenshot and no
prepared PNG is opened.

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
    """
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
    return placed


def assemble_pose(wear, profile=POSE_PROFILE, action=POSE_ACTION,
                  cell=POSE_CELL, worn_entries=None):
    """(assembly, base_rect, silhouette_bbox) for one explicit cell."""
    placed = descriptors(wear, profile, action, worn_entries)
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


def _details(active, reason=None, extra=''):
    if active:
        return ('Training wear ON: wear.pak static pose %s/%s r%dc%d '
                '(PORT_ONLY; profile CANDIDATE; RGB565 masked colour; '
                'support = base-rect bottom-centre convention, native '
                'support not established)%s'
                % (POSE_PROFILE, POSE_ACTION, POSE_CELL[0], POSE_CELL[1],
                   extra))
    return 'Training wear OFF, previous appearance kept: %s%s' % (reason,
                                                                 extra)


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
              'worn_layers': None}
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
        from PIL import Image
        sprite = Image.fromarray(frame, 'RGBA')
        result['sprite'] = sprite
        result['silhouette_pixels'] = len(assembly.colours)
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
