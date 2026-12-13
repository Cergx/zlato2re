"""Numeric BT_VARS records from the native save writer (Server 0x14002324).

The payload is a u32 count followed by [i32 kind][u32 name length][name]
and an eight-byte value for kinds 0–2. The kind belongs to the record
that follows it, including the first and last records.
"""
import struct


def load_vars(chunk: bytes) -> dict[str, float]:
    """Walk the BT_VARS chunk; return name -> f64 value (EXACT)."""
    return {name: value for name, value, _kind in load_vars_full(chunk)}


def load_vars_full(chunk: bytes | memoryview) -> list[tuple[str, float, int]]:
    """Decode one complete numeric BT_VARS chunk as (name, value, kind)."""
    end = len(chunk)
    if end < 16 or chunk[:8] != b'BT_VARS ':
        raise ValueError('BT_VARS header absent or truncated')
    total, count = struct.unpack_from('<II', chunk, 8)
    if total != end - 12:
        raise ValueError('BT_VARS payload length mismatch')
    offset = 16
    rows = []
    for _ in range(count):
        if offset + 8 > end:
            raise ValueError('BT_VARS entry header overruns chunk')
        kind, length = struct.unpack_from('<iI', chunk, offset)
        if not 0 <= kind <= 2:
            raise ValueError(f'BT_VARS unsupported numeric record kind {kind}')
        name_start = offset + 8
        value_start = name_start + length
        offset = value_start + 8
        if length > 260 or offset > end:
            raise ValueError('BT_VARS name or value overruns chunk')
        name = bytes(chunk[name_start:value_start]).decode('ascii')
        value, = struct.unpack_from('<d', chunk, value_start)
        rows.append((name, value, kind))
    if offset != end:
        raise ValueError(f'BT_VARS residue {end - offset} bytes')
    return rows
