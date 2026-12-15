"""Native Server.dll RNG helpers (FUN_140061e4 / FUN_14006288).

_rand (0x1406c09f) is the statically linked MSVC CRT generator:
state = state * 214013 + 2531011 (mod 2^32) in the thread-data seed
field (getter FUN_1406ec31, +0x14), result (state >> 16) & 0x7FFF.
No srand store was found in the Server CRT regions, so the state
starts at the MSVC default seed 1.

FUN_140061e4(lo, hi): hi <= lo returns lo; else
lo + trunc(((hi - lo) + 0.99999) * (rand * (1/32767)))
with f64 constants read from file bytes (0x1408d7b0 / 0x1408d7b8).
The conversion is the fnstcw/or 0xc00/fistp sequence: OR-ing the
control word with 0xc00 sets rounding mode 11 (truncate toward
zero) - distinct from FUN_1400619c's add-then-truncate rounding.

FUN_14006288(p): p <= 0.0 -> False; p > 1.0 -> True; else
rand * (1/32767) < p in f32 arithmetic (constants 0x1408d7c4/c8/cc).
"""
import struct

_RANDINT_BIAS = struct.unpack('<d', bytes.fromhex('1d774a07ebffef3f'))[0]
_RANDINT_SCALE = struct.unpack('<d', bytes.fromhex('800040002000003f'))[0]
_CHANCE_SCALE = struct.unpack('<f', bytes.fromhex('00010038'))[0]


def _f32(value):
    return struct.unpack('<f', struct.pack('<f', value))[0]


class MsvcRand:
    """MSVC CRT rand() with the default seed (no srand call found)."""

    def __init__(self, seed=1):
        self.state = seed & 0xFFFFFFFF

    def rand(self):
        self.state = (self.state * 214013 + 2531011) & 0xFFFFFFFF
        return (self.state >> 16) & 0x7FFF

    def randint(self, lo, hi):
        """FUN_140061e4 native semantics."""
        if hi <= lo:
            return lo
        scaled = self.rand() * _RANDINT_SCALE
        total = (hi - lo) + _RANDINT_BIAS
        return lo + int(total * scaled)

    def chance(self, p):
        """FUN_14006288 native semantics."""
        p = _f32(p)
        if p <= 0.0:
            return False
        if p > 1.0:
            return True
        # x87 keeps the product in 80-bit extended precision; f64 here
        # is the closest Python analogue (the f32 scale converts exact).
        return self.rand() * _CHANCE_SCALE < p
