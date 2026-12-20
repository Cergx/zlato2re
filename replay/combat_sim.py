"""Scripted GoldenLand battle sim, headless port.

One slot1-like fight (Cergx + Zemfira vs Ilon) with fixed order and
targets. Ilon->hero runs the REAL ported 0x100 chain (alt_full_strike)
with bundles frozen from the live f26c3 CRIT fixture and seeded 15-bit
draws (P, range, crit, defense); crits and defense early-exits appear
in the log. That chain pair is ONE frozen live scenario (f26c3), not
a general attacker model: do not over-read the outcome spread. All
other pairs use p_roll + fixed measured means (their
factor rows were never isolated): Ilon->Zem P0.64 (measured), hero/
Zem->Ilon P0.85 ([INFERENCE] symmetric). LIFE 80/44/99 from live
sheets; death ends that fighter; Ilon dead is victory, party wiped is
defeat. Ilon turns run modelled resolver arming (replay/ai_arm.py):
RNG weapon pick + d598 keep branch; the frozen chain fires only on
a ranged (0x100) pick, melee picks take the mean path. Range gating
is modeled when positions+weapon_range are explicit (slice 2).
Spells are opt-in (hero_spell): the hero casts via
the contained resolve_cast join with effect records ticking at
round end; the frozen demo path stays spell-free.
"""
from __future__ import annotations

import copy
import math
import random
import struct

from replay.ai_arm import (MASK_RANGED, ILON_WEAPON_MASKS, arm_enemy_attack,
                           resolver_range_distance, resolver_weapon_tail,
                           resolver_move_cost, resolver_path_forecast,
                           PATH_MAP_MISSING, PATH_COST_MISSING,
                           PATH_NO_ROUTE)
from replay.alt_factor import alt_full_strike
from replay.calc_gate import DRAW_MAX, p_roll
from replay.target_selection import (HateEntry, TargetContext,
                                     TargetRecord, select_target)

# Frozen f26c3 Ilon->hero bundles (tests/fixtures/alt100_live_crit.json);
# only the four 15-bit draws vary per attack.
ILON_HERO_RANGE = {'handle': 233, 'row_fields': (17, 27), 'v2c': 100,
                   'f94': 1.190000057220459, 'g7c8': 0.0,
                   'mod_lo': 20.2300014, 'mod_hi': 32.13}
ILON_HERO_CRIT = {'crit_pct': 6, 'crit_mult': 1.8000000715255737}
ILON_HERO_DEFENSE = {'def_pct': 13}
ILON_HERO_FACTOR = {'skill6': 1, 'stat5a8': 14,
                    'rows': [(97, 25), (99, 17), (96, 17)],
                    'modifier_result': 25.0565987}
ILON_HERO_DAMAGE = {'addend': 1, 'hit_config_8c': 0, 'dfe8_flags': 0}
ILON_HERO_P = 0.85

PAIR_P = {
    ('hero', 'ilon'): 0.85,   # [INFERENCE] symmetric
    ('zem', 'ilon'): 0.85,    # [INFERENCE] symmetric
    ('ilon', 'zem'): 0.64,    # measured f28c2
    ('ilon', 'hero'): 0.85,   # [INFERENCE] melee-pick mean path (ai_arm)
}
MEAN_DAMAGE = {'hero': 20, 'zem': 18, 'ilon': 24}
# Bow 713 .itm base totals 11-19 (mean 15); the sim keeps flat 20
# because raw base WITHOUT the stat/factor addends flips seed1 to
# defeat (verified). The +~5 (strength/skill/factor) stays live.
# The 3 ARW_ ammo uids (WPN_arrow census); the hero's bow fires these.
ARROW_UIDS = frozenset({919, 920, 921})
# The 3 BLT_ ammo uids (WPN_bolt census); Zemfira's crossbow fires these.
BOLT_UIDS = frozenset({922, 923, 924})
MAX_LIFE = {'hero': 80, 'zem': 44, 'ilon': 99}
ORDER = (('hero', 'ilon'), ('zem', 'ilon'), ('ilon', 'hero'), ('ilon', 'zem'))


def _ilon_hero_strike(rng: random.Random) -> tuple[bool, int, bool]:
    """One Ilon->hero attack through the ported chain.

    Returns (hit, damage, crit). A failed P roll misses outright; a
    defense early-exit preserves the computed value (status 1, bit 0x10)
    and still deals it.
    """
    if not p_roll(ILON_HERO_P, rng.randrange(DRAW_MAX + 1)):
        return False, 0, False
    out = alt_full_strike(
        3, 1, 0, dict(ILON_HERO_RANGE),
        draw_rng=rng.randrange(DRAW_MAX + 1),
        crit_bundle=dict(ILON_HERO_CRIT,
                         crit_draw=rng.randrange(DRAW_MAX + 1)),
        hit_config=0,
        defense_bundle=dict(ILON_HERO_DEFENSE,
                            def_draw=rng.randrange(DRAW_MAX + 1)),
        factor_bundle={key: (list(value) if key == 'rows' else value)
                       for key, value in ILON_HERO_FACTOR.items()},
        damage_bundle=dict(ILON_HERO_DAMAGE))
    if out.status != 1 or out.event is None:
        return False, 0, False
    return True, out.event[3], out.crit


def worn_first_ammo(worn, backpack, quiver):
    """(uid, amount) stacks in native spend order: worn before backpack.

    ``worn``/``backpack`` are (kind, uid, amount) records as returned by
    save_reader.load_hero_worn / load_hero_wallet items. Same-session
    capture (slot1, pid1752): one crossbow shot decremented only the
    worn BLT_1_0_5 stack (runtime key 129, 50->49) while backpack
    stacks of the same uid (keys 94/95 x50, 106 x44) stayed unchanged.
    """
    stacks = []
    for _kind, uid, amount, *_rest in tuple(worn) + tuple(backpack):
        if uid in quiver and amount > 0:
            stacks.append((uid, amount))
    return tuple(stacks)


# Ammo binding is by EQUIPPED WEAPON family, not actor role: a bow
# template and its arrows share WPN_arrow, a crossbow and its bolts
# share WPN_bolt (replay/weapon_ammo census). Live proof: slot1 hero
# wearing crossbow 702 spent worn bolt uid922 (C582/C589; commit
# 212e391243 key129 stack 50->49). FAMILY_AMMO pins the ammo uids
# per ranged family (census-tested); melee families have no entry.
FAMILY_AMMO = {'WPN_arrow': ARROW_UIDS, 'WPN_bolt': BOLT_UIDS}


def worn_ranged_family(worn, templates, labels):
    """Ammo family of the first worn ranged weapon, or None.

    ``worn`` records are (kind, uid, amount, ...); ``templates`` is
    load_weapon_templates() (uid -> WPN_* family) and ``labels``
    load_item_labels() (uid -> {'tech': ...}). Ranged weapons are
    BOW_*/CBW_* techs; ammo records (ARW_*/BLT_*) never qualify.
    """
    for _kind, uid, _amount, *_rest in tuple(worn or ()):
        tech = (labels.get(uid) or {}).get('tech') or ''
        if tech.startswith(('BOW_', 'CBW_')):
            family = templates.get(uid)
            if family in FAMILY_AMMO:
                return family
    return None


def demo_hero_ammo(worn, wallet,
                   quiver=ARROW_UIDS) -> tuple[tuple[int, int], ...]:
    """Hero ammo stacks for the viewer from a loaded save.

    ``worn`` is a load_hero_inventory worn tuple; ``wallet`` is the
    SavedWallet (its ``.items`` are the backpack records) or a plain
    iterable of the same records, or None when no save owner is
    loaded. Native spend order (worn before backpack) via
    worn_first_ammo. ``quiver`` is the equipped weapon's ammo set
    (FAMILY_AMMO by worn_ranged_family; default arrows for the
    explicit demo battle). Empty when the hero carries none.
    """
    backpack = getattr(wallet, 'items', wallet) or ()
    return worn_first_ammo(worn or (), backpack, quiver)


# Live slot1 hero bow shot (C582, runs/iteration2677-c582): AP
# 38 -> 26, COST_CMP observer cost=12 at the FUN_1400a014 affordability
# compare. The hero weapon AP-cost default; callers with a decoded
# weapon record pass weapon_ap_cost(...) output instead.
HERO_WEAPON_COST = 12


