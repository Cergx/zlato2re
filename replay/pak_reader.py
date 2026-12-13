"""Reader for Burut PAK archives.

Layout (PROVEN_STATIC, see AUTONOMOUS_RE_STATE.md):
    'PAK ' | u32 header_word | u32 entry_count | index of
    {u32 namelen, name (CP1251), u32 a, u32 b} | data region

    a = uncompressed size, b = file offset of the entry's data.
    Each data entry is: u32 codec | u32 compressed_size | payload
    codec 1 = zlib, codec 0 = stored.

Stdlib only.
"""
import struct
import zlib

MAGIC = b'PAK '
CODEC_STORED = 0
CODEC_ZLIB = 1


class PakError(Exception):
    pass


class Entry:
    __slots__ = ('name', 'usize', 'offset')

    def __init__(self, name, usize, offset):
        self.name = name
        self.usize = usize
        self.offset = offset

    def __repr__(self):
        return 'Entry(%r, usize=%d, offset=%#x)' % (self.name, self.usize, self.offset)


def read_index(data):
    """Return (header_word, [Entry, ...]). Validates the index against the data region."""
    if data[:4] != MAGIC:
        raise PakError('bad magic %r' % data[:4])
    header_word, count = struct.unpack_from('<II', data, 4)
    entries = []
    pos = 12
    for _ in range(count):
        namelen, = struct.unpack_from('<I', data, pos)
        pos += 4
        name = data[pos:pos + namelen].decode('cp1251')
        pos += namelen
        usize, offset = struct.unpack_from('<II', data, pos)
        pos += 8
        entries.append(Entry(name, usize, offset))
    # The first entry's data offset must equal the end of the index.
    if entries and entries[0].offset != pos:
        raise PakError('first entry offset %#x != index end %#x' % (entries[0].offset, pos))
    return header_word, entries


def extract(data, entry):
    codec, = struct.unpack_from('<I', data, entry.offset)
    if codec == CODEC_ZLIB:
        # zlib records carry a real compressed_size; honour it exactly.
        clen, = struct.unpack_from('<I', data, entry.offset + 4)
        obj = zlib.decompressobj()
        out = obj.decompress(data[entry.offset + 8:entry.offset + 8 + clen], entry.usize + 1)
        if not obj.eof:
            raise PakError('%r: zlib stream did not end within csize' % entry.name)
        out += obj.flush()
    elif codec == CODEC_STORED:
        # A stored record is [u32 0][payload] - a FOUR-byte header. Its second word is
        # not a csize (measured: 621301058 for a 9480-byte entry, i.e. 65538x usize);
        # it is payload data. Reading at b+8 runs 4 bytes long.
        out = data[entry.offset + 4:entry.offset + 4 + entry.usize]
    else:
        raise PakError('unknown codec %d for %r' % (codec, entry.name))
    if len(out) != entry.usize:
        raise PakError('%r: got %d bytes, index says %d' % (entry.name, len(out), entry.usize))
    return out


_SHARED_PAKS = {}


def shared_pak(path):
    """Process-wide Pak instance cache keyed by (realpath, size, mtime_ns).

    Session construction otherwise re-reads the full archive (levels.pak
    is 402 MB) on every instance. Fault injection uses _ReloadingPak,
    which bypasses this helper and still re-reads per access.
    """
    import os
    if os.environ.get('ZLATO2RE_DISABLE_PAK_CACHE'):
        return Pak(path)
    try:
        st = os.stat(path)
        key = (os.path.realpath(path), st.st_size, st.st_mtime_ns)
    except Exception:
        return Pak(path)
    cached = _SHARED_PAKS.get(key)
    if cached is not None:
        return cached
    if len(_SHARED_PAKS) >= 8:
        _SHARED_PAKS.clear()
    pak = Pak(path)
    _SHARED_PAKS[key] = pak
    return pak


class Pak:
    def __init__(self, path):
        self.path = path
        with open(path, 'rb') as f:
            self.data = f.read()
        self.header_word, self.entries = read_index(self.data)
        self.by_name = {e.name: e for e in self.entries}

    def __len__(self):
        return len(self.entries)

    def __contains__(self, name):
        return name in self.by_name

    def read(self, name):
        """Return the decompressed bytes for an exact archive name (backslash separators)."""
        return extract(self.data, self.by_name[name])


def _self_check():
    import os
    import sys
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from host_data import pak_data_dir

    base = pak_data_dir()
    checked = 0
    # Independently measured facts: entry counts, first entries, and that the first
    # entry's data offset equals the index end.
    for archive, want_entries, want_first in (
            ('scripts.pak', 4485, 'scripts\\ally_sprite.scr'),
            ('engineres.pak', 1041, 'engineres\\aimed\\body.bmp')):
        path = os.path.join(base, archive)
        if not os.path.exists(path):
            continue
        checked += 1
        p = Pak(path)
        assert len(p) == want_entries, (archive, len(p), want_entries)
        assert p.entries[0].name == want_first, (archive, p.entries[0].name)
        blob = p.read(want_first)
        assert len(blob) == p.by_name[want_first].usize
        print('%-16s %5d entries  first=%-40s %6d bytes OK' %
              (archive, len(p), want_first, len(blob)))

    # Cross-check one named entry against its independently measured uncompressed size.
    path = os.path.join(base, 'scripts.pak')
    if os.path.exists(path):
        p = Pak(path)
        key = 'scripts\\dialogs\\demon.d1.age.cs'
        if key in p:
            blob = p.read(key)
            assert len(blob) == 3710, (key, len(blob))
            checked += 1
            print('cross-check %-32s a=%d decompressed=%d OK' %
                  (key, p.by_name[key].usize, len(blob)))

    # A missing Data dir must NOT read as a green check.
    assert checked, 'no archives found under %s - nothing was verified' % base
    print('pak_reader self-check passed (%d checks)' % checked)


if __name__ == '__main__':
    _self_check()