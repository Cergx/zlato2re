"""Portable reimplementation of the recovered GoldenLand 2 script block parsers.

Implements ONLY the contract proven in
evidence/server-module-save-writer-20261003.json. Where the native behaviour is
UNKNOWN this module says so explicitly instead of guessing.

Proven contract
---------------
lexical    boundary = (byte <= 0x20) OR byte in the 4-byte set '";,  (0x140790C8..CC);
           the delimiter set overrides the whitespace test; a short read at EOF
           still yields a trailing partial token.
values     signed base-10 int32 in EAX; acc = acc*10 + (c-0x30); '-' negates,
           '+' is accepted; no FPU instruction anywhere in 0x1406B35E.
direction  exact, CASE-SENSITIVE ladder (0x1401FB1C): seven names have their
           UP=0 UP_LEFT=1 LEFT=2 DOWN_LEFT=3 DOWN=4 DOWN_RIGHT=5 RIGHT=6 and
           UP_RIGHT=7 -- a complete 0..7 clockwise enum. UP_RIGHT is the LAST
           candidate and is the only one tested with `jne`, so a match falls
           through to 7 while **any unmatched string jumps to 0x1401FCEE and
           returns 0**. So bad input aliases UP, not UP_RIGHT.
name:      exact, CASE-SENSITIVE whole-token compare (inlined strcmp).
cell_      bounded CASE-INSENSITIVE compare of the FIRST 5 BYTES (0x14074330).
           This is a PREFIX test: b'cell_12' MATCHES. It is not equality.
records    cell_groups:    12 bytes (x, y, direction) at base + 12*i
           points_entrance:  8 bytes (x, y)        at base +  8*i, capacity 50
overflow   full -> the append is SKIPPED silently (no error, no flag)
unknown    an unrecognised keyword is SKIPPED silently and parsing continues
}          terminates the block and RETURNS from the handler

UNKNOWN
-------
(2) BLOCK SHAPE IS INFERRED, NOT PROVEN. The two `}` call sites are read
    correctly from control flow -- the record-internal one is consumed by the
    expect-literal helper 0x14006778 and falls through to the loop tail, while
    a `}` seen at the top of an iteration targets the second epilogue and
    returns. What is NOT settled is how many records a single brace-delimited
    block holds, i.e. whether the block needs its own trailing `}` after the
    record's. Neither `cell_groups` nor `points_entrance` appears in the
    3,927-file extracted corpus, so no real sample can decide it. Treat the
    per-block record count as a control-flow inference, not an observed fact.

"""
from __future__ import annotations

from dataclasses import dataclass, field

NUMERIC_CHARSET = b'0123456789.-'

CELL_PREFIX_LEN = 5          # pushl $0x5 at 0x14031AE7
DELIMITERS = b"\x27\x22\x3b\x2c"   # ALL FOUR bytes at 0x140790C8..CC: ' " ; ,
QUOTE = 0x22                 # pushl $0x22 -> 0x14006830


class Lexer:
    """Buffered reader + tokeniser matching the recovered lexical contract."""

    def __init__(self, data: bytes) -> None:
        self._buf = data
        self._pos = 0

    def _next_byte(self) -> int | None:
        """One byte, or None at EOF. Mirrors 0x140062E0 with a short-read clamp."""
        if self._pos >= len(self._buf):
            return None
        b = self._buf[self._pos]
        self._pos += 1
        return b

    def peek_byte(self) -> int | None:
        if self._pos >= len(self._buf):
            return None
        return self._buf[self._pos]

    def token(self) -> bytes:
        """Next token, or b'' at EOF.

        boundary = (byte <= 0x20) OR byte in DELIMITERS, with the delimiter set
        overriding the whitespace test. Leading boundaries are skipped, then the
        run of token bytes is returned. EOF breaks out, so a trailing partial
        token still survives.
        """
        while True:
            b = self.peek_byte()
            if b is None:
                return b''                      # EOF: no token
            if b <= 0x20 or b in DELIMITERS:
                self._pos += 1
                continue
            break
        out = bytearray()
        while True:
            b = self.peek_byte()
            if b is None:
                break
            if b <= 0x20 or b in DELIMITERS:
                self._pos += 1
                break
            out.append(b)
            self._pos += 1
        return bytes(out)

    def read_quoted(self) -> bytes:
        """Value delimited by 0x22, as 0x14006830 is called in the handlers.

        Not token(): the native reads the name with an explicit quote-delimited
        helper, so a name may contain spaces and the following '{' is not
        swallowed as the name value.

        The cursor may sit just before the opening quote or just after it (the
        tokeniser stops at the quote, but whether it consumed it depends on
        which boundary ended the token), so skip whitespace and an optional
        opening quote first.
        """
        while True:
            b = self.peek_byte()
            if b is None or (b > 0x20 and b != QUOTE):
                break
            self._pos += 1
        out = bytearray()
        while True:
            b = self._next_byte()
            if b is None or b == QUOTE:
                break
            out.append(b)
        return bytes(out)



def to_int32(tok: bytes) -> int:
    """Signed base-10 int with 32-bit wraparound (0x1406B35E)."""
    s = tok
    if s[:1] == b'-':
        sign, s = -1, s[1:]
    elif s[:1] == b'+':
        sign, s = 1, s[1:]
    else:
        sign = 1
    acc = 0
    for c in s:
        if c not in b'0123456789':
            break
        acc = (acc * 10 + (c - 0x30)) & 0xFFFFFFFF
    acc *= sign
    return acc - 0x100000000 if acc >= 0x80000000 else acc