def new_battle_state(*, hero_ammo=((919, 50), (920, 50)),
                     zem_ammo=((924, 50),), hero_pools=(50, 38),
                     hero_spell: str | None = None, max_life=None,
                     hero_weapon_cost=HERO_WEAPON_COST, turn_ap=None,
                     positions=None, weapon_range=None,
                     hero_ammo_family='WPN_arrow',
                     zem_ammo_family='WPN_bolt', los=None,
                     pools=None, weapon_cost=None):
    """Explicit battle state for step_attack (viewer skirmish + demo).

    Life/alive/ammo/pools/records are plain mutable containers the
    caller keeps across actions. spell_args defaults reproduce the
    frozen demo's slot1-Cergx-like cast inputs exactly.

    AP model (native): every modeled actor has a per-turn AP pool
    in pools[actor][1], recomputed at turn start by the CALLER via
    begin_turn (FUN_140182c0/FUN_1400c458 recompute) to
    turn_ap[actor]; weapon actions are admitted only when current
    AP >= weapon_cost[actor] (FUN_1400a014 compare, RE-C572
    affordability_rule) and debit the cost on execution
    (FUN_140265b4 unified executor; C582 live spend 12). Only the
    hero is modeled by default: Zemfira/Ilon weapon costs and
    turn-AP values are not bound in retained evidence, so their
    actions stay ungated/unmetered (documented limit, not zeros).
    pools/weapon_cost extend the model to other actors explicitly
    (e.g. the live-fields Ilon turn: pools {'ilon': [0, 40]},
    weapon_cost {'ilon': 15} - AP 40 at the first COMMIT, 25 after
    the first executed attack, two CALL_CALC in one turn).

    Range (optional, explicit): positions maps actor -> grid cell
    (+0x604/+0x608 cells; px = cell*12+6 / *9+4 per FUN_140222d0);
    weapon_range maps actor -> range in the resolver's units.
    When both are modeled for an action, step_attack refuses
    'out-of-range' when octile dist - 3 > range (FUN_14019b84
    weapon branch compare; dist = TRUNC(max+0.375*min) cells via
    ai_arm.resolver_range_distance). The +0x224 range field's units
    vs .itm attack_distance are NOT bound (80 for bow 713 cannot
    be cells if dist is cells) — callers pass range in dist units
    explicitly; default None = ungated (frozen demo unchanged).

    LOS (optional, explicit): state['los'] is a caller predicate
    los(src, tgt, src_pos, tgt_pos) -> bool (clear). The native
    combat-side visibility predicate for player attacks is not
    separately bound (resolver gates are reach FUN_14034ae8 +
    relation matrix FUN_140197c8; replay/los.py ports the
    path-smoothing DDA predicates FUN_14014d70/FUN_14012d4c,
    fixture-arbitrated). Callers bind los_clear with scene
    pass_grid/collision inputs when available; default None =
    ungated. Gate order: range -> LOS -> AP -> ammo.
    """
    life = dict(max_life or MAX_LIFE)
    spell_entry = None
    if hero_spell is not None:
        from replay.magic_entries import load_magic_entries
        spell_entry = load_magic_entries()[hero_spell]
    costs = {}
    if hero_weapon_cost is not None:
        costs['hero'] = hero_weapon_cost
    costs.update(weapon_cost or {})
    # Explicit priority: a partial turn_ap (e.g. the training scenario
    # adds only the NPC's entry) is completed from the loaded hero reserve,
    # so begin_turn always covers the hero; an explicitly passed hero
    # value wins. The value is this save's reserve, never a global max.
    turn_ap = {'hero': hero_pools[1], **(turn_ap or {})}
    # Quivers follow each actor's EQUIPPED weapon family (bow ->
    # arrows, crossbow -> bolts, whoever holds it); melee/unknown
    # families get no quiver entry (no ammo spend modeled).
    quivers = {}
    for actor, family in (('hero', hero_ammo_family),
                          ('zem', zem_ammo_family)):
        if family in FAMILY_AMMO:
            quivers[actor] = FAMILY_AMMO[family]
    return {'life': life, 'max_life': dict(life),
            'alive': dict.fromkeys(life, True),
            'ammo': {'hero': [[uid, left] for uid, left in hero_ammo],
                     'zem': [[uid, left] for uid, left in zem_ammo]},
            'quivers': quivers,
            'pools': {'hero': list(hero_pools),
                      **{name: list(p) for name, p in (pools or {}).items()}},
            'weapon_cost': costs, 'turn_ap': dict(turn_ap),
            'positions': dict(positions or {}),
            'weapon_range': dict(weapon_range or {}),
            'los': los,
            'records': {name: [] for name in life},
            'spell_entry': spell_entry, 'hero_spell': hero_spell,
            'spell_args': {'intel': 11, 'skill17': 1, 'school_skill': 1,
                           'target_energy': 50}}


def begin_turn(state, actor):
    """Turn-start AP recompute (FUN_140182c0): pools[actor][1] :=
    turn_ap[actor] for AP-modeled actors; no-op otherwise. EP is
    NOT recomputed (persistent pool, live EP debits persist)."""
    turn_ap = state.get('turn_ap') or {}
    if actor in turn_ap and actor in state.get('pools', {}):
        state['pools'][actor][1] = turn_ap[actor]


def set_life(state, actor, value):
    """Single LIFE write path: clamp to [0, max_life] and sync
    alive (alive := LIFE > 0). Death resolution in step_attack
    writes through here implicitly (life 0 + alive False)."""
    clamped = max(0, min(int(value), state['max_life'][actor]))
    state['life'][actor] = clamped
    state['alive'][actor] = clamped > 0
    return clamped


def battle_over(state) -> bool:
    """Solo-skirmish end condition: Ilon dead (victory side) or
    hero dead. Zemfira's death alone does not end the solo loop."""
    return not state['alive'].get('ilon') or not state['alive'].get('hero')


def attack_admission(state, src, tgt):
    """Predict step_attack's weapon gates without executing or drawing.

    A pure mirror, in the SAME refusal order: down, range, LOS, AP,
    ammo. It mutates nothing and consumes no RNG, so a caller may use
    it for a pre-click preview. Returns (allowed, reason, detail):
    allowed is True or False, or None when the path is not a plain
    weapon attack (an armed spell), where only the boundary is
    reported. An allowed attack may still miss: hit is never predicted.
    """
    life, alive = state['life'], state['alive']
    detail = {}
    if not alive.get(src) or not alive.get(tgt):
        return False, 'down', detail
    if src == 'hero' and state.get('spell_entry') is not None:
        return None, 'spell', detail
    positions = state.get('positions') or {}
    src_range = (state.get('weapon_range') or {}).get(src)
    if (src_range is not None and src in positions
            and tgt in positions):
        sp, tp = positions[src], positions[tgt]
        dist = resolver_range_distance(tp[0] - sp[0], tp[1] - sp[1])
        detail['dist'] = dist
        if dist - 3 > src_range:
            return False, 'out-of-range', detail
    los_fn = state.get('los')
    if los_fn is not None and src in positions and tgt in positions:
        if not los_fn(src, tgt, positions[src], positions[tgt]):
            return False, 'no-los', detail
    ap_cost = (state.get('weapon_cost') or {}).get(src)
    if ap_cost is not None:
        detail['ap_cost'] = ap_cost
        src_pools = (state.get('pools') or {}).get(src)
        if src_pools is not None:
            detail['ap_have'] = src_pools[1]
            if src_pools[1] < ap_cost:
                return False, 'no-ap', detail
    quivers = state.get('quivers') or {}
    if src in quivers:
        quiver = quivers[src]
        ammo = state.get('ammo') or {}
        stack = next((entry for entry in ammo.get(src, [])
                      if entry[0] in quiver and entry[1] > 0), None)
        if stack is None:
            return False, 'no-ammo', detail
        detail['ammo'] = sum(left for uid, left in ammo[src]
                             if uid in quiver)
    return True, None, detail


def step_attack(state, src, tgt, rng, arm_rng, rnd) -> list:
    """Resolve ONE action (spell cast, shot, or arming+strike).

    Mutates state (life/alive/ammo/pools/records); returns the
    event dicts it produced (action event + optional death event).
    Draw order per action is frozen-demo identical: spell (no
    draws) -> ammo spend -> Ilon arming (arm_rng) -> chain/mean
    strike (rng). Outcome checks stay with the caller.
    """
    life, alive = state['life'], state['alive']
    ammo, records, pools = state['ammo'], state['records'], state['pools']
    spell_entry = state.get('spell_entry')
    if not alive.get(src) or not alive.get(tgt):
        return []
    events = []
    if src == 'hero' and spell_entry is not None:
        from replay.magic_entries import resolve_entry_cast
        sa = state.get('spell_args') or {}
        cast = resolve_entry_cast(
            spell_entry, caster_ep=pools['hero'][0],
            caster_ap=pools['hero'][1], caster_life=life['hero'],
            caster_life_max=state['max_life']['hero'],
            target_life=life[tgt],
            target_energy=sa.get('target_energy', 50),
            intel=sa.get('intel', 11), skill17=sa.get('skill17', 1),
            school_skill=sa.get('school_skill', 1), amount_draw=0,
            effect_records=records[tgt])
        if cast['cast']:
            pools['hero'] = [cast['caster_ep'], cast['caster_ap']]
            if 'effect_records' in cast:
                records[tgt] = cast['effect_records']
            if 'target_life' in cast:
                life[tgt] = cast['target_life']
            dmg = cast.get('delta') or 0
            events.append({'round': rnd, 'src': src, 'tgt': tgt,
                           'via': 'spell', 'spell': state.get('hero_spell'),
                           'hit': True, 'dmg': dmg, 'crit': False,
                           'arm': None, 'life': dict(life)})
            if life[tgt] <= 0:
                alive[tgt] = False
                life[tgt] = 0
                events.append({'round': rnd, 'death': tgt})
            return events
    # Range gate (only when positions+range are modeled for src):
    # resolver compare dist-3 <= weapon_range (FUN_14019b84).
    # Refusal precedes AP/ammo costs and consumes no draws.
    dist = None
    src_range = (state.get('weapon_range') or {}).get(src)
    positions = state.get('positions') or {}
    if (src_range is not None and src in positions
            and tgt in positions):
        sp, tp = positions[src], positions[tgt]
        dist = resolver_range_distance(tp[0] - sp[0], tp[1] - sp[1])
        if dist - 3 > src_range:
            events.append({'round': rnd, 'src': src, 'tgt': tgt,
                           'via': 'mean', 'hit': False, 'dmg': 0,
                           'crit': False, 'refused': 'out-of-range',
                           'dist': dist, 'life': dict(life)})
            return events
    # LOS gate (only when a predicate is modeled and both cells
    # are known): blocked line refuses before AP/ammo costs.
    los_fn = state.get('los')
    if los_fn is not None and src in positions and tgt in positions:
        if not los_fn(src, tgt, positions[src], positions[tgt]):
            events.append({'round': rnd, 'src': src, 'tgt': tgt,
                           'via': 'mean', 'hit': False, 'dmg': 0,
                           'crit': False, 'refused': 'no-los',
                           'dist': dist, 'life': dict(life)})
            return events
    # AP admission (FUN_1400a014 <= actor+0x1504 compare, RE-C572):
    # insufficient AP refuses before any ammo spend or RNG draw.
    ap_cost = (state.get('weapon_cost') or {}).get(src)
    src_pools = pools.get(src) if ap_cost is not None else None
    if src_pools is not None and src_pools[1] < ap_cost:
        events.append({'round': rnd, 'src': src, 'tgt': tgt,
                       'via': 'mean', 'hit': False, 'dmg': 0,
                       'crit': False, 'refused': 'no-ap',
                       'ap_cost': ap_cost, 'life': dict(life)})
        return events
    if src in state['quivers']:
        quiver = state['quivers'][src]
        stack = next((entry for entry in ammo[src]
                      if entry[0] in quiver and entry[1] > 0), None)
        if stack is None:
            events.append({'round': rnd, 'src': src, 'tgt': tgt,
                           'via': 'mean', 'hit': False, 'dmg': 0,
                           'crit': False, 'refused': 'no-ammo',
                           'life': dict(life)})
            return events
        stack[1] -= 1
    if src_pools is not None:
        # Execution debit (FUN_140265b4; C582 hero spend 38 -> 26).
        src_pools[1] -= ap_cost
    arm = None
    if src == 'ilon':
        # Resolver arming (replay/ai_arm.py): RNG pick from
        # Ilon's live-observed mask list, d598 keep branch
        # (no override write observed live). Final mask
        # gates the frozen ranged chain vs the mean path.
        arm = arm_enemy_attack(ILON_WEAPON_MASKS, arm_rng,
                               b228_ok=False, selector=3)
    if ((src, tgt) == ('ilon', 'hero')
            and arm['final_mask'] == MASK_RANGED):
        hit, dmg, crit = _ilon_hero_strike(rng)
        via = 'chain'
    else:
        draw = rng.randrange(DRAW_MAX + 1)
        hit = p_roll(PAIR_P[(src, tgt)], draw)
        dmg, crit = (MEAN_DAMAGE[src] if hit else 0), False
        via = 'mean'
    life[tgt] -= dmg
    event = {'round': rnd, 'src': src, 'tgt': tgt, 'via': via,
             'hit': hit, 'dmg': dmg, 'crit': crit,
             'arm': arm, 'life': dict(life)}
    if src_pools is not None:
        event['ap_cost'] = ap_cost
        event['ap_after'] = src_pools[1]
    if dist is not None:
        event['dist'] = dist
    events.append(event)
    if life[tgt] <= 0:
        alive[tgt] = False
        # Native contract (FUN_14018350): the death branch
        # (LIFE<1 and kind actor+0x168 != 0xe) sets mode 0xe
        # via vcall slot+0x34 and returns WITHOUT zeroing
        # LIFE; zeroing happens on a later tick in the
        # fallthrough block (actor+0x654!=0, provider
        # DAT_14088e14 slot+8!=0, then lock +0xf58==0 or
        # LIFE<1 -> LIFE:=0). Kind 0xe skips the death
        # branch entirely (evidence/dur168-kind-field-
        # 20261215.json). This scripted sim has no reads in
        # between, so zeroing at the death event matches the
        # gated native outcome here.
        life[tgt] = 0
        events.append({'round': rnd, 'death': tgt})
    return events


