"""Experimental GoldenLand II v17 save preparation, never in-place.

    python -m replay.save_editor --slot 4
    python -m replay.save_editor --slot 4 --life 3 --install 10
    python -m replay.save_editor --slot 1 --move-item 2 6 297 --move-item 2 6 381
    python -m replay.save_editor --slot 1 --swap-worn-pair rings
    python -m replay.save_editor --slot 2 --xp 15300 --move-item 1 29 236 --zero-worn-mod 7 0 --zero-worn-mod 7 1

Install after the disposable runner resets work, before opening the load menu.
Only a vacant work slot is allowed. The adjacent experimental JSON is the
provenance marker; changing the native menu tag would alter the original header.
"""
import argparse
import hashlib
import json
from pathlib import Path
import struct
import zlib

from automation.host_paths import assert_writable_target, resolve_host_path
from replay import save_reader as sav


# kind, screen-left and screen-right flags; see slot1_paired_cells.json.
_PAIRED_CELLS = {'rings': (17, 0x10000, 0x20000),
                 'bracelets': (15, 0x40000, 0x80000)}


class NativeSave:
    """Keep the world editable and the header and level streams opaque."""

    def __init__(self, data: bytes):
        sav.load_header(data)
        try:
            size, compressed = struct.unpack_from('<II', data, sav.WORLD_OFF)
            end = sav.STREAM_OFF + compressed
            stream = zlib.decompressobj()
            world = stream.decompress(memoryview(data)[sav.STREAM_OFF:end])
            if not stream.eof or stream.unused_data or len(world) != size:
                raise sav.SavError('world zlib stream is not exactly framed')
            # Validate every level, including its zlib checksum, without
            # decoding/re-encoding opaque per-level fields on output.
            last = end + 4
            for _, _, _, last in sav.iter_records(data):
                pass
            if last != len(data):
                raise sav.SavError('trailing data after level records')
        except (zlib.error, struct.error, UnicodeDecodeError) as exc:
            raise sav.SavError('invalid native save: %s' % exc) from exc
        self.area = sav.load_info_area_key(world)
        self.original_life = sav.load_hero_root_state(world).current_life
        # A marker inside a screenshot or another chunk is not an edit target.
        pos = 0
        while pos < len(world):
            tag, length = struct.unpack_from('<8sI', world, pos)
            pos += 12
            if tag == b'BT_HERO ':
                break
            pos += length
        if (tag != b'BT_HERO ' or pos + length != len(world)
                or pos != world.index(b'BT_HERO ') + 12):
            raise sav.SavError('expected final top-level BT_HERO')
        self._life_offset = pos + sav.HERO_ROOT_LIFE_OFFSET
        self._source = data
        self._vars_changes = []
        self._worn_changes = []
        self._moves = []
        self._swaps = []
        self._child_changes = []
        self._tail = end
        self._world = bytearray(world)

    @property
    def life(self):
        return struct.unpack_from('<i', self._world, self._life_offset)[0]

    @life.setter
    def life(self, value):
        if type(value) is not int or not 1 <= value <= 0x7fffffff:
            raise sav.SavError('LIFE must be a positive signed dword')
        struct.pack_into('<i', self._world, self._life_offset, value)

    @property
    def energy(self):
        return struct.unpack_from('<i', self._world, self._life_offset + 4)[0]

    @energy.setter
    def energy(self, value):
        if type(value) is not int or not 0 <= value <= 0x7fffffff:
            raise sav.SavError('ENERGY must be a non-negative signed dword')
        struct.pack_into('<i', self._world, self._life_offset + 4, value)

    def sheet_dword(self, index):
        if type(index) is not int or not 0 <= index < 71:
            raise sav.SavError('sheet dword index out of range')
        return struct.unpack_from(
            '<i', self._world, self._life_offset - 0x128 + 12 + 4 * index)[0]

    def set_sheet_dword(self, index, value):
        """Set one Hero sheet dword (0..6 attributes, 11..42 skills region)."""
        if type(index) is not int or not 0 <= index < 71:
            raise sav.SavError('sheet dword index out of range')
        if type(value) is not int or not -0x80000000 <= value <= 0x7fffffff:
            raise sav.SavError('sheet dword must be a signed dword')
        struct.pack_into('<i', self._world,
                         self._life_offset - 0x128 + 12 + 4 * index, value)

    def set_child_sheet_dword(self, name_id, index, value):
        """Set one block dword of a placed child by its lit-name id.

        The child is found structurally (load_hero_tail); its 71-dword
        block is the same shape as the root block. Only one child may
        carry the id.
        """
        if type(index) is not int or not 0 <= index < 71:
            raise sav.SavError('sheet dword index out of range')
        if type(value) is not int or not -0x80000000 <= value <= 0x7fffffff:
            raise sav.SavError('sheet dword must be a signed dword')
        tail = sav.load_hero_tail(bytes(self._world))
        matches = [child for child in tail.children
                   if child.name_id == name_id]
        if len(matches) != 1:
            raise sav.SavError(
                'expected exactly one child with lit-name id %d' % name_id)
        offset = (self._life_offset - sav.HERO_ROOT_LIFE_OFFSET
                  + matches[0].attrs_offset + 4 * index)
        struct.pack_into('<i', self._world, offset, value)
        self._child_changes.append(dict(name_id=name_id, index=index,
                                        value=value, world_offset=offset))

    def zero_skills(self):
        """Zero the skills region (sheet dwords 11..42) for controlled trials."""
        for index in range(11, 43):
            self.set_sheet_dword(index, 0)

    def swap_worn_pair(self, pair):
        """Exchange sides of one or two worn items without reordering records."""
        if pair not in _PAIRED_CELLS:
            raise sav.SavError('expected rings or bracelets')
        if self._moves:
            raise sav.SavError('swap pairs before moving records')
        kind, left, right = _PAIRED_CELLS[pair]
        mask = left | right
        body = memoryview(self._world)[self._life_offset - sav.HERO_ROOT_LIFE_OFFSET:]
        cells = {}
        for group, index, item, _, _ in sav._owner_records(body):
            if group != 2:
                continue
            actual, flags = struct.unpack_from('<II', body, item + 8)
            side = flags & mask
            if actual != kind and not side:
                continue
            if actual != kind or side not in (left, right) or side in cells:
                raise sav.SavError('ambiguous paired cell flags')
            cells[side] = (index, item + 12, flags)
        if not cells:
            raise sav.SavError('both paired cells are empty')
        for _, offset, flags in cells.values():
            struct.pack_into('<I', body, offset, flags ^ mask)
        self._swaps.append(dict(pair=pair,
                                left_before=cells[left][0] if left in cells else None,
                                right_before=cells[right][0] if right in cells else None))

    def move_item(self, group, index, reference):
        """Append a complete record to the opposite group, without gameplay checks.

        Use current ordinals. Keep both groups populated: empty-group framing
        is outside the measured transfer. Move before editing modifier offsets.
        Rings and bracelets use the first free cell (screen left first by
        editor convention). Except for these and torso/leg clothing, records
        move raw. The game may return ineligible items to the backpack.
        """
        if (type(group) is not int or group not in (1, 2)
                or type(index) is not int or index < 0 or type(reference) is not int):
            raise sav.SavError('expected group 1 or 2, non-negative index and reference')
        if self._worn_changes:
            raise sav.SavError('move items before editing modifiers')
        body = memoryview(self._world)[self._life_offset - sav.HERO_ROOT_LIFE_OFFSET:]
        counts = [0, 0, 0]
        headers = {}
        selected = None
        occupied = 0
        for owner, ordinal, item, extras, count in sav._owner_records(body):
            if ordinal == 0:
                headers[owner] = item - 8  # presence and count
            counts[owner] += 1
            if owner == 2:
                occupied |= struct.unpack_from('<I', body, item + 12)[0]
            end = extras + count * 0x14
            if (owner, ordinal) == (group, index):
                selected = item, end
        if selected is None:
            raise sav.SavError('item ordinal not found')
        first, last = selected
        if struct.unpack_from('<I', body, first + 0xa8)[0] != reference:
            raise sav.SavError('item reference mismatch')
        dest = 3 - group
        if counts[group] < 2 or not counts[dest]:
            raise sav.SavError('both groups must remain populated')

        # A group-only transfer applies bonuses but leaves both icons floating.
        # See tests/fixtures/slot1_editor_flags.json (matched native reloads).
        kind, flags = struct.unpack_from('<II', body, first + 8)
        cell = {12: 0x100000, 14: 0x200000}.get(kind, 0)
        for accessory, left, right in _PAIRED_CELLS.values():
            if kind != accessory:
                continue
            cell = flags & (left | right)
            if dest == 2:
                if cell:
                    raise sav.SavError('backpack item already has a paired cell')
                if occupied & left and occupied & right:
                    raise sav.SavError('both paired cells are occupied')
                cell = right if occupied & left else left
            elif cell not in (left, right):
                raise sav.SavError('ambiguous paired cell flags')
            break
        if dest == 2 and occupied & cell:
            raise sav.SavError('clothing cell already occupied')
        updated = flags | cell if dest == 2 else flags & ~cell

        # Rotate only the affected span, including the worn header. The
        # backpack header and everything following the worn list stay put.
        worn = headers[2]
        if group == 1:
            body[first:end] = b''.join((body[last:end], body[first:last]))
            worn -= last - first
            appended = end - (last - first)
        else:
            body[worn:last] = b''.join((body[first:last], body[worn:first]))
            appended = worn
            worn += last - first
        if updated != flags:
            struct.pack_into('<I', body, appended + 12, updated)
        counts[group] -= 1
        counts[dest] += 1
        struct.pack_into('<I', body, headers[1] + 4, counts[1])
        struct.pack_into('<I', body, worn + 4, counts[2])
        self._moves.append(dict(group=group, index=index, reference=reference,
                                destination=dest, appended_index=counts[dest] - 1,
                                cell_mask=cell, flags_before=flags, flags_after=updated))

    def zero_worn_mod_amounts(self, *, target=None):
        """Zero all worn amounts or one (item ordinal, extra ordinal), both zero-based."""
        if target is not None and (not isinstance(target, tuple) or len(target) != 2
                                   or any(type(i) is not int or i < 0 for i in target)):
            raise sav.SavError('expected non-negative worn item and modifier indices')
        start = self._life_offset - sav.HERO_ROOT_LIFE_OFFSET
        body = memoryview(self._world)[start:]
        # Exhaust the validated walk before writing even a single selected row.
        changes = []
        for group, index, item, extras, count in sav._owner_records(body):
            if group != 2 or not count:
                continue
            for row in range(count):
                if target is not None and target != (index, row):
                    continue
                offset = extras + row * 0x14
                effect, amount = struct.unpack_from('<Ii', body, offset)
                changes.append(dict(item=index, modifier=row, effect=effect,
                                    reference=struct.unpack_from('<I', body, item + 0xa8)[0],
                                    before=amount, after=0, world_offset=start + offset + 4))
        if target is not None and not changes:
            raise sav.SavError('worn modifier not found')
        for change in changes:
            struct.pack_into('<i', self._world, change['world_offset'], 0)
        self._worn_changes.extend(changes)
        return len(changes)

    def set_var(self, name, value):
        """Set one numeric BT_VARS value by name (structural edit).

        Parses the chunk with bt_vars, rewrites it with
        write_vars_full, and splices it into the world. A value-only
        edit keeps the chunk length, so downstream offsets stay
        stable (asserted); unknown/duplicate names refuse without
        writes.
        """
        from replay.bt_vars import load_vars_full, write_vars_full
        from replay.world_chunks import split_world
        world = bytes(self._world)
        start = world.index(b'BT_VARS ')
        length, = struct.unpack_from('<I', world, start + 8)
        rows = load_vars_full(world[start:start + 12 + length])
        hits = [i for i, (n, _v, _k) in enumerate(rows) if n == name]
        if not hits:
            raise sav.SavError('BT_VARS name not found: %s' % name)
        if len(hits) > 1:
            raise sav.SavError('BT_VARS name is duplicated: %s' % name)
        rows[hits[0]] = (name, float(value), rows[hits[0]][2])
        new_chunk = write_vars_full(rows)
        old_chunk = world[start:start + 12 + length]
        if len(new_chunk) != len(old_chunk):
            raise sav.SavError('BT_VARS rewrite changed chunk length')
        self._world[start:start + len(old_chunk)] = new_chunk
        self._vars_changes.append({'name': name,
                                   'value': float(value)})
        # Lengths are equal by construction, so offsets are stable;
        # split_world validates the tiling after the splice.
        split_world(bytes(self._world))

    def rebuild(self) -> bytes:
        """Recompress even an unchanged world; zlib writes its Adler-32."""
        compressed = zlib.compress(self._world, level=9)
        return b''.join((self._source[:sav.WORLD_OFF],
                         struct.pack('<II', len(self._world), len(compressed)),
                         compressed, memoryview(self._source)[self._tail:]))

    def describe(self):
        return {'area': self.area, 'original_life': self.original_life,
                'life': self.life, 'world_life_offset': self._life_offset,
                'vars_changes': [change.copy()
                                 for change in self._vars_changes],
                'worn_changes': [change.copy() for change in self._worn_changes],
                'item_moves': [move.copy() for move in self._moves],
                'pair_swaps': [swap.copy() for swap in self._swaps],
                'child_changes': [change.copy()
                                  for change in self._child_changes],
                'xp': self.sheet_dword(8),
                'source_sha256': hashlib.sha256(self._source).hexdigest()}

    def install(self, slot: int):
        """Publish a marked copy in a free disposable slot, never replace."""
        if type(slot) is not int or not 0 <= slot < 28:
            raise sav.SavError('expected a menu slot from 0 to 27')
        directory = resolve_host_path('runtime_game_work') / 'Saves'
        path = assert_writable_target(directory / ('slot%d.sav' % slot))
        marker = assert_writable_target(path.with_suffix('.experimental.json'))
        if (path != directory / ('slot%d.sav' % slot)
                or marker != path.with_suffix('.experimental.json') or path.exists()):
            raise sav.SavError('expected a vacant disposable save slot')
        data = self.rebuild()
        if sav.load_world(data)[1] != self._world:
            raise sav.SavError('rebuilt world mismatch')
        result = dict(self.describe(), experimental=True, slot=slot,
                      sha256=hashlib.sha256(data).hexdigest())
        with marker.open('x', encoding='utf-8') as out:
            json.dump(result, out, indent=2)
        try:
            out = path.open('xb')
        except OSError:
            marker.unlink()
            raise
        try:
            with out:
                out.write(data)
        except OSError:
            path.unlink()
            marker.unlink()
            raise
        return result


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument('--slot', type=int, help='source slot in disposable base')
    source.add_argument('--source', type=Path, help='read-only source .sav')
    parser.add_argument('--life', type=int, help='current LIFE, not maximum LIFE')
    parser.add_argument('--set-var', nargs=2, action='append', metavar=('NAME', 'VALUE'),
                        help='set one numeric BT_VARS value by name (repeatable)')
    parser.add_argument('--xp', type=int, help='set Hero XP without allocating level-up points')
    parser.add_argument('--swap-worn-pair', choices=_PAIRED_CELLS, action='append',
                        help='exchange sides of one or two worn items before moves; repeatable')
    parser.add_argument('--move-item', type=int, nargs=3, action='append',
                        metavar=('GROUP', 'INDEX', 'REF'),
                        help='transfer between backpack (1) and worn (2), current zero-based '
                             'index; torso/legs or first free ring/bracelet cell (left first), '
                             'other kinds raw; '
                             'repeatable, before modifier edits, no stat checks')
    worn = parser.add_mutually_exclusive_group()
    worn.add_argument('--zero-worn', action='store_true', help='zero all worn modifier amounts')
    worn.add_argument('--zero-worn-mod', type=int, nargs=2, action='append',
                      metavar=('ITEM', 'EXTRA'),
                      help='zero stored amount by zero-based ordinals after moves; repeatable, '
                           'does not guarantee removal of the in-game bonus')
    parser.add_argument('--install', type=int, metavar='FREE_SLOT',
                        help='write a new experimental save in disposable work')
    args = parser.parse_args()
    path = args.source or (resolve_host_path('runtime_base') / 'game' / 'Saves'
                           / ('slot%d.sav' % args.slot))
    try:
        save = NativeSave(path.read_bytes())
        if args.life is not None:
            save.life = args.life
        for var_name, var_value in args.set_var or ():
            save.set_var(var_name, float(var_value))
        if args.xp is not None:
            if args.xp < 0:
                raise sav.SavError('XP must be non-negative')
            save.set_sheet_dword(8, args.xp)
        for pair in args.swap_worn_pair or ():
            save.swap_worn_pair(pair)
        for move in args.move_item or ():
            save.move_item(*move)
        if args.zero_worn and not save.zero_worn_mod_amounts():
            raise sav.SavError('no worn modifiers')
        for target in args.zero_worn_mod or ():
            save.zero_worn_mod_amounts(target=tuple(target))
        if args.install is None:
            result = dict(save.describe(), dry_run=True)
        else:
            result = save.install(args.install)
        print(json.dumps(result, indent=2))
    except (OSError, ValueError) as exc:
        parser.error(str(exc))


if __name__ == '__main__':
    main()
