"""BT_HSTRY chunk framing (journal history), byte-level port.

Body layout after the 8-byte tag + u32 byte-length:
  u32 first_count
  first_count entries, each a fragment list:
      ([u32 len][len bytes]) * frags, terminated by len == 0
  second-section entries in the same fragment format, read
      until only the final u32 remains
  u32 tail word (2 in both packaged slots; semantics unbound --
      the native writer is an EXE-side vcall (ServerAPI slot
      +0xcc object, +0x28 history object) resolved only to the
      framing here)

Entry texts are cp1251 journal lines; fragments split long
lines at the writer's chunking (e.g. slot1 entry 0 is three
fragments). Verified EOF-exact and byte-identical round-trip
on slot0/slot1 chunks (2026-12-15).
"""
from __future__ import annotations

import struct

TAG = b'BT_HSTRY'


def read_hstry_chunk(chunk: bytes) -> dict:
    """Parse one BT_HSTRY chunk (tag+length+body), fail-closed."""
    if len(chunk) < 12 or chunk[:8] != TAG:
        raise ValueError('bad BT_HSTRY tag')
    declared, = struct.unpack_from('<I', chunk, 8)
    if declared != len(chunk) - 12:
        raise ValueError('BT_HSTRY length word mismatch')
    body = chunk[12:]
    pos = 0

    def u32():
        nonlocal pos
        if pos + 4 > len(body):
            raise ValueError('BT_HSTRY truncated')
        value, = struct.unpack_from('<I', body, pos)
        pos += 4
        return value

    def entry():
        nonlocal pos
        frags = []
        while True:
            size = u32()
            if size == 0:
                return frags
            if pos + size > len(body):
                raise ValueError('BT_HSTRY fragment overruns body')
            frags.append(bytes(body[pos:pos + size]))
            pos += size

    first = [entry() for _ in range(u32())]
    second = []
    while len(body) - pos > 4:
        second.append(entry())
    if len(body) - pos != 4:
        raise ValueError('BT_HSTRY does not end at EOF')
    tail = u32()
    return {'first': first, 'second': second, 'tail': tail}


def write_hstry_chunk(first, second, tail: int = 2) -> bytes:
    """Emit one BT_HSTRY chunk (tag+length+body) from parts."""
    body = bytearray(struct.pack('<I', len(first)))

    def emit(entry):
        for frag in entry:
            body.extend(struct.pack('<I', len(frag)))
            body.extend(frag)
        body.extend(struct.pack('<I', 0))

    for entry in first:
        emit(entry)
    for entry in second:
        emit(entry)
    body.extend(struct.pack('<I', tail))
    return TAG + struct.pack('<I', len(body)) + bytes(body)