# f32 at Server.dll 0x1408DC60: the weight FUN_1400d6e0 applies to the
# INT/WIS/LUCK term. Kept as the exact float32 value, not 0.9.
NATIVE_PRIORITY_SCALE = struct.unpack('<f', bytes.fromhex('6666663f'))[0]

# The seven attribute getters of FUN_1400d6e0 by IDSPEC id, in the two
# groups it sums (S over the first four, T over the rest). The actor
# block stores them at +0x50 (6 STR), +0x54 (7 CON), +0x58 (9 DEX),
# +0x5c (8 PER), +0x60 (10 INT), +0x64 (11 WIS), +0x68 (12 LUCK) -
# DEX before PER, unlike the IDSPEC numbering.
PRIORITY_HEAD_IDS = (6, 7, 8, 9)
PRIORITY_TAIL_IDS = (10, 11, 12)
ATTRIBUTE_BLOCK_SLOTS = {6: 0, 7: 1, 9: 2, 8: 3, 10: 4, 11: 5, 12: 6}


def _f32(value):
    return struct.unpack('<f', struct.pack('<f', value))[0]


def trunc_div(value, divisor):
    """Signed C division: truncates toward zero (sar + sign fix, magic /3)."""
    return value // divisor if value >= 0 else -((-value) // divisor)


def block_attributes(block):
    """{IDSPEC id: stored value} for the seven attribute dwords of a block.

    The block is the 71-dword actor record (save body / actor+0xff0)
    the calculator copies with 0x14007e20; slots follow the getter
    offsets in ATTRIBUTE_BLOCK_SLOTS.
    """
    if len(block) < 71:
        raise ValueError('expected a 71-dword actor block')
    return {stat: block[slot] for stat, slot in ATTRIBUTE_BLOCK_SLOTS.items()}


def native_priority_value(attributes, double=False):
    """Exact f32 total of FUN_1400d6e0 before its id-24 modifier pipeline.

    attributes = {IDSPEC id 6..12: getter-final value} (block_attributes
    for a raw block). first = trunc(S/4) via the sar + sign-correction
    pair at 0x1400d728, third = trunc(T/3) via the 0x55555556 magic,
    weighted by the f32 constant and added to first in double, then
    narrowed to f32 (0x1400d7a5). double is the caller's
    0x1400cb64(key, 0x18) >= 10 decision (block dword 35). Hero:
    S=59, T=31 -> 14 + 9.0000004 = 22.99999976 -> f32 23.0.
    """
    missing = [stat for stat in PRIORITY_HEAD_IDS + PRIORITY_TAIL_IDS
               if stat not in attributes]
    if missing:
        raise KeyError('missing attribute ids: %s' % missing)
    s = sum(attributes[stat] for stat in PRIORITY_HEAD_IDS)
    first = trunc_div(s, 4)
    t = sum(attributes[stat] for stat in PRIORITY_TAIL_IDS)
    third = trunc_div(t, 3)
    total = _f32(first + _f32(third * NATIVE_PRIORITY_SCALE))
    if double:
        total = _f32(total * 2)
    return total


def native_priority(attributes, modifiers=(), double=False):
    """FUN_1400d6e0 priority: the f32 total after id-24 modifiers, truncated.

    modifiers are id-24 (IDSPEC_INITIATIVE) amounts applied in order
    to the f32 total, each step narrowed to f32 as 0x14007fb0 does;
    the final fistp (0xC00) truncates toward zero. They are FLAT adds:
    the native pipeline's replace/percent shapes are not modeled.
    Truncation happens only at the end. Zemfira's block (S=49, T=41)
    gives 12 + 13*0.9f = 23.7000008 -> 23, and a fractional -0.5
    modifier gives 23.2000008 -> 23, not 22 (trunc first then add
    would give 23 - 0.5 = 22.5 -> 22).
    """
    value = native_priority_value(attributes, double)
    for modifier in modifiers:
        value = _f32(value + _f32(modifier))
    return int(value)


# Skirmish actor -> person label in sdb/persons/dynamiclitnames.sdb.
# The save child record carries the lit-name id; the label joins them.
AI_ACTOR_PERSON_LABELS = {'ilon': 'Илон', 'zem': 'Земфира'}


def order_by_priority(participants, priority):
    """Turn order from per-actor priorities, highest first.

    Mirrors the native dispatcher queue: entries are sorted by their
    priority field descending (comparator 0x14016238). Ties keep the
    given (explicit) order here; the native qsort returns 0 for equal
    priorities, so its tie order is unspecified and must not be read
    as a rule. Every participant needs a measured priority: a missing
    one is refused, never invented.
    """
    missing = [name for name in participants if name not in priority]
    if missing:
        raise KeyError('no measured turn priority for: '
                       + ', '.join(missing))
    return tuple(sorted(participants,
                        key=lambda name: -int(priority[name])))


def new_skirmish(*, hero_ammo=((919, 50), (920, 50)), hero_pools=(50, 38),
                 hero_life=80, seed=1, hero_spell=None,
                 hero_weapon_cost=HERO_WEAPON_COST, turn_ap=None,
                 positions=None, weapon_range=None,
                 zem_ammo=((924, 50),), include_zem=False,
                 hero_ammo_family='WPN_arrow',
                 zem_ammo_family='WPN_bolt', turn_order=None,
                 los=None, pools=None, weapon_cost=None,
                 turn_priority=None, current=None,
                 route_world=None, resolver_route_cost=None,
                 npc_approach=None):
    """Viewer skirmish session over a persistent battle state.

    Native turn structure (C589/C582 live): a combatant's TURN
    admits repeated ACTIONS debiting the turn AP pool (hero shots
    38->26->14 in one turn); the turn ends only when the player
    passes (Space = vk_skip_turn) or the actor is done; AI actors
    execute their turn when reached. A ROUND is one full cycle
    through turn_order back to the first (hero) participant.
    turn_order is an explicit caller input (default hero-first) and
    wins over turn_priority: pass measured per-actor priorities
    (turn_priority) to derive the order with order_by_priority
    instead. Without either input the hero-first default stays; no
    priority is ever guessed. current defaults to the queue head when
    the order came from turn_priority (a fresh battle issues the head
    natively) and to 'hero' for an explicit order (old scenarios and
    entering an already-started hero turn); pass it explicitly to
    choose. skirmish_start runs the AI turns before hero input when
    the battle begins with an NPC at the head.

    skirmish_action = ONE hero action in the current turn (never
    passes); skirmish_end_turn = pass (Space): AI participants act
    once each in order, then control returns to the hero with AP
    recomputed and round incremented. State (life/ammo/pools/
    records/positions) persists across actions and turns.
    hero_life goes through set_life (clamp + alive sync: a hero
    created at LIFE 0 is dead and cannot act).
    """
    st = new_battle_state(hero_ammo=hero_ammo, zem_ammo=zem_ammo,
                          hero_pools=hero_pools, hero_spell=hero_spell,
                          hero_weapon_cost=hero_weapon_cost,
                          turn_ap=turn_ap, positions=positions,
                          weapon_range=weapon_range,
                          hero_ammo_family=hero_ammo_family,
                          zem_ammo_family=zem_ammo_family, los=los,
                          pools=pools, weapon_cost=weapon_cost)
    set_life(st, 'hero', hero_life)
    if turn_order is None:
        turn_order = ('hero', 'zem', 'ilon') if include_zem \
            else ('hero', 'ilon')
        if turn_priority is not None:
            turn_order = order_by_priority(turn_order, turn_priority)
    if current is None:
        current = turn_order[0] if turn_priority is not None else 'hero'
    return {'state': st, 'rng': random.Random(seed),
            'arm_rng': random.Random(seed ^ 0xA11CE), 'round': 1,
            'include_zem': bool(include_zem),
            'turn_order': tuple(turn_order), 'current': current,
            # Resolver approach inputs (ordinary weapon AI, no flag 0x20):
            # the captured native route world answers the FUN_14021754
            # path request; resolver_route_cost(start, route) -> the
            # native accumulated path length, or None when no source.
            'route_world': route_world,
            'resolver_route_cost': resolver_route_cost,
            # NPC approach executor: None keeps the decision-only turn.
            # A dict enables it with explicit participant inputs
            # (profile_xy_step and walk_tick_ms are required: no native
            # NPC profile is recovered, so none is assigned silently);
            # optional idle_tick_ms and max_ticks bound.
            'npc_approach': npc_approach}


