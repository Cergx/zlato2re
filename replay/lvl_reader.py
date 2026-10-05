"""Reader for level/scene archives (*.lvl inside levels.pak).

Format (measured, see AUTONOMOUS_RE_STATE.md):
    a level is a flat sequence of blocks
        [8-byte ASCII tag][u32 payload_length][payload]
    and the walk must consume the file EXACTLY - that closure is the proof.

Verified on levels\\lvl\\l1_3.lvl: 12 blocks, 733414 of 733414 bytes consumed.

Stdlib only.
"""
import struct

HEADER_LEN = 12

KNOWN_TAGS = (
    'BLK_LVER',  # level version
    'BLK_MPSZ',  # map size
    'BLK_MHDR',  # mesh header (bulk of the file)
    'BLK_MDSC',  # mesh descriptors
    'BLK_SDSC',  # static/scene descriptors
    'BLK_ADSC',
    'BLK_TDSC',
    'BLK_CGRP',
    'BLK_SENV',  # scene environment
    'BLK_WTHR',  # weather
)


class LvlError(Exception):
    pass


class Block:
    __slots__ = ('tag', 'offset', 'length', 'data')

    def __init__(self, tag, offset, length, data):
        self.tag = tag
        self.offset = offset
        self.length = length
        self.data = data

    def __repr__(self):
        return 'Block(%r, off=%d, len=%d)' % (self.tag, self.offset, self.length)


def parse(data):
    """Return [Block, ...]. Raises if the walk does not consume `data` exactly."""
    blocks = []
    pos = 0
    n = len(data)
    while pos < n:
        if pos + HEADER_LEN > n:
            raise LvlError('truncated block header at %d (need %d, have %d)' % (pos, HEADER_LEN, n - pos))
        raw_tag = data[pos:pos + 8]
        if not all(32 <= c < 127 for c in raw_tag):
            raise LvlError('non-ASCII tag at %d: %s' % (pos, raw_tag.hex(' ')))
        length, = struct.unpack_from('<I', data, pos + 8)
        body = pos + HEADER_LEN
        end = body + length
        if end > n:
            raise LvlError('block %r at %d overruns file: %d > %d'
                           % (raw_tag.decode(), pos, end, n))
        blocks.append(Block(raw_tag.decode(), pos, length, data[body:end]))
        pos = end
    if pos != n:
        raise LvlError('walk ended at %d, expected %d' % (pos, n))
    return blocks


class Level:
    def __init__(self, data):
        self.blocks = parse(data)
        self.size = len(data)
        self.by_tag = {}
        for b in self.blocks:
            self.by_tag.setdefault(b.tag, []).append(b)

    def __len__(self):
        return len(self.blocks)

    def first(self, tag):
        got = self.by_tag.get(tag)
        return got[0] if got else None

    def u32(self, tag, index=0):
        """Read a u32 out of a block payload."""
        b = self.by_tag[tag][index]
        if b.length < 4:
            raise LvlError('block %r payload is %d bytes, too short for a u32' % (tag, b.length))
        return struct.unpack_from('<I', b.data, 0)[0]


def load_level(pak, name):
    return Level(pak.read(name))


def _self_check():
    import os
    import sys
    sys.path.insert(0, os.path.dirname(__file__))
    from pak_reader import Pak

    data_dir = os.path.join(os.path.dirname(__file__), '..', 'runtime', 'original-game', 'Data')
    paks = []
    for archive in ('levels.pak', 'levels.update.3.pak'):
        p = os.path.join(data_dir, archive)
        if os.path.exists(p):
            paks.append((archive, Pak(p)))
    assert paks, 'no levels archive found under %s - nothing verified' % data_dir

    checked = 0
    for archive, pak in paks:
        lvls = [e for e in pak.entries if e.name.lower().endswith('.lvl')]
        for e in lvls:
            lvl = Level(pak.read(e.name))
            # The closure check inside parse() is the real assertion.
            assert lvl.size == sum(12 + b.length for b in lvl.blocks)
            checked += 1
        print('%-22s %4d .lvl levels parsed, all closed exactly' % (archive, len(lvls)))

    # Spot-check one known level's header fields against the measured layout.
    name = 'levels\\lvl\\l1_3.lvl'
    if name in paks[0][1]:
        lvl = paks[0][1] and load_level(paks[0][1], name)
        assert len(lvl) == 12, len(lvl)
        assert lvl.first('BLK_LVER').length == 4
        assert lvl.first('BLK_MHDR').length == 726632
        print('l1_3  blocks=%d  BLK_LVER.len=%d  BLK_MHDR.len=%d  OK'
              % (len(lvl), lvl.first('BLK_LVER').length, lvl.first('BLK_MHDR').length))
    assert checked, 'no levels were parsed'
    print('lvl_reader self-check passed (%d levels)' % checked)


if __name__ == '__main__':
    _self_check()