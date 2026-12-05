"""Recovered arithmetic for a successful Server.dll attack with mask 0x40.

These are calculator steps for x87 precision control 00 and round-to-nearest.
The caller supplies the draw, target stats and any additional effect amounts.
Attack selection, hit rolls and optional factor modifiers are handled elsewhere.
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


# 0x140569fa section constant from the Server image (.data1).
DMG_C_BOOST = struct.unpack('<f', bytes.fromhex('33 33 93 3f'))[0]


@dataclass(frozen=True)
class DefenseFactor:
    argument: float
    percent: int


def physical_defense_factor(stat6: int, base_stat: int,
                            rows: Iterable[tuple[int, int]] = ()) -> DefenseFactor:
    """0x1400a870 for the identity modifier. Supply only resolved rows.

    Each row is the value returned by vtable slot +0x2c and [row+0x7c].
    The accumulator is rounded after each arithmetic step under this x87 mode.
    """
    third = _f32(0.334)
    weighted_rows = 0.0
    for modifier, row_value in rows:
        weight = _f32(_f32(modifier * _f32(0.005)) + 0.5)
        term = _f32(weight * (row_value & 0xFFFFFFFF))
        weighted_rows = _f32(weighted_rows + term)
    base = _f32(stat6 + _f32(base_stat * third))
    argument = _f32(base + _f32(weighted_rows * third))
    return DefenseFactor(argument, max(0, min(90, _native_round(argument))))


def life_steal_bonus(source_skill: int, target_life: int) -> int:
    """LIFE-steal amount at 0x14056be4, before clamping the attacker's LIFE."""
    if source_skill < 15 or target_life <= 0:
        return 0
    return max(1, _native_round(_f32(target_life * _f32(0.05))))


@dataclass(frozen=True)
class PhysicalDamage:
    argument: float
    rounded_base: int
    total: int


def physical_damage_after_defense(draw: int, percent: int, addend: int = 0,
                                  *, hit_config_8c: int = 0,
                                  dfe8_flags: int = 0) -> PhysicalDamage:
    """0x140569fa and 0x14056dbf with an explicit 1.15 boost gate.

    draw is the explicit base damage read at section entry. The boost
    multiplies the argument by f32(1.15) only when [*0x1407fc64+0x8c]
    is nonzero and the 0x1400dfe8 return has bit 0x20; both values
    are explicit inputs. Masks 0x40, 0x80 and 0x100 share this section.
    """
    multiplier = _f32(1.0 + _f32(percent * _f32(-0.01)))
    argument = _f32(draw * multiplier)
    if hit_config_8c != 0 and dfe8_flags & 0x20:
        argument = _f32(argument * DMG_C_BOOST)
    rounded_base = _native_round(argument)
    return PhysicalDamage(argument, rounded_base, max(1, rounded_base + addend))
