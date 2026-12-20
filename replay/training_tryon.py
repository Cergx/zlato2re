"""Isolated equipment try-on over the read-only RL_5 save snapshot.

PORT_ONLY. The trial set is two local lists copied from the loaded save
records; the save file, the combat resources, the hero's stats and the map
appearance are never changed. A record instance is identified by its origin
position in the loaded worn list plus the record object itself -
``item_reference`` repeats across instances (96 unique references in 124
wallet rows of the trained save) and equal fields of a copy are not identity.

Three slots are supported: head (helmet), body (armor) and legs (elbarms),
mapped from the wear.pak layer kinds in :data:`SLOT_OF_KIND`. Each slot is
moved independently: removing one never renumbers the identity of another,
and the worn list is rebuilt by the original positions, so returning every
slot restores the snapshot exactly. Another slot is added to that table and
gets its own IAD/HAD cell through the same model.
"""
from __future__ import annotations

SLOT_OF_KIND = {'helmet': 'head', 'armor': 'body', 'elbarms': 'legs'}
SLOT_ORDER = ('head', 'body', 'legs')


class TryOnError(ValueError):
    """A named refusal; nothing was transferred."""

    def __init__(self, reason, **detail):
        super().__init__(reason)
        self.reason = reason
        self.detail = detail


def record_fields(record):
    """Every stored field of one owner record."""
    if hasattr(record, '_asdict'):
        return record._asdict()
    return dict(record)


def resolve_worn(record, labels, slots, directories):
    """{'tech','lit','group','kind','slot'} of one worn record.

    The join is the one ``training_wear.worn_layer_set`` uses: item label by
    template uid, herowear slot by tech, wear.pak kind directory by group.
    """
    from training_wear import layer_kind_for_group, WearStaticError
    label = labels.get(record.item_reference) or {}
    entry = slots.get(label.get('tech') or '') or {}
    group = entry.get('group')
    kind = None
    if group:
        try:
            kind = layer_kind_for_group(directories, group)
        except WearStaticError as exc:
            raise TryOnError('the worn item has no wear.pak layer',
                             group=group, detail=str(exc)) from exc
    return {'tech': label.get('tech'), 'lit': label.get('lit'),
            'group': group, 'kind': kind,
            'slot': SLOT_OF_KIND.get(kind)}