def skirmish_start(sk) -> list:
    """Run AI turns from the current participant until the hero's turn.

    A priority-derived battle begins with the queue head, which may be
    an NPC; its turn runs before hero input is accepted. No-op when the
    hero is already current (entering an already-started hero turn) or
    the battle is over. The current participant is assumed to be due
    (not yet acted), which holds at battle start.
    """
    st = sk['state']
    if sk.get('current', 'hero') == 'hero' or battle_over(st):
        return []
    order = sk['turn_order']
    events = []
    idx = order.index(sk['current'])
    while True:
        nxt = order[idx]
        if nxt == 'hero':
            begin_turn(st, 'hero')
            sk['current'] = 'hero'
            mv = sk.get('movement')
            if mv is not None and mv.combat is not None:
                mv.combat.max_ap = st['turn_ap'].get('hero', mv.combat.max_ap)
                mv.start_turn()
            break
        if st['alive'].get(nxt):
            sk['current'] = nxt
            target, _ = _ai_target(sk, nxt, 'ilon' if nxt == 'zem' else 'hero')
            events += _ai_turn(sk, nxt, target)
            if battle_over(st):
                break
        idx += 1
        if idx == len(order):
            idx = 0
            sk['round'] += 1
    return events


def hero_handover_due(st, ap_before):
    """Whether the last hero action spent its AP and the turn must pass.

    One predicate for the synchronous cycle inside skirmish_action and
    the stepped viewer handover (the End turn run): a refusal at zero AP
    debits nothing and never passes the turn.
    """
    return (ap_before > 0 and st['pools']['hero'][1] <= 0
            and not battle_over(st))


def skirmish_action(sk, defer_turn=False) -> list:
    """ONE action by the current (hero) actor this turn.

    Never passes the turn, on success or refusal (native: the
    player may act repeatedly until Space; refusals cost nothing).
    No-op [] when the battle is over or it is not the hero's turn.
    defer_turn=True leaves the last-AP handover to the caller as one
    stepped run (the viewer starts it after the shot's presentation);
    the synchronous default keeps draining the cycle here.
    """
    st = sk['state']
    if battle_over(st) or sk.get('current') != 'hero':
        return []
    if sk.get('movement') is not None:
        st.setdefault('positions', {})['hero'] = tuple(
            sk['movement'].current_cell)
    ap_before = st['pools']['hero'][1]
    events = step_attack(st, 'hero', 'ilon', sk['rng'], sk['arm_rng'],
                         sk['round'])
    if sk.get('movement') is not None and sk['movement'].combat is not None:
        # One reserve: the shared executor mirrors the model's hero AP
        # after an attack, exactly as skirmish_move mirrors it on entry.
        sk['movement'].combat.ap = st['pools']['hero'][1]
    if hero_handover_due(st, ap_before) and not defer_turn:
        # The action spent the last AP: the turn ends here, once. The
        # next command runs in the new turn (AP restored at begin_turn).
        # A refusal at 0 AP debits nothing and never passes the turn.
        # A deferred caller runs the same cycle as ONE stepped run.
        events += _cycle_turns(sk)
    return events


def skirmish_end_turn(sk) -> list:
    """Pass the turn (Space): AI participants act once each in
    turn_order, then control returns to the first participant
    (hero) with begin_turn recompute and round incremented.
    Stops early when the battle ends. No-op [] when over."""
    if battle_over(sk['state']):
        return []
    return _cycle_turns(sk)


def _cycle_turns(sk) -> list:
    """One turn cycle from the current participant back to the hero.

    The hero's AP is restored only by begin_turn at the real turn
    start, never earlier. Shared by the explicit pass and by the
    automatic transition after AP exhaustion (exactly one call).
    The synchronous consumer drains the resumable run to the end; the
    Tk viewer steps the SAME run from its own movement tick.
    """
    return _drain_events(_cycle_turns_steps(sk))


def _drain_events(run):
    """Every logged event of a resumable turn run, in order."""
    return [payload for kind, payload in run if kind == 'event']


def _cycle_turns_steps(sk, clock=None):
    """The turn cycle as resumable items: ('event', e) / ('step', s).

    One implementation for both consumers: the synchronous path drains
    it, the stepped path advances it one item per tick. Only executed
    steps are published - nothing is forecast or replayed, and every
    model/AP update happens exactly where it did in the loop.
    """
    st = sk['state']
    order = sk['turn_order']
    idx = order.index(sk.get('current', 'hero'))
    while True:
        idx = (idx + 1) % len(order)
        nxt = order[idx]
        if idx == 0:
            sk['round'] += 1
        if nxt == 'hero':
            begin_turn(st, 'hero')
            sk['current'] = 'hero'
            mv = sk.get('movement')
            if mv is not None and mv.combat is not None:
                mv.combat.max_ap = st['turn_ap'].get('hero', mv.combat.max_ap)
                mv.start_turn()
            break
        if not st['alive'].get(nxt):
            continue
        sk['current'] = nxt
        tgt, _ = _ai_target(sk, nxt, 'ilon' if nxt == 'zem' else 'hero')
        for item in _ai_turn_steps(sk, nxt, tgt, clock=clock):
            yield item
        if battle_over(st):
            break


def _ai_target(sk, actor, role_default):
    """Target for one AI turn, shared by skirmish_start and _cycle_turns.

    When the caller installed the recovered hate list for this actor
    (sk['targeting'][actor] with 'hate', 'resolve' and an optional
    'context'), the target comes from the ported picker
    (replay.target_selection.select_target, FUN_1401ab74). The role
    default is used only when the list source is missing: a proven
    empty list or a non-empty list without a valid target means no
    attack (the native falls through to the approach/interaction
    branches). Returns (target-or-None, Selection-or-None).
    """
    spec = (sk.get('targeting') or {}).get(actor)
    if spec is None:
        return role_default, None
    hate = spec['build']() if 'build' in spec else spec.get('hate')
    selection = select_target(hate,
                              spec.get('context') or TargetContext(),
                              spec.get('resolve'))
    if selection.status == 'missing-input':
        if spec.get('refuse_missing'):
            return None, selection  # truthful source missing: no attack
        return role_default, selection
    if selection.status == 'chosen':
        return selection.chosen.actor, selection
    return None, selection


_REPLAY_KEYS = {'hero': 1, 'zem': 2, 'ilon': 3}  # run43b registry keys


def install_targeting(sk, actor, *, mode='synthetic', keys=None, relations=None,
                      relation_grid=None, context=None, entries=None):
    """Install a candidate source for one AI actor.

    The list is rebuilt at every decision (the native builder
    FUN_14037048 runs per frame). Two explicit modes:

    mode='replay' - faithful fields only, never invented zeros:
      requires a key for every participant (default: the run43b registry
      keys hero 1, zem 2, ilon 3 - NOT turn order, so initiative cannot
      rename an actor) and, for every entry, either explicit entries or
      live positions for all participants plus relations and their grid.
      Missing inputs make the decision missing (status 'missing-input',
      no attack), not a zero-filled list. field_14fc = current LIFE and
      resolve drops a dead actor, so the picker re-decides.
    mode='synthetic' - an explicit fixture: keys default to turn order,
      positions/relations default to zero and f3 passes through the
      given entries. It is labelled synthetic in the spec.

    f3 is never fabricated in replay mode: pass entries with f3=1 if a
    state carries it (the builder's case-0 branch is not modelled).
    Returns the installed spec; sk['targeting'] is created on demand, so
    scenarios that never call this keep the role-default behavior.
    """
    if mode not in ('replay', 'synthetic'):
        raise ValueError('mode must be replay or synthetic')
    st = sk['state']
    order = tuple(sk.get('turn_order') or ())
    if mode == 'replay':
        key_of = dict(_REPLAY_KEYS)
        key_of.update(keys or {})
        if any(name not in key_of for name in order):
            raise ValueError('replay mode needs a key for every participant')
        missing = [name for name in order if key_of[name] is None]
        if missing:
            raise ValueError('unkeyed participants: %r' % (missing,))
        if len({key_of[name] for name in order}) != len(order):
            raise ValueError('duplicate actor keys')
    else:
        key_of = dict(keys or {})
        for index, name in enumerate(order, 1):
            key_of.setdefault(name, index)
    name_of = {key: name for name, key in key_of.items()}
    relations = dict(relations or {})

    def resolve(key):
        name = name_of.get(key)
        if name is None or not st['alive'].get(name):
            return None
        return TargetRecord(key=key, actor=name, flags_14=2,
                            field_150=0,
                            field_14fc=st['life'].get(name, 0),
                            field_150c=relations.get(name, 0))

    exclude = set()

    def build():
        if entries is not None:
            return [e for e in entries if name_of.get(e.key) not in exclude]
        positions = st.get('positions') or {}
        if mode == 'replay':
            if any(name not in positions for name in order):
                return None  # missing positions: no invented distances
            if relation_grid is None or not relations:
                return None  # missing relations: no invented f0
        rows = []
        for name in order:
            if name == actor or name in exclude \
                    or resolve(key_of[name]) is None:
                continue
            dist = 0
            if actor in positions and name in positions:
                ax, ay = positions[actor]
                bx, by = positions[name]
                dist = math.isqrt((bx - ax) ** 2 + (by - ay) ** 2)
            f0 = 0
            if relation_grid is not None and relations:
                f0 = relation_grid(relations.get(actor, 0),
                                   relations.get(name, 0))
            rows.append(HateEntry(key_of[name], f2=dist, f0=f0))
        return rows

    # exclude: candidates the resolver proved unroutable this turn (the
    # native retry consumes its candidate list); cleared per AI turn.
    spec = {'build': build, 'resolve': resolve, 'mode': mode,
            'refuse_missing': mode == 'replay',
            'context': context or TargetContext(), 'exclude': exclude}
    sk.setdefault('targeting', {})[actor] = spec
    return spec


