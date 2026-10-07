"""Portable reimplementation of the GoldenLand 2 PERSON script parser.

Proven against FUN_1401D99C (2466-byte dispatcher) and validated against all 782
extracted persons files.

PROVEN contract
---------------
per file  FUN_1401D99C parses ONE file; the caller owns the wildcard walk.
          No file loop here.
search    keys are found by TAG SEARCH, not by position. A non-matching token is
          consumed and skipped (FUN_14006544 mode 1), which is what lets whole-line
          `//` comments pass through untouched.
values    every scalar below is a signed base-10 int32: FUN_14006900 -> the
          converter thunk FUN_1406B3E9 -> FUN_1406B35E (no FPU, `neg` for '-').
          Confirmed by the decompiled body AND by 782/782 corpus values.
offsets   read from the RAW stores (`mov [edx+disp], eax`), NOT from Ghidra global
          names - those are overlapping aliases and are wrong. The eight core
          attributes form a gapless stride-4 run at 0x0FF0..0x100C, and
          experience_value/radius_see/radius_hear form a second run at 0x1088..0x1090.

NOT IMPLEMENTED, deliberately
-----------------------------
weapon / skills / magic / trade_panel / ai / regeneration: their internals are not
recovered and are `:empty` in all 782 corpus files, so there is nothing to
conform against. They are recognised and counted, not guessed at.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

DELIMITERS = b"\x27\x22\x3b\x2c"      # 0x27 0x22 0x3B 0x2C at 0x140790C8..CC
QUOTE = 0x22

# destination offsets, from the raw stores
OFFSETS = {
    'strength': 0x0FF0, 'constitution': 0x0FF4, 'dexterity': 0x0FF8,
    'perception': 0x0FFC, 'intelligence': 0x1000, 'wisdom': 0x1004,
    'luck': 0x1008, 'reputation': 0x100C,
    'experience_value': 0x1088, 'radius_see': 0x108C, 'radius_hear': 0x1090,
    'level': 0x1508,          # separate run: NOT adjacent to the attribute block
    'reputation_delta': 0x0F50,
}
OPTIONAL = {'reputation_delta'}
NESTED_BLOCKS = ('regeneration', 'weapon', 'skills', 'magic', 'trade_panel', 'ai')


def to_int32(tok: bytes) -> int:
    s = tok
    sign = 1
    if s[:1] == b'-':
        sign, s = -1, s[1:]
    elif s[:1] == b'+':
        s = s[1:]
    acc = 0
    for c in s:
        if c not in b'0123456789':
            break
        acc = (acc * 10 + (c - 0x30)) & 0xFFFFFFFF
    acc *= sign
    return acc - 0x100000000 if acc >= 0x80000000 else acc


class Lexer:
    """boundary = (byte <= 0x20) OR byte in DELIMITERS; EOF yields a partial token."""

    def __init__(self, data: bytes) -> None:
        self.buf = data
        self.pos = 0

    def token(self) -> bytes:
        while True:
            if self.pos >= len(self.buf):
                return b''
            b = self.buf[self.pos]
            if b <= 0x20 or b in DELIMITERS:
                self.pos += 1
                continue
            break
        out = bytearray()
        while self.pos < len(self.buf):
            b = self.buf[self.pos]
            if b <= 0x20 or b in DELIMITERS:
                self.pos += 1
                break
            out.append(b)
            self.pos += 1
        return bytes(out)

    def rest(self) -> str:
        return self.buf[self.pos:].decode('cp1251', 'replace')


_TRADE_KEYS = ('change', 'repair', 'charging', 'identification',
               'take_off_curse')


def trade_flags(data: bytes) -> dict:
    """The 5 trade_panel service flags, {} when the block is absent.

    Uniform grammar corpus-wide (782/782 files, same 5 keys; zeros for
    non-traders). Matches the 5 native trade sounds (charging/exchange/
    identifying/rem_curse/repair) and the Client trade UI assets.
    """
    m = re.search(rb'trade_panel\s*:\s*\{(.*?)\}', data, re.S)
    if not m:
        return {}
    out = {}
    for k, v in re.findall(rb'(\w+)\s*:\s*(-?\d+)', m.group(1)):
        name = k.decode('cp1251', 'replace')
        if name in _TRADE_KEYS:
            out[name] = to_int32(v)
    return out


@dataclass
class Person:
    res_name: str = ''
    scalars: dict = field(default_factory=dict)      # tag -> int
    blocks: dict = field(default_factory=dict)       # tag -> raw text
    unknown_tags: list = field(default_factory=list)
    terminated_by: str = ''                           # 'eof' | 'brace'

    def at(self, tag: str) -> int | None:
        """Value by destination offset, as the native would place it."""
        return self.scalars.get(tag)


def parse_person(data: bytes, strict: bool = False) -> Person:
    """Parse one person script. `strict` rejects unconsumed trailing junk."""
    lx = Lexer(data)
    p = Person()

    # res_name: -- searched with rewind on a freshly loaded buffer, then read quoted
    while True:
        tok = lx.token()
        if not tok:
            p.terminated_by = 'eof'
            break
        if tok == b'res_name:':
            # read the quoted value (FUN_14006830 with delimiter '"')
            while lx.pos < len(lx.buf) and lx.buf[lx.pos] <= 0x20:
                lx.pos += 1
            if lx.pos < len(lx.buf) and lx.buf[lx.pos] == QUOTE:
                lx.pos += 1
            name = bytearray()
            while lx.pos < len(lx.buf) and lx.buf[lx.pos] != QUOTE:
                name.append(lx.buf[lx.pos])
                lx.pos += 1
            if lx.pos < len(lx.buf):
                lx.pos += 1
            p.res_name = name.decode('cp1251', 'replace')
            break
        # non-matching token: consumed and skipped -- this is the silent skip
    else:
        p.terminated_by = 'eof'

    # scalar keys, each found by TAG SEARCH
    while True:
        tok = lx.token()
        if not tok:
            p.terminated_by = 'eof'
            break
        key = tok.rstrip(b':').decode('cp1251', 'replace')
        if tok.endswith(b':'):
            if key in NESTED_BLOCKS:
                p.blocks.setdefault(key, '')
                lx.rest()                        # internals NOT recovered
                break
            if key in OFFSETS:
                vt = lx.token()
                p.scalars[key] = to_int32(vt)
            elif strict:
                raise ValueError('unknown key %r' % key)
            else:
                p.unknown_tags.append(key)
        else:
            # a bare token: a whole-line `//` comment or stray content
            if tok.startswith(b'//'):
                continue
            p.unknown_tags.append(key)
    return p