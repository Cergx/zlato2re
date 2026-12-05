"""Recovered factor for a successful Server.dll attack with mask 0x100.

0x1400a4f8 under x87 precision control 00 and round-to-nearest: skill 6
plus a scaled stat form the base, up to three resource rows add weighted
terms built from vtable slot +0x2c and [row+0x84], the row field read
unsigned. The caller supplies every dependent return explicitly; the 0x13
modifier transform itself is unrecovered. Stops at the clamped percent:
downstream damage application is a separate stage.
"""
from __future__ import annotations

from dataclasses import dataclass
import struct
from typing import Iterable


def _f32(value: float) -> float:
    return struct.unpack("<f", struct.pack("<f", value))[0]


def _native_round(value: float) -> int:
    # 0x1400619c adds signed 0.5 in the current precision, then truncates.
    return int(_f32(value + (0.5 if value > 0 else -0.5)))


# 0x1400a4f8 constants from the Server image (.data1).
ALT_C_STAT = struct.unpack('<f', bytes.fromhex('0c 02 ab 3e'))[0]
ALT_C_COEF = struct.unpack('<f', bytes.fromhex('0a d7 a3 3b'))[0]
ALT_C_HALF = 0.5
ALT_C_FINAL = struct.unpack('<f', bytes.fromhex('fa 7e aa 3e'))[0]


@dataclass(frozen=True)
class AltFactor:
    argument: float
    percent: int


def alt_branch_factor(skill6: int, stat5a8: int,
                      rows: Iterable[tuple[int, int]],
                      modifier_result: float) -> AltFactor:
    """0x1400a4f8: raw factor argument plus the 0..90 clamped percent.

    Each row is the value returned by vtable slot +0x2c and [row+0x84]
    for a non-null +0x28 row; absent rows are simply not supplied.
    skill6, stat5a8 and the +0x2c returns are explicit dependent inputs,
    as is modifier_result, the 0x14007fb0(id 0x13) return. The
    accumulator rounds after each arithmetic step under this x87 mode.
    """
    weighted_rows = 0.0
    for modifier, row_value in rows:
        weight = _f32(_f32(modifier * ALT_C_COEF) + ALT_C_HALF)
        term = _f32(weight * (row_value & 0xFFFFFFFF))
        weighted_rows = _f32(weighted_rows + term)
    base = _f32(skill6 + _f32(stat5a8 * ALT_C_STAT))
    argument = _f32(base + _f32(weighted_rows * ALT_C_FINAL))
    return AltFactor(argument,
                     max(0, min(90, _native_round(_f32(modifier_result)))))