def _ai_turn(sk, actor, target) -> list:
    """One AI participant's turn through the resolver-shaped decision.

The synchronous consumer drains the resumable run; the Tk viewer
advances the SAME run one item per movement tick.
    """
    return _drain_events(_ai_turn_steps(sk, actor, target))


def _ai_turn_steps(sk, actor, target, clock=None):
    """One AI participant's turn through the resolver-shaped decision.

    begin_turn restores the actor's turn AP. The turn is a decision
    loop, not one call: in the live-fields session one Ilon turn ran
    10 COMMITs and TWO executions (CALL_CALC at 1416 and 2295 ms,
    both mask 256 on the hero) with AP 40 at the first commit and 25
    afterwards - an executed attack debits AP through the executor
    (FUN_140265b4) and the next decision is re-admitted only while AP
    covers the cost (FUN_1400a014). The resolver's AP gate zeroes AP
    and ends the turn when the cost is not covered
    (resolver_weapon_tail / tick_override end_turn branches).

    The continue-or-end decision is computed from the modelled AP and
    cost, never a fixed action count. With an unmodelled cost (no
    entry in weapon_cost, the default for AI actors) the port issues
    one action and leaves AP untouched: an unknown cost is not an
    AP-fail (the L1_3 windows never established combat, so no
    no-debit observation may zero the pool either).

    With a route world installed (sk['route_world']) the ordinary weapon
    decision runs through the FUN_14019b84 tail before the attack:
    _resolver_decision requests the path (FUN_14021754) and returns
    execute / move-only / end-turn / no-route / undecided. A proven
    no-route retries the picker's remaining candidates (native limit
    three) before the turn ends; missing map or path-length data never
    zeroes AP.
    

    Resumable items: ('event', e) for the log and ('step', s)
    for one executed approach tick (real float, cell and AP).
    """
    st = sk['state']
    begin_turn(st, actor)
    pools = st.get('pools') or {}
    walker = (sk.get('npc_movement') or {}).get(actor)
    if walker is not None and actor in pools:
        # 140182c0 turn start: the carried remainder is zeroed once (even
        # a turn that never moves) and AP comes from the restored pool.
        walker.begin_turn(pools[actor][1])
    if target is None:
        # No pickable target: the native runs the approach/interaction
        # branches (FUN_1401a324/5/6) instead of the resolver; no attack.
        return []
    spec = (sk.get('targeting') or {}).get(actor)
    if spec is not None:
        spec.setdefault('exclude', set()).clear()
    cost = (st.get('weapon_cost') or {}).get(actor)
    if cost is not None and cost < 1:
        cost = None  # a zero cost never ends the turn: treat as unknown
    while not battle_over(st):
        if not attack_pair_supported(actor, target):
            # No model for this pair (self, or no measured/inferred
            # entry): refuse explicitly before any AP, ammo or draw.
            yield ('event', _refused_pair_event(sk, actor, target))
            break
        decision = _resolver_decision(sk, actor, target)
        if decision is not None:
            yield ('event', decision)
            outcome = decision['outcome']
            if outcome == 'no-route':
                retry = _retry_candidate(sk, actor, target)
                if retry is not None:
                    target = retry
                    continue
                pools[actor][1] = 0  # native: no path anywhere -> end
                break
            if outcome == 'end-turn':
                pools[actor][1] = 0
                break
            if outcome == 'undecided':
                # Connected resolver with a missing input: no attack, no
                # debit, no repeat - and no native end turn either.
                break
            if outcome == 'move-only' or (
                    outcome == 'execute' and decision.get('approach')):
                if _approach_config(sk, actor) is None:
                    # No NPC movement executor: the turn stops at the
                    # decision and the forecast is never debited.
                    break
                # Native 1401d598 -> 1401d50c: out of range it walks toward
                # the target cell instead of striking. Execute the bounded
                # approach, then re-decide in the SAME turn (no second
                # begin_turn) from the changed position/AP.
                last = None
                for kind, payload in _npc_approach_steps(sk, actor, target,
                                                         clock=clock):
                    if kind == 'event':
                        last = payload
                    yield (kind, payload)
                if not last.get('progress'):
                    break  # no tick published: never repeat the decision
                if last.get('stopped') == 'tick-limit':
                    break  # the bound ends the turn; never re-run it
                if pools[actor][1] <= 0:
                    break  # AP exhausted: the turn ends here
                if spec is not None:
                    # The picker runs again: this is a NEW selection, not a
                    # recompute of the old target (a vanished target or a
                    # changed winner is honoured; retry exclusions stay).
                    fresh, _ = _ai_target(sk, actor, None)
                    if fresh is None or fresh in (spec.get('exclude') or ()):
                        break
                    target = fresh
                continue
            # In-range admitted attack: step_attack performs it below and
            # its own events record the hit, the miss or the refusal. The
            # resolver event above claims no execution.
        out = step_attack(st, actor, target, sk['rng'], sk['arm_rng'],
                          sk['round'])
        for ev in out:
            yield ('event', ev)
        # ONE step_attack is over: an explicit boundary lets a stepped
        # consumer show the whole packet without pulling the generator
        # ahead (the next item would run the next decision, target pick
        # or draw). Not a journal event - nothing is appended to `out`.
        yield ('packet_end', None)
        if not out:
            break
        if out[0].get('refused') == 'no-ap':
            pools[actor][1] = 0  # resolver AP gate: end turn
            break
        if out[0].get('refused'):
            break  # other refusal: no move model, turn stops
        if actor not in pools or cost is None:
            break  # no AP model: one action, AP untouched
        if (sk.get('targeting') or {}).get(actor) is None:
            continue  # role default: repeat on the same target (old model)
        # The native picker runs on every tick: after an executed action
        # the next decision reads the live list again (a dead target is
        # dropped by resolve, a different candidate may be chosen).
        target, _ = _ai_target(sk, actor, None)
        # the loop re-checks pair support and AP for the new target
    walker = (sk.get('npc_movement') or {}).get(actor)
    if walker is not None and actor in pools:
        # Turn boundary: the pool is the source of truth, and a pending
        # route is dropped with the handoff (never a walker left moving
        # after control returns).
        walker.ap = pools[actor][1]
        if walker.moving:
            walker.stop('turn-end')


def _actor_view(world, positions, actor):
    """Isolated view for the moving actor over the captured snapshot.

    Participants present in positions are relocated to their current
    cells under their registry keys (never duplicated); every other
    registered occupant keeps its captured cell. Only the moving actor's
    own footprint is ignored. Without an occupancy snapshot the world is
    returned unchanged; a footprint conflict raises from the view.
    """
    if not (world.frozen_occupancy_enabled
            or world.native_occupancy_enabled):
        return world
    actors = {_REPLAY_KEYS[name]: tuple(cell)
              for name, cell in positions.items()
              if name in _REPLAY_KEYS}
    key = _REPLAY_KEYS.get(actor)
    if key is None or key not in actors:
        return world
    return world.isolated_view(actors, key)


def _approach_config(sk, actor):
    """The approach executor config for ONE participant, or None.

    ``sk['npc_approach']`` is either one explicit shared test profile
    (``{'profile_xy_step': (x, y), 'walk_tick_ms': ms, ...}``, the
    original form) or a per-participant map ``{actor: profile}``. A
    participant without a complete entry has no executor: the turn
    stops at the decision. No profile is substituted from another
    actor, and an optional ``source`` string is carried into the
    approach event so a measured scene profile is declared by its
    source.
    """
    raw = sk.get('npc_approach')
    if not isinstance(raw, dict) or not raw:
        return None
    if 'profile_xy_step' in raw or 'walk_tick_ms' in raw:
        config = raw
    else:
        config = raw.get(actor)
    if not isinstance(config, dict):
        return None
    if config.get('profile_xy_step') is None or config.get('walk_tick_ms') is None:
        return None
    return config


def _npc_approach(sk, actor, target) -> list:
    """One bounded NPC approach by ticks on the isolated actor view.

    Plans toward the target cell (the native request destination,
    destination occupant admitted) and walks the route with the
    participant walker: the confirmed segment/step math, the actor's own
    explicit test profile and tick, its AP and carried accumulator. The
    walk stops at weapon range (the native re-decides per tick), AP
    exhaustion, route completion or the tick bound. The bound counts
    ticks of THIS command (not advance calls, not the executor's
    lifetime steps); reaching it is reported as stopped='tick-limit' and
    the caller ends the turn instead of re-running the same decision.
    The clock continues from the walker's last tick (monotonic); the
    remainder is zeroed only at the participant turn start. The position
    update is the executed tick result, never the forecast or the
    destination; 'ticks' counts this command while 'total_steps' counts
    the executor.
    
    """
    return [payload for kind, payload in _npc_approach_steps(sk, actor, target)
            if kind == 'event']


def _approach_in_range(cell, target_cell, weapon_range):
    """The approach's range stop: the native re-decides per tick."""
    return weapon_range is not None and resolver_range_distance(
        target_cell[0] - cell[0], target_cell[1] - cell[1]) <= weapon_range