class TryOnSession:
    """One trial set over one loaded save snapshot; records are moved.

    ``worn`` and ``wallet_items`` are the save's read-only records. The
    session never mutates them: it keeps its own two lists and moves the
    very record objects between them. A taken record is remembered with its
    origin position, so the worn list is rebuilt in the original order
    whatever the order of removals and returns.
    """

    def __init__(self, worn, wallet_items, labels=None, slots=None,
                 directories=None):
        self._labels = labels or {}
        self._slots = slots or {}
        self._directories = directories or {}
        self.original_worn = tuple(worn)
        self.original_wallet = tuple(wallet_items)
        self.worn = list(self.original_worn)
        self.backpack = list(self.original_wallet)
        self.moves = {}
        self.generation = 0
        self.closed = False

    # -- identity -------------------------------------------------------
    def describe(self, record):
        return resolve_worn(record, self._labels, self._slots,
                            self._directories)

    def slot_records(self, slot):
        """[(index, record, resolved)] of the worn records in one slot."""
        rows = []
        for index, record in enumerate(self.worn):
            resolved = self.describe(record)
            if resolved.get('slot') == slot:
                rows.append((index, record, resolved))
        return rows

    def slot_row(self, slot):
        """(index, record, resolved) of the unique worn layer, or None."""
        rows = self.slot_records(slot)
        return rows[0] if len(rows) == 1 else None

    def slots(self):
        """Supported slots that currently hold exactly one worn record."""
        return tuple(slot for slot in SLOT_ORDER if self.slot_row(slot))

    def taken(self, slot):
        move = self.moves.get(slot)
        return None if move is None else dict(move)

    def active(self):
        return tuple(slot for slot in SLOT_ORDER if slot in self.moves)

    def _check_open(self):
        if self.closed:
            raise TryOnError('the try-on session is closed')

    # -- trial set ------------------------------------------------------
    def snapshot(self):
        return {
            'worn': list(self.worn),
            'backpack': list(self.backpack),
            'taken': {slot: {'origin': move['origin'],
                             'record': move['record']}
                      for slot, move in self.moves.items()},
            'active': list(self.active()),
            'generation': self.generation,
            'closed': self.closed,
        }

    def _origin(self, index, record):
        """Origin position of a worn record by identity, never by equality."""
        for origin, original in enumerate(self.original_worn):
            if original is record:
                return origin
        raise TryOnError('the selection is not a snapshot instance',
                         index=index)

    def take(self, slot, index=None, record=None):
        """Move ONE worn record of the slot into the trial backpack."""
        self._check_open()
        if slot not in SLOT_ORDER:
            raise TryOnError('the slot is not supported', slot=slot)
        if slot in self.moves:
            raise TryOnError('the slot is already in the trial backpack',
                             slot=slot)
        row = self.slot_row(slot)
        if row is None:
            raise TryOnError('no unique worn record for the slot', slot=slot,
                             matches=len(self.slot_records(slot)))
        index_now, chosen, _resolved = row
        if index is not None and index != index_now:
            raise TryOnError('the selection is stale', index=index,
                             worn=index_now)
        if record is not None and record is not chosen:
            raise TryOnError('the selection is stale', index=index_now)
        origin = self._origin(index_now, chosen)
        del self.worn[index_now]
        self.backpack.append(chosen)
        self.moves[slot] = {'origin': origin, 'record': chosen,
                            'backpack_index': len(self.backpack) - 1}
        return dict(self.moves[slot])

    def put_back(self, slot):
        """Return the same instance to its original place, order preserved."""
        self._check_open()
        move = self.moves.get(slot)
        if move is None:
            raise TryOnError('the slot is not in the trial backpack',
                             slot=slot)
        record = move['record']
        index = move['backpack_index']
        if not 0 <= index < len(self.backpack) \
                or self.backpack[index] is not record:
            raise TryOnError('the trial backpack changed', slot=slot,
                             index=index)
        if self.original_worn[move['origin']] is not record:
            raise TryOnError('the record is not the snapshot instance',
                             slot=slot, origin=move['origin'])
        del self.backpack[index]
        for later in self.moves.values():
            if later['backpack_index'] > index:
                later['backpack_index'] -= 1
        kept = self.worn + [record]
        self.worn = [item for item in self.original_worn
                     if any(item is other for other in kept)]
        if len(self.worn) != len(kept):
            raise TryOnError('the worn rebuild lost a record', slot=slot)
        del self.moves[slot]
        if not self.moves:
            if len(self.backpack) != len(self.original_wallet):
                raise TryOnError('the trial backpack is not the snapshot')
            if any(a is not b for a, b in
                   zip(self.worn, self.original_worn)):
                raise TryOnError('the restored worn set differs from the '
                                 'snapshot')
        return self.snapshot()

    def token(self, slot):
        """Identity of one transfer: generation, origin position, record."""
        move = self.moves.get(slot)
        if move is None:
            return None
        return (self.generation, move['origin'], move['record'])

    def reset(self):
        """Drop the trial set: the original two lists, in order."""
        self.worn = list(self.original_worn)
        self.backpack = list(self.original_wallet)
        self.moves = {}
        self.generation += 1
        return self.snapshot()

    def close(self):
        """Retire this session; tokens from it can never match again."""
        self.generation += 1
        self.moves = {}
        self.closed = True


def trial_entries(entries, removed=()):
    """The layer entries left when every layer of the removed slots is out.

    Only whole slots are removed, and a removed slot must own at least one
    layer: a partial transfer is refused instead of being assembled.
    """
    kinds = {kind for kind, slot in SLOT_OF_KIND.items() if slot in removed}
    kept = tuple(entry for entry in entries if entry[0] not in kinds)
    present = {entry[0] for entry in entries}
    for kind in kinds:
        if kind not in present:
            raise TryOnError('the slot has no worn layer', kind=kind)
    return kept


