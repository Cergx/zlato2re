"""Experimental GoldenLand II v17 save preparation, never in-place.

    python -m replay.save_editor --slot 4
    python -m replay.save_editor --slot 4 --life 3 --install 10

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

    def zero_skills(self):
        """Zero the skills region (sheet dwords 11..42) for controlled trials."""
        for index in range(11, 43):
            self.set_sheet_dword(index, 0)

    def zero_worn_mod_amounts(self):
        """Zero modifier amounts on worn-group records (equip-effect control).

        Walks the three root-owner groups exactly as the reader does and
        zeroes the amount dword of every modifier extra of group 2.
        Returns the number of modifier rows touched.
        """
        off = self._life_offset - 0x128 + 3 * 4 + 0x11c + 3 * 4 + 0x600
        touched = 0
        for group in range(3):
            present = struct.unpack_from('<I', self._world, off)[0]
            off += 4
            if not present:
                continue
            count = struct.unpack_from('<I', self._world, off)[0]
            off += 4
            for _ in range(count):
                off += 0xc0
                extra = struct.unpack_from('<I', self._world, off)[0]
                off += 4
                if group == 2:
                    for row in range(extra):
                        struct.pack_into('<i', self._world, off + row * 0x14 + 4, 0)
                        touched += 1
                off += extra * 0x14
        return touched

    def rebuild(self) -> bytes:
        """Recompress even an unchanged world; zlib writes its Adler-32."""
        compressed = zlib.compress(self._world, level=9)
        return b''.join((self._source[:sav.WORLD_OFF],
                         struct.pack('<II', len(self._world), len(compressed)),
                         compressed, memoryview(self._source)[self._tail:]))

    def describe(self):
        return {'area': self.area, 'original_life': self.original_life,
                'life': self.life, 'world_life_offset': self._life_offset,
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
    parser.add_argument('--install', type=int, metavar='FREE_SLOT',
                        help='write a new experimental save in disposable work')
    args = parser.parse_args()
    path = args.source or (resolve_host_path('runtime_base') / 'game' / 'Saves'
                           / ('slot%d.sav' % args.slot))
    try:
        save = NativeSave(path.read_bytes())
        if args.life is not None:
            save.life = args.life
        if args.install is None:
            result = dict(save.describe(), dry_run=True)
        else:
            result = save.install(args.install)
        print(json.dumps(result, indent=2))
    except (OSError, ValueError) as exc:
        parser.error(str(exc))


if __name__ == '__main__':
    main()