def _approach_placement(sk, actor, route, walker, now, target_cell,
                        weapon_range, limit):
    """The stop of the planned approach and its mandatory placement.

    Runs the exact walk on an ISOLATED deep copy of the walker (same
    route, clock phase, tick bound and range stop) and checks the ONE
    placement rule at the stop with the actor at its candidate cell and
    every other participant at its actual cell - the hero from the
    executor, never a stale saved cell. Returns None when the stop is
    placeable (the walk runs unchanged) or a plan whose 'prefix' is the
    step count of the longest placeable prefix of the same trajectory
    that ends on a cell other than the start (0: no such prefix, the
    approach must refuse before moving). Never writes the walker, the
    pools, the positions or the world.
    """
    movement = sk.get('movement')
    world = (movement.route_world if movement is not None
             else sk.get('route_world'))
    if world is None or not (getattr(world, 'frozen_occupancy_enabled', False)
                             or getattr(world, 'native_occupancy_enabled',
                                        False)):
        return None
    positions = sk['state'].get('positions') or {}
    if actor not in positions or actor not in _REPLAY_KEYS:
        return None
    from replay.ground_movement import validate_arrangement
    base = {_REPLAY_KEYS[name]: tuple(cell)
            for name, cell in positions.items()
            if name in _REPLAY_KEYS and cell is not None}
    if movement is not None:
        base[_REPLAY_KEYS['hero']] = tuple(movement.current_cell)
    key = _REPLAY_KEYS[actor]
    probe = copy.deepcopy(walker)
    if not probe.command(route, now):
        return None
    clock = now
    cells = []
    while probe.moving and probe.command_steps < limit:
        clock += probe.tick_ms + 1
        probe.advance(clock)
        cells.append(tuple(probe.cell))
        if not probe.moving:
            break
        if _approach_in_range(probe.cell, target_cell, weapon_range):
            probe.stop('in-range')
            break
    if probe.moving:
        probe.stop('tick-limit')
    planned_stop = tuple(probe.cell)

    def problem(cell):
        bound = dict(base)
        bound[key] = cell
        return validate_arrangement(world, bound)[2]

    def actor_problem(cell):
        # Only the moving actor's own placement is this walk's to fix: a
        # refusal reported for another participant is independent of the
        # candidate cell and stays the sync's business at finish.
        found = problem(cell)
        return None if found is None or found['participant'] != key else found

    stop_problem = actor_problem(planned_stop)
    if stop_problem is None:
        return None
    start = tuple(walker.cell)
    prefix = 0
    for index, cell in enumerate(cells):
        if cell == start:
            continue
        if actor_problem(cell) is None:
            prefix = index + 1
    return {'prefix': prefix, 'planned_stop': planned_stop,
            'problem': stop_problem,
            'reason': 'the approach stop %s cannot be placed: %s'
                      % (planned_stop, stop_problem['reason'])}


def _npc_approach_steps(sk, actor, target, clock=None):
    """The bounded approach as resumable items.

    Yields ('step', s) after every executed walker advance
    (real float position, cell, AP and accumulator from the
    walker itself) and finally one ('event', summary) with
    the same fields the synchronous approach always returned.

    ``clock`` is the caller's monotonic millisecond source for a
    stepped consumer. The walker keeps its OWN local phase: each
    approach takes its relative zero at the start and feeds the walker
    ``phase + elapsed``, never the desktop uptime, so a paused clock
    executes nothing, a repeated refresh changes nothing and intervals
    accumulate without drift (strict ``now - last_tick > tick_ms``).
    Between due instants it yields ('wait', w) and suspends; the
    synchronous consumer passes no clock and keeps the immediate step
    sequence unchanged.
    """
    from replay.ground_movement import ParticipantWalker

    st = sk['state']
    config = _approach_config(sk, actor)
    positions = st.get('positions') or {}
    pools = st.get('pools') or {}
    start = tuple(positions[actor])
    target_cell = tuple(positions[target])
    weapon_range = (st.get('weapon_range') or {}).get(actor)
    event = {'round': sk['round'], 'src': actor, 'tgt': target,
             'via': 'approach', 'from': start, 'range': weapon_range,
             'profile_source': config.get('source')}
    world = _actor_view(sk['route_world'], positions, actor)
    try:
        route = world.plan_approach_bounded(start, target_cell)
    except UnsupportedRoute as exc:
        yield ('event', {**event, 'move': 'refused',
                         'refused': 'unsupported', 'detail': str(exc)})
        return
    if route is None:
        yield ('event', {**event, 'move': 'refused', 'refused': 'no-route'})
        return
    if pools[actor][1] <= 0:
        # A zero-AP actor never moves: the native AP-0 tick ends the turn.
        yield ('event', {**event, 'move': 'refused', 'refused': 'no-ap'})
        return
    walk_tick = config['walk_tick_ms']
    idle_tick = config.get('idle_tick_ms', walk_tick)
    if walk_tick <= 0 or idle_tick <= 0:
        # A non-positive interval never advances the tick clock: refuse
        # before any movement (no AP spend, no attack).
        yield ('event', {**event, 'move': 'refused', 'refused': 'tick'})
        return
    walkers = sk.setdefault('npc_movement', {})
    walker = walkers.get(actor)
    if walker is None or walker.cell != start:
        walker = ParticipantWalker.at_cell(
            _REPLAY_KEYS.get(actor, 0), start,
            profile_xy_step=config['profile_xy_step'],
            walk_tick_ms=config['walk_tick_ms'],
            idle_tick_ms=config.get('idle_tick_ms', config['walk_tick_ms']),
            ap=pools[actor][1],
            max_ap=(st.get('turn_ap') or {}).get(actor, pools[actor][1]))
        walkers[actor] = walker
    walker.ap = pools[actor][1]
    ap_before = walker.ap
    # The clock continues from the walker's last tick: a command never
    # restarts time at zero and never resets the fractional world.
    now = walker.last_tick if walker.last_tick is not None else 0
    acc_before = walker.accumulator
    limit = config.get('max_ticks', 512)
    # The mandatory placement at the approach stop is checked on an
    # isolated copy BEFORE anything is published: a stop the occupancy
    # sync would refuse must not be walked into.
    plan = _approach_placement(
        sk, actor, route, walker, now, target_cell, weapon_range, limit)
    if plan is not None and plan['prefix'] <= 0:
        yield ('event', {**event, 'move': 'refused',
                         'refused': 'placement',
                         'detail': plan['reason'],
                         'placement': plan['problem'],
                         'planned_stop': plan['planned_stop'],
                         'prefix_steps': 0})
        return
    walker.command(route, now)
    step_bound = None if plan is None else plan['prefix']
    if clock is not None:
        start = clock()
        if walker.last_tick is None:
            walker.last_tick = 0  # the walker's own local zero
        phase = walker.last_tick
    while walker.moving and walker.command_steps < limit:
        if clock is None:
            now += walker.tick_ms + 1
        else:
            target_now = phase + (clock() - start)
            now = min(target_now, walker.last_tick + walker.tick_ms + 1)
            if now - walker.last_tick <= walker.tick_ms:
                # Nothing is due yet: suspend without touching the walker.
                yield ('wait', {'actor': actor,
                                'due_in': (walker.last_tick + walker.tick_ms
                                           + 1 - target_now)})
                continue
        walker.advance(now)
        # The single source publishes the executed step: the model position
        # and AP move with the walker, before the step is handed out, so a
        # viewer body can never lag it or fall back to the cell centre.
        positions[actor] = tuple(walker.cell)
        pools[actor][1] = walker.ap
        yield ('step', {'actor': actor, 'round': sk['round'],
                        'cell': tuple(walker.cell),
                        'float': tuple(walker.float_world),
                        'ap': walker.ap,
                        'acc': walker.accumulator,
                        'steps': walker.steps,
                        'command_steps': walker.command_steps,
                        'moving': walker.moving,
                        'stopped': walker.stopped})
        if step_bound is not None and walker.command_steps >= step_bound:
            # The stop's placement is refused: the walk ends at the last
            # placeable prefix cell of the same trajectory. Only executed
            # steps were charged; the dropped route costs nothing.
            walker.stop('placement-prefix')
            break
        if not walker.moving:
            break
        if _approach_in_range(walker.cell, target_cell, weapon_range):
            walker.stop('in-range')
            break
    if walker.moving:
        # The tick bound: named, and the route is dropped with the
        # handoff so the limit is never bypassed by re-running the
        # same decision.
        walker.stop('tick-limit')
    positions[actor] = tuple(walker.cell)
    pools[actor][1] = walker.ap
    ticks = walker.command_steps
    yield ('event', {**event, 'move': 'executed' if ticks else 'stalled',
             'to': tuple(walker.cell),
             'progress': ticks > 0,
             'cell_progress': tuple(walker.cell) != start,
             'path': [list(cell) for cell in route],
             'ticks': ticks, 'total_steps': walker.steps,
             'acc_before': acc_before,
             'ap_before': ap_before,
             'ap_after': walker.ap,
             'acc_after': walker.accumulator, 'stopped': walker.stopped,
             **({} if plan is None else {
                 'planned_stop': plan['planned_stop'],
                 'placement_stop': step_bound,
                 'placement': plan['problem']})})


