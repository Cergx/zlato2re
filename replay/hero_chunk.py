"""BT_HERO chunk framing (Server FUN_1401e690 hero writer /
FUN_1401ec40 companion writer, readers FUN_1401e424/FUN_1401e758),
headless port.

Chunk: tag 'BT_HERO ' + u32 length + hero record + u32 child
count + child records. Hero record (FUN_1401e690):
  u32 f604, u32 f608, u32 mode_bucket (FUN_14020e64),
  284B person copy, u32 LIFE, u32 EP, u32 AP, 1536B block,
  3 linked containers, u32 f2bb4, u32 f2bb8, tail.
Companion record (FUN_1401ec40, vtable slot0):
  str person_id, 7 u32s, 32B, u32 bucket, u32, str, 4 u32s,
  str, str, u32, 284B copy, 5 u32s (f50/LIFE/EP/AP/f1630),
  3 linked containers, tail.
Linked container (FUN_1405c9d8/FUN_1405ca18): u32 flag; 0 =
absent, else u32 count + items of [192B][u32 n][n x 20B].
Tail (FUN_1401d84c/FUN_1401d8bc): 4x32B blocks, u32 status
count, count x 20B status records.

Verified EOF-exact and byte-identical round-trip on slot0
(hero only) and slot1 (hero + Zemfira + Ilon companions)
chunks, 2026-12-15. Strings are length-prefixed (FUN_1400116c:
u32 strlen + bytes, no NUL/pad).
"""
from __future__ import annotations

import struct

TAG = b'BT_HERO '
COPY_SIZE = 0x11C
BLOCK_SIZE = 0x600


class _Cursor:
    def __init__(self, body: bytes):
        self.body = body
        self.pos = 0

    def take(self, n: int) -> bytes:
        if self.pos + n > len(self.body):
            raise ValueError('BT_HERO truncated')
        out = bytes(self.body[self.pos:self.pos + n])
        self.pos += n
        return out

    def u32(self) -> int:
        return struct.unpack('<I', self.take(4))[0]

    def u32s(self, n: int) -> tuple:
        return struct.unpack('<%dI' % n, self.take(4 * n))

    def string(self) -> bytes:
        return self.take(self.u32())


def _read_container(cur: _Cursor) -> dict:
    flag = cur.u32()
    if flag == 0:
        return {'flag': 0, 'items': []}
    items = []
    for _ in range(cur.u32()):
        head = cur.take(0xC0)
        subs = [cur.take(0x14) for _ in range(cur.u32())]
        items.append({'head': head, 'subs': subs})
    return {'flag': flag, 'items': items}


def _read_tail(cur: _Cursor) -> dict:
    blocks = [cur.take(0x20) for _ in range(4)]
    status = [cur.take(0x14) for _ in range(cur.u32())]
    return {'blocks': blocks, 'status': status}


def _read_hero(cur: _Cursor) -> dict:
    f604, f608, bucket = cur.u32s(3)
    copy = cur.take(COPY_SIZE)
    life, ep, ap = cur.u32s(3)
    block = cur.take(BLOCK_SIZE)
    containers = [_read_container(cur) for _ in range(3)]
    x2bb4, x2bb8 = cur.u32s(2)
    return {'f604': f604, 'f608': f608, 'bucket': bucket,
            'copy': copy, 'life': life, 'ep': ep, 'ap': ap,
            'block': block, 'containers': containers,
            'x2bb4': x2bb4, 'x2bb8': x2bb8,
            'tail': _read_tail(cur)}


