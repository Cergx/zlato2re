"""R/P/Q dispatch of one Server.dll calculator call, with the 0x8 precheck.

P is the probabilistic roll at 0x14006288: outside (0, 1] the result is
decided without a draw; otherwise the scaled 15-bit draw must be strictly
below the probability. R bypasses P when [*0x1407fb60+0x8c] is nonzero.
Q rejects when the +0x244 field in the target's referenced record is 1.
Before all that, the 0x8 precheck at 0x14055ffb rolls once: a 1 zeroes
the source AP and marks bit 0x8, anything else continues to R/P/Q.
"""
from __future__ import annotations

import struct


def _f32(value: float) -> float:
    return struct.unpack("<f", struct.pack("<f", value))[0]


# 0x1408d7c4 in the Server image: binary32 representation of 1/32767.
DRAW_SCALE = struct.unpack("<f", bytes.fromhex("00010038"))[0]
DRAW_MAX = 0x7FFF


def p_roll(prob: float, draw: int | None) -> bool:
    """0x14006288: True passes toward Q, False takes the early exit."""
    prob = _f32(prob)
    if not (prob > 0.0):
        return False
    if prob > 1.0:
        return True
    if draw is None or not 0 <= draw <= DRAW_MAX:
        raise ValueError(f'draw outside the 15-bit contract: {draw}')
    return _f32(draw * DRAW_SCALE) < prob


def q_reject(field244: int) -> bool:
    """0x14056112: [target+0x5e0] points to the record with field +0x244."""
    return field244 == 1


def dispatch_branch(mask: int):
    """0x1405611b dispatch on the calculator's already normalized mask."""
    masked = mask & 0x1E0
    if masked == 0x40:
        return {'branch': 'factor-0x40', 'entry': 0x1405715A}
    if masked == 0x100:
        return {'branch': 'alt-0x100', 'entry': 0x140568C5}
    if masked == 0x80:
        return {'branch': 'path-0x80', 'entry': 0x1405613D}
    if masked == 0x20:
        return {'branch': 'path-0x20', 'entry': 0x14056179}
    return {'branch': 'default', 'entry': 0x140568E7}


def precheck_outcome(*, hit_config: int, prob: float, draw: int | None):
    """0x14055ffb region: roll 1 triggers the 0x8 exit, else pass on.

    prob comes from 0x1400ba54 upstream (unrecovered: explicit parameter)
    and the RNG draw is unsampled by the trace (explicit parameter).
    """
    if hit_config != 0:
        return {'outcome': 'pass'}
    if p_roll(prob, draw):
        return {'outcome': 'early', 'via': 'precheck-0x8'}
    return {'outcome': 'pass'}


def decide_call(prob: float, draw: int | None, field244: int, mask: int, *, hit_config: int = 0):
    """Evaluate this gate after the preliminary 0x8 check, if applicable."""
    if hit_config == 0 and not p_roll(prob, draw):
        return {'outcome': 'early', 'via': 'P'}
    if q_reject(field244):
        return {'outcome': 'early', 'via': 'Q'}
    return {'outcome': 'dispatch', **dispatch_branch(mask)}


def observed_branch(p_test: dict, branch_order: list):
    """Coherent early exit from observed records (draw unsampled).

    Used where the trace holds the P result and the branch order but not
    the RNG draw itself: the case confirms the observed branch.
    """
    if p_test == {'eax': 0, 'zf': True} and branch_order == ['BRANCH_E']:
        return {'outcome': 'early', 'via': 'P', 'observed': True}
    if branch_order == ['BRANCH_Q', 'BRANCH_E']:
        return {'outcome': 'early', 'via': 'Q', 'observed': True}
    raise ValueError(f'incoherent observed branch: {p_test} {branch_order}')