def _resolver_decision(sk, actor, target):
    """FUN_14019b84 weapon tail for one ordinary (no flag 0x20) AI decision.

    Returns None only when no route world is installed; that old
    scenario keeps the plain attack model unchanged. With a route world
    connected, every outcome is explicit (the event 'outcome'):
      'no-route'  - the map proves no route (native -1): retry candidates,
                    then end the turn;
      'end-turn'  - in range and unaffordable (the caller zeroes AP);
      'move-only' - out of range and unaffordable (the approach command:
                    executed only when sk['npc_approach'] installs the NPC
                    walker, otherwise the turn stops at the decision);
      'execute'   - the tail admits the price ('admitted'): the event
                    claims no execution. Only an in-range attack is
                    handed to step_attack, whose events record the hit,
                    the miss (an executed attempt) or the refusal. When
                    dist > range the admitted execution includes closing
                    the distance, and no NPC approach executor exists, so
                    the event carries 'approach' with the boundary;
      'undecided' - the connected resolver lacks an input (map, path
                    length, AP or weapon cost): no attack, no debit and
                    never an end turn - distinct from a proven no-route.
    """
    st = sk['state']
    world = sk.get('route_world')
    if world is None:
        return None
    positions = st.get('positions') or {}
    ranges = st.get('weapon_range') or {}
    ap_cost = (st.get('weapon_cost') or {}).get(actor)
    pool = (st.get('pools') or {}).get(actor)
    ap = pool[1] if pool else None
    if actor not in positions or target not in positions:
        return {'round': sk['round'], 'src': actor, 'tgt': target,
                'via': 'resolver', 'dist': None, 'range': ranges.get(actor),
                'ap': ap, 'ap_cost': ap_cost, 'path': None, 'move': None,
                'admitted': False, 'outcome': 'undecided',
                'path_state': 'positions-missing',
                'reason': 'connected resolver without positions'}
    if actor not in ranges:
        return {'round': sk['round'], 'src': actor, 'tgt': target,
                'via': 'resolver', 'dist': None, 'range': None,
                'ap': ap, 'ap_cost': ap_cost, 'path': None, 'move': None,
                'admitted': False, 'outcome': 'undecided',
                'path_state': 'range-missing',
                'reason': 'connected resolver without a weapon range'}
    from replay.ground_routes import UnsupportedRoute
    if _approach_config(sk, actor) is not None:
        # The moving actor plans on its own isolated view: its footprint is
        # ignored, every other participant's current occupancy counts.
        world = _actor_view(world, positions, actor)
    actor_cell = tuple(positions[actor])
    target_cell = tuple(positions[target])
    weapon_range = ranges[actor]

    def blocked(cell):
        try:
            if not world.known(cell):
                return None
            return not world.terrain_clear(cell)
        except UnsupportedRoute:
            return None

    def route_cost(cell):
        try:
            route = (world.plan_approach_bounded(actor_cell, cell)
                     if _approach_config(sk, actor) is not None
                     else world.plan_bounded(actor_cell, cell))
        except UnsupportedRoute:
            return None
        if route is None:
            return 'no-route'
        source = sk.get('resolver_route_cost')
        return None if source is None else source(actor_cell, route)

    path = resolver_path_forecast(actor_cell, target_cell,
                                  blocked=blocked, route_cost=route_cost)
    dist = resolver_range_distance(target_cell[0] - actor_cell[0],
                                   target_cell[1] - actor_cell[1])
    event = {'round': sk['round'], 'src': actor, 'tgt': target,
             'via': 'resolver', 'dist': dist, 'range': weapon_range,
             'ap': ap, 'ap_cost': ap_cost, 'path': None, 'move': None,
             'admitted': False}
    if path == PATH_MAP_MISSING:
        return {**event, 'outcome': 'undecided', 'path_state': 'map-missing',
                'reason': 'no captured map data for the target cell'}
    if path == PATH_COST_MISSING or (
            isinstance(path, int) and path != PATH_NO_ROUTE):
        if isinstance(path, int):
            event['path'] = path
        if dist <= weapon_range:
            # In range the move addition is zero, so the length is not
            # needed: only affordability of the weapon cost decides.
            if ap is None or ap_cost is None:
                return {**event, 'outcome': 'undecided',
                        'path_state': 'in-range',
                        'reason': 'AP or weapon cost missing'}
            if ap_cost <= ap:
                # Admission only: step_attack decides hit, miss or refusal.
                return {**event, 'outcome': 'execute', 'admitted': True,
                        'path_state': 'in-range'}
            return {**event, 'outcome': 'end-turn', 'path_state': 'in-range',
                    'reason': 'in range, unaffordable'}
        if ap is not None and ap_cost is not None and ap_cost > ap:
            # move >= 0 always, so ap_cost + move > ap: the native moves.
            return {**event, 'outcome': 'move-only',
                    'path_state': 'forecast' if isinstance(path, int)
                    else 'cost-missing',
                    'boundary': 'no-npc-approach-executor',
                    'reason': 'proven without the length: weapon cost exceeds AP'}
        if not isinstance(path, int):
            return {**event, 'outcome': 'undecided', 'path_state': 'cost-missing',
                    'reason': 'out of range: the native path length is not recovered'}
        if ap is None or ap_cost is None:
            return {**event, 'outcome': 'undecided', 'path_state': 'forecast',
                    'reason': 'AP or weapon cost missing'}
    if path == PATH_NO_ROUTE:
        return {**event, 'outcome': 'no-route', 'path_state': 'no-route'}
    event['move'] = resolver_move_cost(weapon_range, dist, path)
    tail = resolver_weapon_tail(ap=ap, ap_cost=ap_cost,
                                weapon_range=weapon_range, dist=dist,
                                path_cost=path, path_found=True)
    if tail['action'] == 'move_only':
        return {**event, 'outcome': 'move-only', 'path_state': 'forecast',
                'boundary': 'no-npc-approach-executor'}
    # The tail admits execute. With dist > range the native execution
    # includes closing the distance, which the port cannot perform.
    return {**event, 'outcome': 'execute', 'admitted': True,
            'path_state': 'forecast', 'approach': True,
            'boundary': 'no-npc-approach-executor',
            'reason': 'admitted total price, but dist > range: closing the '
                      'distance is part of the native execution'}


def _retry_candidate(sk, actor, failed):
    """Next picker candidate after a proven no-route, or None.

    The native retries its candidate list at most three times
    (14019f33 cmp esi,3) before ending the turn; the picker's rows are
    the port's bounded source and the failed target is excluded for
    the rest of the turn (install_targeting 'exclude')."""
    spec = (sk.get('targeting') or {}).get(actor)
    if spec is None:
        return None
    exclude = spec.setdefault('exclude', set())
    if len(exclude) >= 3:
        return None
    exclude.add(failed)
    target, _ = _ai_target(sk, actor, None)
    if target in exclude:
        # a source that ignores the exclusion (e.g. a fixed hate list)
        # must not retry the same proven-unroutable target
        return None
    return target


def attack_pair_supported(src, tgt) -> bool:
    """Whether step_attack has a grounded model for this pair.

    Supported are the pairs with an entry in PAIR_P (measured or
    explicitly inferred) - Ilon->hero included, which also runs the
    frozen 0x100 chain when the armed mask is ranged. Self-targeting
    and every other pair have no model: no probability or damage is
    invented for them.
    """
    return src != tgt and (src, tgt) in PAIR_P


def _refused_pair_event(sk, actor, target) -> dict:
    """Admission refusal for a pair the model does not support.

    Emitted instead of step_attack, so no AP, ammo or RNG is spent.
    """
    return {'round': sk['round'], 'src': actor, 'tgt': target,
            'via': 'targeting', 'hit': False, 'dmg': 0, 'crit': False,
            'arm': None,
            'refused': 'self-target' if target == actor
            else 'unsupported-pair',
            'life': dict(sk['state']['life'])}


# Verified AI-turn inputs for one exact save state, keyed by the save
# file's sha256. Each entry is a measured trace, never a default for
# any other Ilon: a state without a key keeps the limited model.
AI_TURN_PROFILES = {
    '52ab4d398e9826a368e36b9e652d3e32429f55598ff2a4a31e0d6bdcd2f5ca6b': {
        'actors': {'ilon': {'turn_ap': 40, 'weapon_cost': 15}},
        'trace': 'runs/mask-source-live/live-fields',
        'verified': ('one Ilon turn after one Space: 10 COMMITs, '
                     '2 CALL_CALC both mask 256 on the hero, AP read 40 '
                     'at the first commit and 25 in every commit after '
                     'the first execution; the hero died on the second'),
        'unproven': ('per-mask cost; the AP after the second execution '
                     '(the window ended at the hero death)'),
    },
}


def ai_turn_profile(save_sha256):
    """Verified Ilon-turn inputs for this exact save state, else None.

    None keeps the limited model (one action, AP untouched): the
    profile is a measured state, not a global AP/cost for "an Ilon"."""
    return AI_TURN_PROFILES.get((save_sha256 or '').lower())


def skirmish_move_begin(sk, target, now_ms, movement=None,
                        record=False, defer_turn=False) -> dict:
    """Start one hero ground command; the caller advances it.

    Same gates, executor binding and route planning as the synchronous
    skirmish_move (which is now begin + a fixed 16 ms clock loop + one
    finish, so both paths share this logic). A refusal returns an
    already-finished command carrying its events; a started command
    carries the ONE shared executor, the combat state bound to the
    skirmish pool and the starting cursor.

    Turn ownership is gated HERE (the executor has no owner notion).
    movement= lets an existing consumer (the Tk viewer) share its own
    executor, so the picture and the battle read one position.
    defer_turn= leaves an AP-exhausting handover to the caller as one
    stepped run instead of draining it inside the last walk tick.
    """
    from ground_movement import CombatMoveState, GroundMovement
    st = sk['state']
    if not st['alive'].get('hero'):
        return {'finished': True,
                'events': [{'move': 'refused', 'refused': 'hero-down'}]}
    if battle_over(st):
        return {'finished': True,
                'events': [{'move': 'refused', 'refused': 'battle-over'}]}
    if sk.get('current') != 'hero':
        return {'finished': True,
                'events': [{'move': 'refused', 'refused': 'not-hero-turn'}]}
    if st['pools']['hero'][1] <= 0:
        # No AP: no movement tick and no second turn handover. The hero
        # may still pass the turn explicitly (skirmish_end_turn).
        return {'finished': True,
                'events': [{'move': 'refused', 'refused': 'no-ap'}]}
    mv = movement if movement is not None else sk.get('movement')
    if mv is None:
        mv = GroundMovement()
    sk['movement'] = mv
    combat = mv.combat
    if combat is None:
        combat = CombatMoveState(
            ap=st['pools']['hero'][1],
            max_ap=st['turn_ap'].get('hero', st['pools']['hero'][1]))
        mv.combat = combat
    else:
        combat.ap = st['pools']['hero'][1]
        combat.max_ap = st['turn_ap'].get('hero', combat.max_ap)
        combat.turn_active = True
        combat.stopped = None
    # One position: the executor is the single source. An explicitly bound
    # skirmish cell must agree with it - a mismatch refuses without any
    # state change instead of silently substituting the executor's cell.
    positions = st.setdefault('positions', {})
    hero_cell = positions.get('hero')
    if hero_cell is not None and tuple(hero_cell) != tuple(mv.current_cell):
        return {'finished': True,
                'events': [{'move': 'refused', 'refused': 'position-mismatch',
                            'detail': 'skirmish hero cell %s differs from '
                                      'executor cell %s' % (
                                          tuple(hero_cell),
                                          tuple(mv.current_cell))}]}
    if not mv.command_cell(target, now_ms):
        return {'finished': True,
                'events': [{'move': 'refused', 'refused': 'route',
                            'detail': mv.route_error}]}
    positions['hero'] = tuple(mv.current_cell)
    return {'finished': False, 'events': [], 'mv': mv, 'combat': combat,
            'record': record, 'defer_turn': bool(defer_turn), 'steps': [],
            'ticks': 0, 'walk_ticks': 0, 'start_ticks': mv.processed_ticks,
            'start_steps': mv.published_steps}


