"""Whole .sav file assembly (inverse of save_reader.load_world +
iter_records), headless port.

Layout: 104B header verbatim, [u32 world_declen][u32
world_clen][zlib world at level 9 -- byte-identical to native,
verified slot0/slot1], u32 record count, per-level records
[u32 namelen][name][u32 A][u32 declen][u32 clen][compressed
payload]. Record payloads are carried as raw compressed spans
(never recompressed). Round-trip byte-identical on slot0/slot1
files (2026-12-15); modified worlds rebuild through
world_chunks + this module and reparse.
"""
from __future__ import annotations

import struct
import zlib

from replay.save_reader import (HEADER_LEN, STREAM_OFF, WORLD_OFF,
                                load_header)

ZLIB_LEVEL = 9


def split_save(data: bytes) -> dict:
    """{'header', 'world', 'records': [(name, A, declen, raw)]}."""
    load_header(data)
    dlen, clen = struct.unpack_from('<2I', data, WORLD_OFF)
    world = zlib.decompress(data[STREAM_OFF:STREAM_OFF + clen])
    if len(world) != dlen:
        raise ValueError('world declen mismatch')
    off = STREAM_OFF + clen
    if off + 4 > len(data):
        raise ValueError('record count truncated')
    count, = struct.unpack_from('<I', data, off)
    off += 4
    records = []
    for _ in range(count):
        if off + 4 > len(data):
            raise ValueError('record header truncated')
        nl, = struct.unpack_from('<I', data, off)
        off += 4
        name = bytes(data[off:off + nl]).decode('ascii')
        off += nl
        if off + 12 > len(data):
            raise ValueError('record fields truncated')
        aval, dl, cl = struct.unpack_from('<3I', data, off)
        off += 12
        if off + cl > len(data):
            raise ValueError('record payload overruns file')
        raw = bytes(data[off:off + cl])
        if len(zlib.decompress(raw)) != dl:
            raise ValueError('record declen mismatch')
        records.append({'name': name, 'a': aval, 'declen': dl,
                        'raw': raw})
        off += cl
    if off != len(data):
        raise ValueError('trailing residue %d bytes' % (len(data) - off))
    return {'header': bytes(data[:HEADER_LEN]), 'world': world,
            'records': records}


def build_save(header: bytes, world: bytes, records) -> bytes:
    """Assemble a .sav from parts (inverse of split_save)."""
    if len(header) != HEADER_LEN:
        raise ValueError('header must be 104 bytes')
    load_header(header)
    compressed = zlib.compress(world, ZLIB_LEVEL)
    out = bytearray(header)
    out += struct.pack('<2I', len(world), len(compressed))
    out += compressed
    out += struct.pack('<I', len(records))
    for record in records:
        name = record['name'].encode('ascii')
        raw = record['raw']
        # declen is the decompressed size; validate against raw.
        if len(zlib.decompress(raw)) != record['declen']:
            raise ValueError('record declen mismatch for %s'
                             % record['name'])
        out += struct.pack('<I', len(name))
        out += name
        out += struct.pack('<3I', record['a'], record['declen'],
                           len(raw))
        out += raw
    return bytes(out)
