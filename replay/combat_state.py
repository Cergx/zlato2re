"""Minimal combat-state reducer: early exits and factor hits.

Fighter keys travel as parameters; nothing here is bound to hero/Ilon.
Healing is clamped to the attacker's maximum LIFE when it is known
(None means unobserved: the gain applies unclamped).
"""
from __future__ import annotations

from dataclasses import dataclass, field

from replay.physical_damage import (life_steal_bonus,
                                    physical_damage_after_defense,
                                    physical_defense_factor)
@dataclass
class Fighter:
    key: int
    name: str
    life: int
    max_life: int | None = None
    ap: int | None = None


@dataclass
class CombatState:
    fighters: dict[int, Fighter] = field(default_factory=dict)

    def fighter(self, key):
        return self.fighters[key]


def apply_early_exit(state, src, tgt, mask):
    """Observed 0x4-mark transform; no LIFE changes by construction."""
    return [src, tgt, mask | 0x4, 0, 0]


def apply_precheck_trigger(state, attacker_key):
    """0x8 outcome: source AP zeroed, LIFE preserved. Returns the mark bit."""
    attacker = state.fighter(attacker_key)
    if attacker.ap is None:
        raise ValueError(f'source AP unknown for key {attacker_key}')
    attacker.ap = 0
    return 0x8


def apply_factor_hit(state, attacker_key, target_key, *, draw, stat6,
                     base_stat, rows, steal_skill):
    """Factor hit: damage to the target, clamped steal to the attacker."""
    attacker = state.fighter(attacker_key)
    target = state.fighter(target_key)
    factor = physical_defense_factor(stat6, base_stat, rows)
    steal = life_steal_bonus(steal_skill, target.life)
    damage = physical_damage_after_defense(draw, factor.percent, steal)
    target.life -= damage.total
    gained = steal
    if attacker.max_life is not None:
        gained = min(steal, max(0, attacker.max_life - attacker.life))
    attacker.life += gained
    return {'factor': factor.percent, 'steal': steal, 'gained': gained,
            'damage': damage.total}


def apply_alt_direct_hit(state, event):
    """0x1401ccac direct path: event total deducted from target LIFE.

    Returns the deducted amount, or None when flags lack 0x400 (the
    0x10 defense-early shape leaves LIFE untouched). Models only the
    flags gate; the live-src, party-split and 0x88 distribution gates
    are the caller's, and distribution stays open.
    """
    _src, tgt, flags, total, _tail = event
    if not flags & 0x400:
        return None
    target = state.fighter(tgt)
    target.life -= total
    return total
