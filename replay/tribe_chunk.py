"""BT_TRIBE chunk framing (Server FUN_14016828 writer / FUN_140168e4
reader), headless port.

Body layout after the 8-byte tag + u32 byte-length:
  u32 count N
  N x [u32 aux][u32 name_len][name bytes]   (aux is the group id
        consumers use as the relation-table index, actor+0x150c;
        it carries no row position)
  N*N relation bytes (row-major matrix, one byte per pair; rows
        are read in stream order and addressed by numeric index,
        independent of the dictionary's name -> aux mapping -
        evidence/ai-turn-continuation-20261217.json)

Verified EOF-exact and byte-identical round-trip on slot0/slot1
chunks (2026-12-15): slot1 N=234, names end at 4128, matrix
54756 bytes, body 58884.
"""
from __future__ import annotations

import struct

TAG = b'BT_TRIBE'


def read_tribe_chunk(chunk: bytes) -> dict:
    """Parse one BT_TRIBE chunk (tag+length+body), fail-closed."""
    if len(chunk) < 12 or chunk[:8] != TAG:
        raise ValueError('bad BT_TRIBE tag')
    declared, = struct.unpack_from('<I', chunk, 8)
    if declared != len(chunk) - 12:
        raise ValueError('BT_TRIBE length word mismatch')
    body = chunk[12:]
    pos = 0

    def u32():
        nonlocal pos
        if pos + 4 > len(body):
            raise ValueError('BT_TRIBE truncated')
        value, = struct.unpack_from('<I', body, pos)
        pos += 4
        return value

    count = u32()
    names = []
    for _ in range(count):
        aux = u32()
        size = u32()
        if pos + size > len(body):
            raise ValueError('BT_TRIBE name overruns body')
        names.append((aux, bytes(body[pos:pos + size])))
        pos += size
    matrix = bytes(body[pos:])
    if len(matrix) != count * count:
        raise ValueError('BT_TRIBE matrix size mismatch')
    return {'count': count, 'names': names, 'matrix': matrix}


def write_tribe_chunk(names, matrix: bytes) -> bytes:
    """Emit one BT_TRIBE chunk (tag+length+body) from parts.

    ``names``: (aux, name_bytes) pairs; ``matrix`` exactly
    len(names)^2 bytes.
    """
    names = [(aux, bytes(name)) for aux, name in names]
    if len(matrix) != len(names) * len(names):
        raise ValueError('BT_TRIBE matrix must be count^2 bytes')
    out = bytearray(TAG)
    body = bytearray()
    body += struct.pack('<I', len(names))
    for aux, name in names:
        body += struct.pack('<2I', aux, len(name))
        body += name
    body += matrix
    out += struct.pack('<I', len(body))
    out += body
    return bytes(out)
