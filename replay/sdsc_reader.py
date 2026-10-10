"""BLK_SDSC static-placement reader over real level binaries.

Native contract (iteration 728, surveyed walk of l1_3.lvl/tl14.lvl):
`[u32 count][records of magic/u16-pair + 4xu32 + bare name]` with
fields (kind, sub, a, x, y, name). kind/sub is (1,2) or (3,2); a is an
undecoded u32; x/y are stored pixel positions; the name runs namelen
bytes in [A-Za-z0-9_.'!- ]. Exact-residue closure holds on 175/175
levels. Field semantics beyond positions are not claimed.
"""
import struct

from lvl_reader import LvlError, load_level

_NAME_CHARS = frozenset(b'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
                        b'abcdefghijklmnopqrstuvwxyz0123456789_.\'!- ')


def read_sdsc(level):
    """[(kind, sub, a, x, y, name)] for the level's BLK_SDSC."""
    block = level.first('BLK_SDSC')
    if block is None:
        raise LvlError('BLK_SDSC absent')
    data = block.data
    if len(data) < 4:
        raise LvlError('BLK_SDSC payload %d bytes, too short for a count'
                       % len(data))
    count, = struct.unpack_from('<I', data, 0)
    records = []
    pos = 4
    for _ in range(count):
        if pos + 20 > len(data):
            raise LvlError('BLK_SDSC record overruns payload at %d' % pos)
        kind, sub = struct.unpack_from('<2H', data, pos)
        if (kind, sub) not in ((1, 2), (3, 2)):
            raise LvlError('BLK_SDSC record at %d has magic (%d,%d)'
                           % (pos, kind, sub))
        a, x, y, namelen = struct.unpack_from('<4I', data, pos + 4)
        name = data[pos + 20:pos + 20 + namelen]
        if (len(name) != namelen
                or any(byte not in _NAME_CHARS for byte in name)):
            raise LvlError('BLK_SDSC bad name at %d' % pos)
        records.append((kind, sub, a, x, y, name.decode('ascii')))
        pos += 20 + namelen
    if pos != len(data):
        raise LvlError('BLK_SDSC residue %d bytes' % (len(data) - pos))
    if len(records) != count:
        raise LvlError('BLK_SDSC count %d != %d records'
                       % (count, len(records)))
    return records


def load_sdsc(levels_pak, level_key):
    """SDSC records for a levels-pak .lvl key."""
    return read_sdsc(load_level(levels_pak, level_key))
