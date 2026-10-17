"""BLK_TDSC trigger-descriptor reader over real level binaries.

Native contract (iterations 718/725/726, name-anchored walk of
levels/lvl/l1_3.lvl plus full-corpus closure): `[u32 count][packed
records of 5xu32 + bare name]` with fields (param1, param2, x, y,
number). Headers open with param1 0 or 5; names run in
[A-Za-z0-9_.'!-]; exact-residue closure holds on 175/175 levels.
# The L1_3 T11 tuple has param2=11 and number=21 at name-registry
# ordinal 21; these are distinct fields. Stored x/y are (-1, 2933);
# projection to screen/world is not claimed.
"""
import struct

from lvl_reader import LvlError, load_level

RECORD_HEAD = struct.Struct('<2I2iI')
# Names may contain dots, apostrophes, bangs, hyphens (L29_2.T05_doroga,
# L35_T0_p'ed, L12_!1_T16_into_les). The per-record param1 validation
# (0 or 5 observed) plus exact-residue closure keeps the scan exact:
# 175/175 levels, iteration 726.
_WORD = frozenset(b'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
                  b'abcdefghijklmnopqrstuvwxyz0123456789_.\'!-')


def read_tdsc(level):
    """[(param1, param2, x, y, number, name)] for the level's BLK_TDSC."""
    block = level.first('BLK_TDSC')
    if block is None:
        raise LvlError('BLK_TDSC absent')
    data = block.data
    if len(data) < 4:
        raise LvlError('BLK_TDSC payload %d bytes, too short for a count'
                       % len(data))
    count, = struct.unpack_from('<I', data, 0)
    records = []
    pos = 4
    for _ in range(count):
        if pos + RECORD_HEAD.size + 1 > len(data):
            raise LvlError('BLK_TDSC record overruns payload at %d' % pos)
        param1, param2, x, y, number = RECORD_HEAD.unpack_from(data, pos)
        if param1 not in (0, 5):
            raise LvlError('BLK_TDSC record at %d opens with %d'
                           % (pos, param1))
        end = pos + RECORD_HEAD.size
        while end < len(data) and data[end] in _WORD:
            end += 1
        name = data[pos + RECORD_HEAD.size:end].decode('ascii')
        if not name:
            raise LvlError('BLK_TDSC empty name at %d' % pos)
        records.append((param1, param2, x, y, number, name))
        pos = end
    if pos != len(data):
        raise LvlError('BLK_TDSC residue %d bytes' % (len(data) - pos))
    if len(records) != count:
        raise LvlError('BLK_TDSC count %d != %d records'
                       % (count, len(records)))
    return records


def tdsc_exits(level):
    """Exit records (name marks a level exit, not FILLING)."""
    return tuple(rec for rec in read_tdsc(level)
                 if '_exit_to_' in rec[5] and 'FILLING' not in rec[5])


def load_tdsc(levels_pak, level_key):
    """TDSC records for a levels-pak .lvl key."""
    return read_tdsc(load_level(levels_pak, level_key))
