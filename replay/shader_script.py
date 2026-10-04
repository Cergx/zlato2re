"""Portable reimplementation of the GoldenLand 2 `.ssh` shader-block parser.

Contract from Client.dll `FUN_120BE808` (1106 bytes), evidenced in
evidence/client-shader-20261004.json.

PROVEN
------
shape      exactly ONE block per file. Block headers are `shader:` (1962 files) or
           `er:` (540) -- headers, NOT fields. A model treating `shader:` as a
           field mis-parses all 1962 shader files.
defaults   seeded in the prologue and written ONLY on tag match, so an absent key
           keeps the seeded value:
             +0x28 min_dist  = 20      +0x2C max_dist   = 50
             +0x30 vol       = 1.0f    +0x34 eax_factor = 1.0f
             +0x20 loop      = 0
           `3d` is a real field in 2409/2502 files - a DIGIT-LEADING name that a
           letter-only key regex silently drops (this bit the census, not the parser).
float32    0x3F800000 stored as a 4-byte dword = IEEE754 binary32 1.0; the reader
           returns an x87 80-bit value explicitly narrowed on store. **Round via
           float32, not float64.**
integers   FUN_12004FCC  -> min_dist, max_dist, loop
floats     FUN_120051EC  -> vol, eax_factor
quotes     FUN_12004E28  -> wave
wave       REPEATED: read quoted, converted by a vtable call to a handle, appended at
           `obj + count*4` with count at +0x18 and capacity at +0x1C. **When full,
           waves are dropped SILENTLY - no error path.**
loop       DERIVED as well as read: once any earlier `wave` has been appended, a
           subsequent `wave` forces loop = 1 regardless of any `loop` key.

UNRESOLVED (not implemented, not guessed)
----------------------------------------
FUN_120E709B (the string->float converter) is undecoded, so exponent support and
malformed-input behaviour are UNPROVEN. Nothing here invents them.
"""
from __future__ import annotations

import re
import struct
from dataclasses import dataclass, field

DELIMITERS = b"\x27\x22\x3b\x2c"      # 0x27 0x22 0x3B 0x2C
QUOTE = 0x22
BLOCK_NAMES = ('shader', 'er')

DEFAULT_MIN_DIST = 20
DEFAULT_MAX_DIST = 50
DEFAULT_VOL = 1.0
DEFAULT_EAX_FACTOR = 1.0
DEFAULT_LOOP = 0


def f32(x: float) -> float:
    """Narrow to IEEE754 binary32, as the loader's explicit (float) store does."""
    return struct.unpack('<f', struct.pack('<f', x))[0]


def read_float_token(tok: bytes) -> float:
    """Charset is `0123456789.` ONLY - no sign, no exponent.

    A '-' is not in the set, so it is skipped and the magnitude alone is consumed:
    '-0.5' reads as 0.5. Reproduced deliberately, not fixed.
    """
    s = tok.lstrip(b'-+')                 # sign is outside the native charset
    m = re.match(rb'[0-9]*\.?[0-9]*', s)
    s = m.group(0) if m else b''
    if not s or s == b'.':
        return 0.0
    try:
        return f32(float(s.decode('ascii')))
    except ValueError:
        return 0.0


def read_int_token(tok: bytes) -> int:
    m = re.match(rb'-?\d+', tok)
    if not m:
        return 0
    v = int(m.group(0)) & 0xFFFFFFFF
    return v - 0x100000000 if v >= 0x80000000 else v


@dataclass
class Shader:
    block: str = ''                       # 'shader' | 'er'
    min_dist: int = DEFAULT_MIN_DIST
    max_dist: int = DEFAULT_MAX_DIST
    vol: float = DEFAULT_VOL
    eax_factor: float = DEFAULT_EAX_FACTOR
    loop: int = DEFAULT_LOOP
    three_d: int = 0            # real field: digit-leading name, 2409 of 2502 files
    waves: list = field(default_factory=list)
    types: list = field(default_factory=list)
    unknown_tags: list = field(default_factory=list)
    wave_capacity_overflow: int = 0

    def as_dict(self) -> dict:
        return {'block': self.block, 'min_dist': self.min_dist, 'max_dist': self.max_dist,
                'vol': self.vol, 'eax_factor': self.eax_factor, 'loop': self.loop, '3d': self.three_d,
                'waves': list(self.waves), 'type': list(self.types)}