def stance_poses(wear, entries):
    """(frames, base_rect, orders) of the stance row of one layer set.

    Both the original and the trial pose come from this one call shape, so
    the comparison uses the same decode, cell, quantization and placement.
    ``orders`` is the admissible-order list of the remaining layers, the
    consistency check the assembly itself must agree with (EXACT).
    """
    from training_wear import (STANCE_COLUMNS, STANCE_ROW, admissible_orders,
                               assemble_cycle)
    # the base layer is part of the assembly, so it is part of the order
    # check: every admissible order keeps it first
    kinds = ['base'] + [entry[0] for entry in entries]
    orders = admissible_orders(kinds)
    if not orders:
        raise TryOnError('no admissible layer order', kinds=list(kinds))
    frames, rect = assemble_cycle(wear, entries, row=STANCE_ROW,
                                  columns=STANCE_COLUMNS)
    return frames, rect, orders


def _stance_frame(wear, entries):
    """(posed frame of POSE_CELL, base_rect, orders) of one layer set."""
    from training_wear import POSE_CELL
    frames, rect, orders = stance_poses(wear, entries)
    return frames[POSE_CELL[1]], rect, orders


def _pose_diff(original, trial, original_orders, trial_orders, removed):
    """Measured difference of two posed frames on the original grid."""
    import numpy as np
    from training_wear import POSE_CELL
    a = np.asarray(original.convert('RGBA'))
    b = np.asarray(trial.convert('RGBA'))
    changed = np.any(a != b, axis=2)
    ys, xs = np.nonzero(changed)
    return {
        'cell': list(POSE_CELL),
        'removed': list(removed),
        'changed_pixels': int(changed.sum()),
        'diff_bbox': (None if not len(xs) else
                      [int(xs.min()), int(ys.min()),
                       int(xs.max()), int(ys.max())]),
        'opaque_original': int((a[..., 3] > 0).sum()),
        'opaque_trial': int((b[..., 3] > 0).sum()),
        'orders_original': [list(order) for order in original_orders],
        'orders_trial': [list(order) for order in trial_orders],
    }


def pose_pair(wear, entries, removed=()):
    """({'original','trial'}, base_rect, diff) for the removed slots.

    The trial set excludes only the layers of the removed slots; every
    lower layer, the base and the placement stay the model's own. Nothing
    is masked after composition.
    """
    kept = trial_entries(entries, removed)
    original, rect, orders = _stance_frame(wear, entries)
    trial, trial_rect, trial_orders = _stance_frame(wear, kept)
    if rect != trial_rect:
        raise TryOnError('the poses have different base rectangles',
                         original=list(rect), trial=list(trial_rect))
    return {'original': original, 'trial': trial}, rect, _pose_diff(
        original, trial, orders, trial_orders, removed)


class TryOnPoses:
    """Assembled stance poses of one layer set, one entry per removed set.

    The original frame is assembled once; every new trial subset is one
    assembly of the remaining layers. Successful results are kept in a
    bounded LRU local to the try-on window - never in the combat frame
    caches - and a refusal is not cached, so a temporary failure can be
    retried. Every call is timed for the cold-open/repeat measurement.
    """

    def __init__(self, wear, entries, limit=len(SLOT_ORDER) * 2):
        from collections import OrderedDict
        self.wear = wear
        self.entries = tuple(entries)
        self.limit = max(1, limit)
        self._cache = OrderedDict()
        self._original = None
        self.rect = None
        self.timings = []

    def get(self, removed=()):
        import time
        key = tuple(sorted(removed))
        started = time.monotonic()
        if key in self._cache:
            self._cache.move_to_end(key)
            self.timings.append({'removed': list(key), 'cached': True,
                                 'seconds': time.monotonic() - started})
            return self._cache[key]
        if self._original is None:
            self._original = _stance_frame(self.wear, self.entries)
            self.rect = self._original[1]
        kept = trial_entries(self.entries, key)
        trial, rect, trial_orders = _stance_frame(self.wear, kept)
        if rect != self.rect:
            raise TryOnError('the poses have different base rectangles',
                             original=list(self.rect), trial=list(rect))
        original, _original_rect, original_orders = self._original
        entry = {'pose': trial, 'original': original,
                 'diff': _pose_diff(original, trial, original_orders,
                                    trial_orders, key)}
        self._cache[key] = entry
        while len(self._cache) > self.limit:
            self._cache.popitem(last=False)
        self.timings.append({'removed': list(key), 'cached': False,
                             'seconds': time.monotonic() - started})
        return entry
