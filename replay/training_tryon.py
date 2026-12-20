"""Isolated equipment try-on over the read-only RL_5 save snapshot.

PORT_ONLY. The trial set is two local lists copied from the loaded save
records; the save file, the combat resources, the hero's stats and the map
appearance are never changed. A record instance is identified by its origin
list, index and full record - ``item_reference`` repeats across instances
(96 unique references in 124 wallet rows of the trained save) and is never
used as an instance id.

The supported goal is one slot: the worn diadem
(``Diadem_goluboy``/``HLM_1_05_2``) in the helmet layer, whose wear kind maps
to the ``head`` slot in :data:`SLOT_OF_KIND`. Another slot is added to that
table and gets its own IAD/HAD cell through the same model - nothing here is
special-cased to the diadem beyond the table entry.
"""
from __future__ import annotations

SLOT_OF_KIND = {'helmet': 'head'}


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
    """One trial set over one loaded save snapshot; records are copied.

    ``worn`` and ``wallet_items`` are the save's read-only records. The
    session never mutates them: it keeps its own two lists and restores the
    originals by identity, in order.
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
        self.taken = None
        self.generation = 0

    # -- identity -------------------------------------------------------
    def describe(self, record):
        return resolve_worn(record, self._labels, self._slots,
                            self._directories)

    def slot_records(self, slot='head'):
        """[(index, record, resolved)] of the worn records in one slot."""
        rows = []
        for index, record in enumerate(self.worn):
            resolved = self.describe(record)
            if resolved.get('slot') == slot:
                rows.append((index, record, resolved))
        return rows

    def head_slot(self):
        """(index, record, resolved) of the unique head layer, or None."""
        rows = self.slot_records('head')
        return rows[0] if len(rows) == 1 else None

    # -- trial set ------------------------------------------------------
    def snapshot(self):
        return {
            'worn': list(self.worn),
            'backpack': list(self.backpack),
            'taken': (None if self.taken is None else {
                'slot': self.taken['slot'],
                'index': self.taken['index'],
                'record': self.taken['record']}),
            'active': self.taken is not None,
            'generation': self.generation,
        }

    def take(self, slot='head', index=None, record=None):
        """Move ONE worn record of the slot into the trial backpack."""
        if self.taken is not None:
            raise TryOnError('the try-on already holds one record',
                             slot=self.taken['slot'])
        candidates = [row[0] for row in self.slot_records(slot)]
        if index is not None:
            if index not in candidates:
                raise TryOnError('the selection is not a worn %s record'
                                 % slot, index=index)
            if record is not None and self.worn[index] != record:
                raise TryOnError('the selection is stale', index=index)
            candidates = [index]
        if len(candidates) != 1:
            raise TryOnError('no unique worn record for the slot',
                             slot=slot, matches=len(candidates))
        index = candidates[0]
        chosen = self.worn[index]
        del self.worn[index]
        self.backpack.append(chosen)
        self.taken = {'slot': slot, 'index': index, 'record': chosen}
        return self.taken

    def token(self):
        """Identity of the current transfer: generation, origin, record."""
        if self.taken is None:
            return None
        return (self.generation, self.taken['index'], self.taken['record'])

    def put_back(self):
        """Return the same instance to its original place, order preserved."""
        if self.taken is None:
            raise TryOnError('nothing is in the try-on backpack')
        taken = self.taken
        if not self.backpack or self.backpack[-1] is not taken['record']:
            raise TryOnError('the trial backpack changed')
        self.backpack.pop()
        self.worn.insert(taken['index'], taken['record'])
        if tuple(self.worn) != self.original_worn:
            self.reset()
            raise TryOnError('the restored worn set differs from the snapshot')
        self.taken = None
        return self.snapshot()

    def reset(self):
        """Drop the trial set: the original two lists, in order."""
        self.worn = list(self.original_worn)
        self.backpack = list(self.original_wallet)
        self.taken = None
        self.generation += 1
        return self.snapshot()

    def close(self):
        """Retire this session; tokens from it can never match again."""
        self.generation += 1
        self.taken = None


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


def pose_pair(wear, entries, slot='head'):
    """({'original','trial'}, base_rect, diff) for one slot removed.

    The trial set excludes only the layers of the slot (the diadem is the
    only layer of the head slot); every lower layer, the base and the
    placement stay the model's own. Nothing is masked after composition.
    """
    import numpy as np
    kept = tuple(entry for entry in entries
                 if SLOT_OF_KIND.get(entry[0]) != slot)
    if len(kept) == len(entries):
        raise TryOnError('the slot has no worn layer', slot=slot)
    original, rect, orders = stance_poses(wear, entries)
    trial, trial_rect, trial_orders = stance_poses(wear, kept)
    if rect != trial_rect:
        raise TryOnError('the poses have different base rectangles',
                         original=list(rect), trial=list(trial_rect))
    from training_wear import POSE_CELL
    column = POSE_CELL[1]
    a = np.asarray(original[column].convert('RGBA'))
    b = np.asarray(trial[column].convert('RGBA'))
    changed = np.any(a != b, axis=2)
    ys, xs = np.nonzero(changed)
    return {'original': original[column], 'trial': trial[column]}, rect, {
        'cell': list(POSE_CELL),
        'changed_pixels': int(changed.sum()),
        'diff_bbox': (None if not len(xs) else
                      [int(xs.min()), int(ys.min()),
                       int(xs.max()), int(ys.max())]),
        'opaque_original': int((a[..., 3] > 0).sum()),
        'opaque_trial': int((b[..., 3] > 0).sum()),
        'orders_original': [list(order) for order in orders],
        'orders_trial': [list(order) for order in trial_orders],
    }