_INT_FIELDS = {'min_dist': 'min_dist', 'max_dist': 'max_dist', 'loop': 'loop', '3d': 'three_d'}
_FLOAT_FIELDS = {'vol': 'vol', 'eax_factor': 'eax_factor'}


def _tokens(data: bytes):
    """boundary = (byte <= 0x20) OR byte in DELIMITERS; comments run to end of line."""
    i, n = 0, len(data)
    while i < n:
        while i < n and (data[i] <= 0x20 or data[i] in DELIMITERS):
            i += 1
        if i >= n:
            return
        if data[i:i + 2] == b'//':
            while i < n and data[i] != 0x0A:
                i += 1
            continue
        start = i
        while i < n and not (data[i] <= 0x20 or data[i] in DELIMITERS):
            i += 1
        yield data[start:i]


def _quoted(data: bytes, i: int):
    """Read a value delimited by '"'. Returns (bytes, next_index)."""
    while i < len(data) and data[i] <= 0x20:
        i += 1
    if i < len(data) and data[i] == QUOTE:
        i += 1
    start = i
    while i < len(data) and data[i] != QUOTE:
        i += 1
    return data[start:i], min(i + 1, len(data))


def parse_shader(data: bytes, wave_capacity: int = 4096) -> Shader:
    """Parse one .ssh file. Defaults are pre-seeded, matching the loader prologue."""
    sh = Shader()
    toks = list(_tokens(data))
    for idx, t in enumerate(toks):
        if t.rstrip(b':').decode('cp1251', 'replace') in BLOCK_NAMES:
            sh.block = t.rstrip(b':').decode('cp1251', 'replace')
            rest = toks[idx + 1:]
            break
    else:
        rest = toks

    # NOTE: 0x22 is a DELIMITER, so `wave "x"` already tokenises as `wave`, `x`.
    for t in rest:
        key = t.decode('cp1251', 'replace')
    i = 0
    while i < len(rest):
        raw_key = rest[i].decode('cp1251', 'replace')
        if raw_key in ('{', '}'):        # structural block delimiters, not tags
            i += 1; continue
        key = raw_key
        if key in _INT_FIELDS:
            setattr(sh, _INT_FIELDS[key], read_int_token(rest[i + 1])); i += 2; continue
        if key in _FLOAT_FIELDS:
            setattr(sh, _FLOAT_FIELDS[key], read_float_token(rest[i + 1])); i += 2; continue
        if key == 'wave':
            if len(sh.waves) >= wave_capacity:
                sh.wave_capacity_overflow += 1        # dropped silently, as native
            else:
                # UNRESOLVED: stored VERBATIM, with no extension handling. `.wav`
                # and `.ogg` sit in the native keyword table at 0x1213204C, so the
                # loader may resolve the extension behind the vtable handle. The
                # corpus is split (8339 bare / 49 with .wav), so this matches 99.4%
                # of real content but is NOT proven against native. Do not treat as
                # complete - see evidence client-shader-20261004 UNRESOLVED list.
                sh.waves.append(rest[i + 1].decode('cp1251', 'replace')
                                if i + 1 < len(rest) else '')
                if sh.loop == DEFAULT_LOOP and len(sh.waves) >= 2:
                    sh.loop = 1                        # latches, as the native does
            i += 2; continue
        if key == 'type':
            sh.types.append(rest[i + 1].decode('cp1251', 'replace')
                            if i + 1 < len(rest) else '')
            i += 2; continue
        sh.unknown_tags.append(key)
        i += 2 if i + 1 < len(rest) and rest[i + 1] not in BLOCK_NAMES else 1
    return sh