def _read_companion(cur: _Cursor) -> dict:
    pid = cur.string()
    u7 = cur.u32s(7)
    raw32 = cur.take(0x20)
    bucket, x151c = cur.u32s(2)
    s1528 = cur.string()
    u4 = cur.u32s(4)
    s2680 = cur.string()
    s2ab0 = cur.string()
    x6cc, = cur.u32s(1)
    copy = cur.take(COPY_SIZE)
    pools = cur.u32s(5)
    containers = [_read_container(cur) for _ in range(3)]
    return {'pid': pid, 'u7': u7, 'raw32': raw32, 'bucket': bucket,
            'x151c': x151c, 's1528': s1528, 'u4': u4,
            's2680': s2680, 's2ab0': s2ab0, 'x6cc': x6cc,
            'copy': copy, 'pools': pools, 'containers': containers,
            'tail': _read_tail(cur)}


def read_hero_chunk(chunk: bytes) -> dict:
    """Parse one BT_HERO chunk (tag+length+records), fail-closed."""
    if len(chunk) < 12 or chunk[:8] != TAG:
        raise ValueError('bad BT_HERO tag')
    declared, = struct.unpack_from('<I', chunk, 8)
    if declared != len(chunk) - 12:
        raise ValueError('BT_HERO length word mismatch')
    cur = _Cursor(chunk[12:])
    hero = _read_hero(cur)
    children = [_read_companion(cur) for _ in range(cur.u32())]
    if cur.pos != len(cur.body):
        raise ValueError('BT_HERO does not end at EOF')
    return {'hero': hero, 'children': children}


def _write_container(out: bytearray, container: dict) -> None:
    out += struct.pack('<I', container['flag'])
    if container['flag'] == 0:
        if container['items']:
            raise ValueError('absent container carries items')
        return
    out += struct.pack('<I', len(container['items']))
    for item in container['items']:
        if len(item['head']) != 0xC0:
            raise ValueError('container item head must be 192 bytes')
        out += item['head']
        out += struct.pack('<I', len(item['subs']))
        for sub in item['subs']:
            if len(sub) != 0x14:
                raise ValueError('container sub-record must be 20 bytes')
            out += sub


def _write_tail(out: bytearray, tail: dict) -> None:
    if len(tail['blocks']) != 4 or any(len(b) != 0x20
                                       for b in tail['blocks']):
        raise ValueError('tail needs four 32-byte blocks')
    for block in tail['blocks']:
        out += block
    out += struct.pack('<I', len(tail['status']))
    for record in tail['status']:
        if len(record) != 0x14:
            raise ValueError('status record must be 20 bytes')
        out += record


def _write_string(out: bytearray, raw: bytes) -> None:
    out += struct.pack('<I', len(raw))
    out += raw


def _check_copy(raw: bytes) -> bytes:
    if len(raw) != COPY_SIZE:
        raise ValueError('person copy must be 284 bytes')
    return bytes(raw)


def write_hero_chunk(hero: dict, children) -> bytes:
    """Emit one BT_HERO chunk from read_hero_chunk-shaped parts."""
    out = bytearray()
    out += struct.pack('<3I', hero['f604'], hero['f608'],
                       hero['bucket'])
    out += _check_copy(hero['copy'])
    out += struct.pack('<3I', hero['life'], hero['ep'], hero['ap'])
    if len(hero['block']) != BLOCK_SIZE:
        raise ValueError('hero block must be 1536 bytes')
    out += hero['block']
    for container in hero['containers']:
        _write_container(out, container)
    out += struct.pack('<2I', hero['x2bb4'], hero['x2bb8'])
    _write_tail(out, hero['tail'])
    out += struct.pack('<I', len(children))
    for child in children:
        _write_string(out, child['pid'])
        out += struct.pack('<7I', *child['u7'])
        out += child['raw32']
        out += struct.pack('<2I', child['bucket'], child['x151c'])
        _write_string(out, child['s1528'])
        out += struct.pack('<4I', *child['u4'])
        _write_string(out, child['s2680'])
        _write_string(out, child['s2ab0'])
        out += struct.pack('<I', child['x6cc'])
        out += _check_copy(child['copy'])
        out += struct.pack('<5I', *child['pools'])
        for container in child['containers']:
            _write_container(out, container)
        _write_tail(out, child['tail'])
    return TAG + struct.pack('<I', len(out)) + bytes(out)
