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
    skills: tuple = ()
    modifier_rows: tuple = ()
    slice_words: tuple | None = None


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


def apply_alt_direct_hit(state, event, flag_f58: int = 0):
    """0x1401ccac direct path: event total deducted from target LIFE.

    Returns the deducted amount, or None when flags lack 0x400 (the
    0x10 defense-early shape leaves LIFE untouched). The write goes
    through the LIFE setter with the explicit +0xf58 flag. Models
    only the flags gate; the live-src and party-split gates are the
    caller's, and the 0x88 branch is apply_alt_distributed_hit.
    """
    _src, tgt, flags, total, _tail = event
    if not flags & 0x400:
        return None
    target = state.fighter(tgt)
    before = target.life
    target.life = set_life(before, flag_f58, before - total)
    return before - target.life


def set_life(life: int, flag_f58: int, value: int) -> int:
    """0x14019674: unclamped write, or a protected no-lower gate.

    flag_f58 is the explicit [actor+0xf58] value. A zero flag stores
    the value as-is, even below zero; a nonzero flag keeps the
    current LIFE when the value would lower it.
    """
    if flag_f58 == 0:
        return value
    return life if value < life else value


def apply_alt_distributed_hit(state, tgt_key: int, total: int, *,
                              pool_avail: int, life_base: int,
                              flag_f58: int = 0) -> dict:
    """0x1401ce63: pool-capped halving, then the LIFE setter.

    pool_avail and life_base are the explicit 0x1400c1fc and
    0x1400c280 returns; their second outputs are unread on this
    path. Up to half the total is spent from the +0x1500 pool,
    which has no Fighter slot yet and is returned instead.
    """
    share = total >> 1 if total > 0 else 0
    if share > pool_avail:
        share = pool_avail
    target = state.fighter(tgt_key)
    target.life = set_life(target.life, flag_f58, life_base - (total - share))
    return {'share': share, 'pool_after': pool_avail - share,
            'life': target.life}