def match_cell(token: bytes) -> bool:
    """True when the first 5 bytes match b'cell_' case-INSENSITIVELY.

    A bounded PREFIX compare (0x14074330), NOT equality: b'cell_' and
    b'Cell_12' both match; b'celX_' does not.
    """
    return len(token) >= CELL_PREFIX_LEN and token[:CELL_PREFIX_LEN].lower() == b'cell_'


DIRECTION_IDS = {
    b'UP': 0, b'UP_LEFT': 1, b'LEFT': 2, b'DOWN_LEFT': 3,
    b'DOWN': 4, b'DOWN_RIGHT': 5, b'RIGHT': 6, b'UP_RIGHT': 7,
}
# The ladder's LAST candidate (UP_RIGHT) tests with `jne` rather than `je`, so a
# MATCH falls through to `mov eax, 7` while a MISMATCH jumps to 0x1401FCEE --
# which is a terminal epilogue `xor eax,eax / pop esi / pop edi / ret`, i.e. it
# returns 0. So unmatched input aliases UP rather than UP_RIGHT.
DIRECTION_DEFAULT = 0


def resolve_direction(tok: bytes) -> int:
    """PROVEN mapping (0x1401FB1C), an exact CASE-SENSITIVE ladder of strcmps.

    Ids 0..6 come from each `je` target's `mov eax, imm`; UP_RIGHT is last and
    matches into 7. There is no error path - an unrecognised direction returns 0,
    the same id as UP.
    """
    return DIRECTION_IDS.get(tok, DIRECTION_DEFAULT)


def direction_name(tok: bytes) -> str | None:
    """The token if it is one of the 8 accepted directions, else None."""
    return tok.decode('cp1251', 'replace') if tok in ALL_DIRECTIONS else None


ALL_DIRECTIONS = set(DIRECTION_IDS) | {b'UP_RIGHT'}


def expect(lx: Lexer, want: bytes) -> None:
    got = lx.token()
    if got != want:
        raise SyntaxError(f'expected {want!r}, got {got!r}')


def read_number(lx: Lexer) -> int:
    """Phase A skips non-charset bytes; phase B consumes the numeric run."""
    while True:
        b = lx.peek_byte()
        if b is None or b in NUMERIC_CHARSET:
            break
        lx._pos += 1
    run = bytearray()
    while True:
        b = lx.peek_byte()
        if b is None or b not in NUMERIC_CHARSET:
            break
        run.append(b)
        lx._pos += 1
    return to_int32(bytes(run))


def read_pair(lx: Lexer) -> tuple[int, int]:
    """0x14006BF4: two calls to the single-value reader, two dwords out."""
    return read_number(lx), read_number(lx)


@dataclass
class CellGroup:
    """12-byte semantic record: x, y, direction."""
    x: int
    y: int
    direction: int             # 0..7, see DIRECTION_IDS


@dataclass
class CellGroups:
    base: int = 0
    capacity: int = 0
    names: list[str] = field(default_factory=list)
    records: list[CellGroup] = field(default_factory=list)
    dropped_overflow: int = 0
    skipped_unknown: int = 0
    terminated_by: str = ''            # 'brace' | 'eof' - which exit ended the block


@dataclass
class PointsEntrance:
    base: int = 0
    capacity: int = 50         # [obj+0x194] = 0x32
    names: list[str] = field(default_factory=list)
    records: list[tuple[int, int]] = field(default_factory=list)
    dropped_overflow: int = 0
    skipped_unknown: int = 0
    terminated_by: str = ''


def parse_cell_groups(lx: Lexer, out: CellGroups) -> bool:
    """name: "n" { position <x> <y> direction <d> }

    Strictly order-dependent, enforced by expect-literal comparisons rather
    than a dispatch table. Unknown keywords are skipped, never fatal.
    Returns True on a clean end and records which exit was taken in
    `out.terminated_by` ('brace' or 'eof'). A SyntaxError means a malformed
    record -- implementation-defined, since the native does not check
    0x14006778's return.
    """
    while True:
        tok = lx.token()
        if not tok:
            out.terminated_by = 'eof'      # EOF exits via the same epilogue as '}'
            return True
        if tok == b'}':
            out.terminated_by = 'brace'    # top-of-loop '}' -> second epilogue
            return True
        if tok != b'name:':
            out.skipped_unknown += 1
            continue

        out.names.append(lx.read_quoted().decode('cp1251', 'replace'))
        expect(lx, b'{')
        expect(lx, b'position')
        pair = read_pair(lx)
        expect(lx, b'direction')
        direction = resolve_direction(lx.read_quoted())
        expect(lx, b'}')

        if len(out.records) >= out.capacity:
            out.dropped_overflow += 1
            continue
        out.records.append(CellGroup(pair[0], pair[1], direction))


def parse_points_entrance(lx: Lexer, out: PointsEntrance) -> bool:
    """name: "n" { cell_<anything> <x> <y> }  -> (x, y), stride 8, capacity 50"""
    while True:
        tok = lx.token()
        if not tok:
            out.terminated_by = 'eof'
            return True
        if tok == b'}':
            out.terminated_by = 'brace'
            return True
        if tok != b'name:':
            out.skipped_unknown += 1
            continue

        out.names.append(lx.read_quoted().decode('cp1251', 'replace'))
        expect(lx, b'{')
        if not match_cell(lx.token()):
            out.skipped_unknown += 1
            continue

        pair = read_pair(lx)
        if len(out.records) >= out.capacity:
            out.dropped_overflow += 1
            continue
        out.records.append(pair)
