"""GoldenLand 0x100 hit-probability equation (Server 0x1400bde0), headless port.

P = clamp0..90(round_half_up(((base + ebp28) * 0.6) + bonus + gate + actormod))
base = (d5a8_eff * 1.5 + 2 * sk18 + (d458 >> 1)) * 0.334 + 50
(all constants f32, computed extended; dist applies only when input&0x20,
which 0x100 never has, so dist is always 0 here).

Inputs ebp28/kind/bonus/gate/actormod stay explicit: ebp28 and the
accumulator are P-time observer samples, actormod is the measured
0x7fb0 delta (+0 hero, -21/-42 Zemfira). Half-way rounding is unverified
(no .5 case observed); floor(x+0.5) assumed.
"""
from __future__ import annotations

import math
import struct


def f32(value: float) -> float:
    return struct.unpack('<f', struct.pack('<f', value))[0]


F1P5 = f32(1.5)
F0P334 = f32(0.334)
F50 = f32(50.0)
D0P6 = 0.6


def p100_base(d5a8_eff: int, sk18: int, d458: int) -> float:
    return (d5a8_eff * F1P5 + 2 * sk18 + (d458 >> 1)) * F0P334 + F50


def p100_percent(base: float, ebp28: int, bonus: float = 0.0,
                 gate: float = 0.0, actormod: float = 0.0) -> int:
    value = (base + ebp28) * D0P6 + bonus + gate + actormod
    rounded = math.floor(value + 0.5)
    return max(0, min(90, rounded))