def skirmish_move_advance(sk, command, now_ms) -> list:
    """Advance a started command once with the caller's clock.

    Exactly one executor advance per call (the single path), then the
    intermediate state is published on this same step: the skirmish cell,
    the AP pool mirror and the saved cast. When the executor has no work
    left the command finishes exactly once and its events are returned;
    while it runs the step event is returned instead.
    """
    if command.get('finished') or command.get('cancelled'):
        return []
    mv = command['mv']
    if not mv.moving and not mv.turning:
        return skirmish_move_finish(sk, command)
    mv.advance(now_ms)
    # The step count is the executor's own processed ticks: a large clock
    # jump may process several ticks, a turn tick counts too, and the
    # presentation phase reads exactly this number.
    command['ticks'] = mv.processed_ticks - command['start_ticks']
    # Walking steps published so far, separate from ALL processed ticks:
    # the phase counter never counts turn ticks or the turning-clear tick.
    command['walk_ticks'] = mv.published_steps - command['start_steps']
    st = sk['state']
    combat = command['combat']
    st.setdefault('positions', {})['hero'] = tuple(mv.current_cell)
    st['pools']['hero'][1] = combat.ap
    step = {'move': 'step', 'cell': tuple(mv.current_cell),
            'float': tuple(mv.controlled.float_world),
            'heading': mv.heading, 'ap': combat.ap,
            'acc': combat.accumulator, 'ticks': command['ticks'],
            'walk_ticks': command['walk_ticks'],
            'moving': mv.moving, 'turning': mv.turning}
    if command.get('record'):
        command['steps'].append(step)
    if not mv.moving and not mv.turning:
        return skirmish_move_finish(sk, command)
    return [step]


def skirmish_move_finish(sk, command) -> list:
    """Publish the final cell/AP and, unless deferred, the turn cycle.

    The executed event is always returned. With ``command['defer_turn']``
    (the viewer's stepped NPC turn) a handover is not drained here: the
    command is marked ``handover`` and the caller runs the same turn
    cycle as ONE stepped run - exactly the End turn mechanism - so every
    executed NPC step is drawn instead of executed inside the last walk
    tick. The synchronous path keeps draining the cycle here.
    """
    if command.get('finished'):
        return []
    command['finished'] = True
    mv = command['mv']
    combat = command['combat']
    st = sk['state']
    st.setdefault('positions', {})['hero'] = tuple(mv.current_cell)
    st['pools']['hero'][1] = combat.ap
    events = [{'move': 'executed', 'cell': tuple(mv.current_cell),
               'ap_after': combat.ap, 'acc_after': combat.accumulator,
               'stopped': combat.stopped}]
    handover = not combat.turn_active and not battle_over(st)
    if command.get('defer_turn') and handover:
        # Published movement only: the caller's single stepped run owns
        # the next turn (round, NPC stages, hero refill), executed once.
        command['handover'] = True
        command['final'] = events
        return events
    if handover:
        events += _cycle_turns(sk)
    if battle_over(st):
        combat.turn_active = False
    command['final'] = events
    return events


def skirmish_move(sk, target, now_ms, movement=None) -> list:
    """PUBLIC combat move: one hero ground command in the current turn.

    The synchronous reference path: skirmish_move_begin, the fixed 16 ms
    clock loop (bounded to 120 s of simulated time) and one finish. The
    returned events are the final executed event (plus a turn handover),
    exactly as before the split; the stepped path (the Tk viewer's
    --training-walk) advances the same command with the real clock.
    """
    command = skirmish_move_begin(sk, target, now_ms, movement)
    if command.get('finished'):
        return command['events']
    cursor = now_ms
    for _ in range(120000 // 16):
        if command.get('finished'):
            break
        cursor += 16
        skirmish_move_advance(sk, command, cursor)
    if command.get('finished'):
        return command['final']
    return skirmish_move_finish(sk, command)


def simulate_battle(seed: int, max_rounds: int = 60,
                    hero_ammo: tuple[tuple[int, int], ...] = ((919, 50),
                                                              (920, 50)),
                    zem_ammo: tuple[tuple[int, int], ...] = ((924, 50),),
                    hero_spell: str | None = None,
                    hero_pools: tuple[int, int] = (50, 38),
                    ) -> dict:
    """Run the scripted battle; returns the full event log + outcome.

    Hero fires arrows from explicit (uid, count) stacks in order
    (slot1: 919x50 + 920x50); Zemfira fires bolts (slot1: 924x50).
    Stacks are spent in the order given; pass worn stacks first via
    worn_first_ammo. At zero the shot is skipped ([INFERENCE] no-ammo
    behavior; native refusal unobserved).

    hero_spell (opt-in, default None = frozen demo unchanged): magic
    entry name the hero casts at Ilon each hero turn via the contained
    resolve_cast join (replay/magic_entries), slot1-Cergx-like sheet
    (intel 11, skill17 1, school skill 1, pools hero_pools EP/AP,
    deterministic amount_draw=0). Unaffordable casts fall back to
    the arrow path. Effect rows append to the target's records and
    tick at round end (tick_timed_durations + tick_poison, elapsed
    1/round convention). Pools start at hero_pools; damage lands
    through the resolver's own target_life accounting.
    """
    rng = random.Random(seed)
    # Native arming RNG (FUN_140061e4) is its own stream; keep it
    # separate from the strike draws so arming provenance does not
    # perturb the frozen chain's draw sequence.
    arm_rng = random.Random(seed ^ 0xA11CE)
    state = new_battle_state(
        hero_ammo=hero_ammo, zem_ammo=zem_ammo, hero_pools=hero_pools,
        hero_spell=hero_spell)
    life, alive, ammo = state['life'], state['alive'], state['ammo']
    records, pools = state['records'], state['pools']
    spell_entry = state['spell_entry']
    events = []
    outcome = 'undecided'
    for rnd in range(1, max_rounds + 1):
        for src, tgt in ORDER:
            if not alive[src] or not alive[tgt]:
                continue
            # Turn-start AP recompute (FUN_140182c0) for modeled
            # actors (hero only by default); EP persists.
            begin_turn(state, src)
            if src == 'hero' and spell_entry is not None:
                events.extend(step_attack(state, src, tgt, rng, arm_rng,
                                          rnd))
                if not alive['ilon']:
                    outcome = 'victory'
                    break
                if not alive['hero'] and not alive['zem']:
                    outcome = 'defeat'
                    break
                continue
            events.extend(step_attack(state, src, tgt, rng, arm_rng, rnd))
            if not alive['ilon']:
                outcome = 'victory'
                break
            if not alive['hero'] and not alive['zem']:
                outcome = 'defeat'
                break
        if outcome == 'undecided' and spell_entry is not None:
            # Round-end effect ticks (elapsed 1/round convention):
            # duration expiry first, then poison pool damage.
            from replay.effect_rows import tick_poison, tick_timed_durations
            for name in ('hero', 'zem', 'ilon'):
                if not alive[name] or not records[name]:
                    continue
                records[name] = tick_timed_durations(records[name], 1)
                records[name], tick_dmg = tick_poison(records[name], 1,
                                                      False)
                if tick_dmg:
                    life[name] -= tick_dmg
                    events.append({'round': rnd, 'src': name, 'tgt': name,
                                   'via': 'tick', 'hit': False,
                                   'dmg': tick_dmg, 'crit': False,
                                   'arm': None, 'life': dict(life)})
                if life[name] <= 0:
                    alive[name] = False
                    life[name] = 0
                    events.append({'round': rnd, 'death': name})
            if not alive['ilon']:
                outcome = 'victory'
            elif not alive['hero'] and not alive['zem']:
                outcome = 'defeat'
        if outcome != 'undecided':
            break
    result = {'outcome': outcome, 'rounds': rnd, 'life': life,
              'events': events,
              'ammo_left': {src: tuple((uid, left) for uid, left in stacks)
                            for src, stacks in ammo.items()}}
    if spell_entry is not None:
        result['pools'] = {'hero': tuple(pools['hero'])}
        result['records'] = {name: list(recs)
                             for name, recs in records.items()}
    return result


def presentation_events(result: dict) -> list[dict]:
    """Map a simulate_battle result to viewer presentation events.

    Model-layer event surface for EntityPresentation.update(action=...)
    (ss_attack/suffer/die sheets) + anim_sfx playback: a hit emits
    attacker 'ss_attack' then target 'suffer' (carrying the crit flag;
    crit->hitsN sheet selection is the viewer's binding, not guessed
    here); a killing hit emits target 'die' instead of 'suffer'; a
    miss or refused shot emits nothing. Pure/deterministic: no pak or
    Tk dependency, so headless tests pin the mapping exactly.
    """
    events = []
    for ev in result['events']:
        if 'death' in ev:
            continue  # folded into the killing hit below
        if not ev.get('hit'):
            continue
        events.append({'actor': ev['src'], 'action': 'ss_attack',
                       'round': ev['round']})
        died = ev['life'][ev['tgt']] <= 0
        events.append({'actor': ev['tgt'],
                       'action': 'die' if died else 'suffer',
                       'crit': bool(ev.get('crit')),
                       'round': ev['round']})
    return events


_SFX_ANIM = {'ss_attack': 'attack', 'suffer': 'suffer', 'die': 'die'}


def combat_sfx_keys(sounds_pak, result: dict, res_by_fighter: dict) -> list:
    """Resolve presentation events to packaged sfx keys (fail-soft []).

    res_by_fighter maps sim fighter keys to persons\\ res dirs; fighters
    without a dir (zem/ilon have none in sounds.pak) resolve to [] —
    silence, never a guessed fuzzy pick (same discipline as
    sound_map.vo_for_sef_resource). 'ss_attack' presentation action maps
    to the 'attack' sfx anim prefix.
    """
    from replay.sound_map import anim_sfx
    resolved = []
    for ev in presentation_events(result):
        res = res_by_fighter.get(ev['actor'])
        keys = anim_sfx(sounds_pak, res, _SFX_ANIM[ev['action']]) if res else []
        resolved.append({**ev, 'sfx': keys})
    return resolved
