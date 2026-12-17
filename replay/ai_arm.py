"""Enemy-AI attack arming model (Server.dll resolver FUN_14019b84).

Corrected static model (evidence/enemy-ai-arming-closed-20261214.json):

1. INITIAL SELECTION: the resolver picks a weapon mask uniformly at
   random from the actor's mask list at actor+0x67c (count at +0x68c)
   via FUN_140061e4(0, count-1) and stores it at actor+0xf54
   (0x14019d24 / 0x1401a0ec). List entries are attack masks
   (0x40 melee / 0x80 special / 0x100 ranged).
2. OVERRIDE-OR-KEEP: FUN_1401d598 then either keeps the picked mask
   (FUN_1402b228 gate == 0, or selector FUN_1402b518 result > 2) or
   overwrites +0xf54: selector 0 -> 0x100, 1 -> 0x40, 2 -> 0x80.
3. CAST branch is separate: +0xf54 = 0x200 directly (0x14019c12).
   Gate: spell count (+0xec8) > 0, not silenced (FUN_14016b94:
   any effect record == 0x49 at actor+0x110c stride 0x14), and the
   cooldown roll FUN_14006288(+0x6b8) passes (Bernoulli(p) over CRT
   rand()/32767, clamped: p<=0 never, p>1 always; constants at
   .data 0x1408d7c4/c8/cc = 1/32767, 1.0, 0.0). Spell picker
   FUN_1401a878: unaffordable spells (cost1 > +0x1500 or cost2 >
   +0x1504, costs via FUN_14009768/FUN_14009918) and AoE-danger
   spells (ally within range band, range +0x114 [+5 if flags+0x10c
   &8]) are excluded; uniform RNG pick over survivors
   (FUN_140061e4: lo + ROUND((hi-lo+0.99999)*rand()/32767)).
   Debit inline in resolver: +0x1500 -= cost1, +0x1504 -= cost2
   (clamped at 0). The AoE-danger scan (world actor enumeration +
   FUN_14016998 matrix gate + octile-to-target range test) is ported
   as spell_dangerous(); resolve_enemy_cast computes it from an
   explicit ``world`` input when supplied, else falls back to the
   per-spell aoe_danger boolean.
   FUN_1402b228 (d598 keep gate (a)) = actor key present in the
   world table (records +0x1cf4 / bitmap +0x1cf8 / count +0x1cfc);
   absent -> keep RNG mask. Selector FUN_1402b518 returns record
   field +0x264 (0 when absent). Which keep sub-branch a given
   actor takes remains live-only (table is runtime-built).
4. FLEE action FUN_1401d690 (resolver weapon-branch 0.8-roll fail
   exit): same +0x5f4 gate as d598, ring clear FUN_1401f8ec(+0x2788),
   FUN_1401bb70 move-away toward target fields (+0x18/+0x1c),
   mask +0xf54 = 0x20 (MASK_FLEE), lookup FUN_14054ff0, ring
   enqueue FUN_1401f854(+0x2788,1,code,0,0), queue +0x2990=0,
   target key +0x2660.
5. Tick override mode (+0x6d0==1, FUN_14019acc): AP>3 required;
   destination = first hate-list actor position via FUN_1401ae8c
   (entry priority field <2, live ally-shaped actor, else (0,0));
   move bracketed by FUN_14020c08/FUN_14020c64, gated by
   FUN_1400ff28(world,&dest,400), enqueued via FUN_1401d4b4;
   AP<=3 zeroes +0x1504 (end turn).

Live trace runs/mask-source-live/live-short: every +0xf54 write on
Ilon came from the RNG store 0x14019d24, alternating 0x40/0x100, and
the consumed value before both CALL_CALCs was the RNG pick (keep
branch; sub-branch indistinguishable). Ilon's observed list values
are therefore (0x100, 0x40) and Ilon is modelled with the keep
branch (``b228_ok=False``); which keep sub-branch native Ilon takes
is unknown.
"""
from __future__ import annotations

import random
import struct

from replay.magic_cost import (IDSPEC_HEALTH_CURRENT, health_current_damage,
                               special_value, spell_ap_cost, spell_ep_cost,
                               spell_scale)
from replay.los import reach_walk
from replay.pathfind import find_path
from replay.weapon_code import weapon_code as _weapon_code_lookup

MASK_MELEE = 0x40
MASK_SPECIAL = 0x80
MASK_RANGED = 0x100
MASK_CAST = 0x200
MASK_FLEE = 0x20

# Live-short observed Ilon +0xf54 writes: 0x40 and 0x100 only.
ILON_WEAPON_MASKS = (MASK_RANGED, MASK_MELEE)


def weapon_masks_from_flags(flags: int, capacity: int) -> list:
    """FUN_14018648 mask-list build over actor+0x67c.

    Appends MASK_MELEE (0x40), then MASK_RANGED (0x100), then
    MASK_SPECIAL (0x80) for each set bit in +0x678 while the count
    (+0x68c) is below capacity (+0x690). Note the native append
    order is melee-first; ILON_WEAPON_MASKS keeps its live-trace
    order (ranged, melee) — seeded combat_sim picks are model-
    internal and unchanged by this builder.
    """
    masks = []
    for bit in (MASK_MELEE, MASK_RANGED, MASK_SPECIAL):
        if flags & bit and len(masks) < capacity:
            masks.append(bit)
    return masks


def weapon_flags_word(*, record_type=None, record_flags8=0,
                      has_melee=False, has_special=False,
                      has_ranged=False, type345_kind=None,
                      world_present=True, type6_skill8_ok=False):
    """FUN_140557d0 attack-flags derivation (actor+0x678).

    No weapon record (``record_type is None``): 0x40. Types
    0/1/2/7/0x1c: 0x20 from record+8 & 0x10, 0x40/0x80/0x100 from
    the record's nonzero damage-field pairs (melee +0x7c/+0x80,
    special +0x8c/+0x90, ranged +0x84/+0x88 — caller booleans).
    Types 3/4/5: 0x20 when the actor is absent from the world
    table or the resolved effect record kind equals 10/9/8
    respectively (``type345_kind``); mask bits stay clear.
    Type 6: 0x20 when the slot+0x30 getter and skill 8 are
    positive (``type6_skill8_ok``), mask bits as the main case.
    Other types: 0. Called by the mask builder FUN_14018648 via
    manager vtable slot+0x50 before the list is built.
    """
    if record_type is None:
        return MASK_MELEE
    if record_type in (0, 1, 2, 7, 0x1C):
        flags = 0x20 if record_flags8 & 0x10 else 0
        if has_melee:
            flags |= MASK_MELEE
        if has_special:
            flags |= MASK_SPECIAL
        if has_ranged:
            flags |= MASK_RANGED
        return flags
    if record_type in (3, 4, 5):
        want = {3: 10, 4: 9, 5: 8}[record_type]
        return 0x20 if not world_present or type345_kind == want else 0
    if record_type == 6:
        flags = 0x20 if type6_skill8_ok else 0
        if has_melee:
            flags |= MASK_MELEE
        if has_special:
            flags |= MASK_SPECIAL
        if has_ranged:
            flags |= MASK_RANGED
        return flags
    return 0


def rng_weapon_pick(masks, rng: random.Random) -> tuple[int, int]:
    """Native FUN_140061e4(0, count-1) pick over actor+0x67c list.

    Returns (index, mask). ``masks`` is the actor's +0x67c list;
    an empty list is a native edge the resolver guards elsewhere
    (count==0 exits before picking on the +0x678&0x20 path), so we
    refuse instead of inventing a mask.
    """
    if not masks:
        raise ValueError('empty weapon mask list')
    index = rng.randrange(len(masks))
    return index, masks[index]


def d598_resolve(mask: int, b228_ok: bool, selector: int) -> tuple[int, bool]:
    """FUN_1401d598 override-or-keep. Returns (final_mask, overridden).

    ``b228_ok`` is FUN_1402b228(world, actor_id) != 0; ``selector``
    is FUN_1402b518 result (world-table record field +0x264).
    """
    if not b228_ok:
        return mask, False
    if selector == 0:
        return MASK_RANGED, True
    if selector == 1:
        return MASK_MELEE, True
    if selector == 2:
        return MASK_SPECIAL, True
    return mask, False


def arm_enemy_attack(masks, rng: random.Random, b228_ok: bool,
                     selector: int, weapon_record164=None,
                     weapon_selector_id=-1, weapon_getter_record=None,
                     weapon_key_present=True, mode_ok=True) -> dict:
    """Full resolver arming: RNG pick, then d598 override-or-keep.

    When ``weapon_record164`` is supplied, the FUN_14054ff0
    attack-kind code for the final mask is computed into
    ``weapon_code`` (native stores it at actor+0x6b4 for the
    kind-1 enqueue); otherwise ``weapon_code`` is None (unbound
    stage input, the pre-existing behaviour).

    ``mode_ok`` models FUN_1401d598's entry gate: actor+0x5f4 must
    equal DAT_14088dbc (runtime global) or DAT_14079108 (file
    value 5); otherwise d598 returns before the approach move,
    override and code lookup — final mask stays the pick and
    ``weapon_code`` is None even when a record is supplied.
    """
    index, picked = rng_weapon_pick(masks, rng)
    if not mode_ok:
        return {'pick_index': index, 'pick_mask': picked,
                'final_mask': picked, 'overridden': False,
                'weapon_code': None, 'mode_gate': False}
    final, overridden = d598_resolve(picked, b228_ok, selector)
    code = None
    if weapon_record164 is not None:
        code = _weapon_code_lookup(final, weapon_record164,
                                   weapon_selector_id,
                                   weapon_getter_record,
                                   weapon_key_present)
    return {'pick_index': index, 'pick_mask': picked,
            'final_mask': final, 'overridden': overridden,
            'weapon_code': code, 'mode_gate': True}


# --- Cast branch (resolver head, FUN_14019b84 cast arm) ---

SILENCE_EFFECT_ID = 0x49


def is_silenced(effect_ids) -> bool:
    """FUN_14016b94: any effect record id == 0x49 blocks casting."""
    return any(int(effect) == SILENCE_EFFECT_ID for effect in effect_ids)


def chance_roll(p: float, rng: random.Random) -> bool:
    """FUN_14006288(p): Bernoulli over rand()/32767, clamped."""
    if p <= 0.0:
        return False
    if p > 1.0:
        return True
    return rng.random() < p


def cast_gate(spell_count: int, silenced: bool, cooldown_ok: bool) -> bool:
    """Resolver cast-arm preconditions: spells known, not silenced,
    cooldown roll passed. (The +0x698 sub-branch only changes how
    the cooldown value is derived; both paths end at this gate.)
    Latch lifecycle (2026-12-15 census): set :=1 by the AI cast
    executor FUN_14019b84; cleared :=0 by turn-start reset
    FUN_140182c0 together with the AP refill (+0x1504 :=
    max(0, FUN_1400c458(...))) — only 4 module hits for +0x698.
    """
    return spell_count > 0 and not silenced and cooldown_ok


def pick_cast_spell(spells, pool_primary: int, pool_secondary: int,
                    rng: random.Random):
    """FUN_1401a878 picker core.

    ``spells`` is a sequence of (cost_primary, cost_secondary,
    aoe_danger). Unaffordable and AoE-danger spells are excluded;
    the pick is uniform over survivors (FUN_140061e4 semantics).
    Returns (index, cost_primary, cost_secondary) or None when no
    spell survives (native return -1).
    """
    candidates = [i for i, (cost1, cost2, danger) in enumerate(spells)
                  if not danger
                  and pool_primary >= cost1
                  and pool_secondary >= cost2]
    if not candidates:
        return None
    index = candidates[rng.randrange(len(candidates))]
    cost1, cost2, _danger = spells[index]
    return index, cost1, cost2


# --- AoE-danger scan (FUN_1401a878 picker danger branch) ---

_DANGER_COEF = 0.375  # _DAT_1408e600 f32 (bytes 0000c03e), file-read.


def _f32(value: float) -> float:
    return struct.unpack('<f', struct.pack('<f', value))[0]


def _round0619c(value: float) -> int:
    """FUN_1400619c rounding (same semantics as hero_card._native_round)."""
    return int(_f32(value + (0.5 if value > 0 else -0.5)))


def octile_range_distance(dx: int, dy: int,
                          coef: float = _DANGER_COEF) -> int:
    """ROUND(min(|dx|,|dy|)*coef + max(|dx|,|dy|)) (picker danger metric)."""
    lo, hi = sorted((abs(dx), abs(dy)))
    return _round0619c(_f32(_f32(lo) * coef) + _f32(hi))


def resolver_range_distance(dx: int, dy: int) -> int:
    """TRUNC(max + 0.375*min) - the FUN_14019b84 weapon-branch distance.

    Both computations in the resolver (14019ca5-14019cea and
    14019de3-14019e22) load the control word ORed with 0xC00 (round
    toward zero) before fistp, and the fcom/fxch pair leaves the
    smaller axis in st0 for the 0.375 multiply. The 0.375 is file-read
    at 0x1408e5ac (same f32 as the danger coef at 0x1408e600). The
    danger metric keeps octile_range_distance's FUN_1400619c rounding.
    """
    lo, hi = sorted((abs(dx), abs(dy)))
    return int(_f32(_f32(lo) * _DANGER_COEF) + _f32(hi))


def spell_dangerous(spell_range: int, spell_flags: int, caster_grid: int,
                    target: dict, actors, matrix) -> bool:
    """FUN_1401a878 AoE-danger scan for one spell.

    ``target`` and each actor are dicts with keys id/x604/y608 (actors
    also flags14/field150/life/grid150c and optional present).
    ``matrix(caster_grid, actor_grid)`` is the FUN_14016998 value
    (signed char from the DAT_14089fc0 matrix, 2 when out of bounds);
    the scan requires it > 1. Danger = any present living type-2
    actor (flags14 & 0x3e == 2, field150 == 0, life > 0, not the
    target itself) passing the matrix gate whose octile distance to
    the TARGET is strictly inside the spell range (spell+0x114,
    +5 when spell+0x10c & 8). Range 0 never dangers. The native
    FUN_1405cd34 side effect on detection is a trace hook and is not
    modeled.
    """
    if not spell_range:
        return False
    reach = spell_range + (5 if spell_flags & 8 else 0)
    for actor in actors:
        if not actor.get('present', True):
            continue
        if (actor['flags14'] & 0x3E) != 2:
            continue
        if actor['field150'] != 0:
            continue
        if actor['id'] == target['id']:
            continue
        if actor['life'] <= 0:
            continue
        if not matrix(caster_grid, actor['grid150c']) > 1:
            continue
        dist = octile_range_distance(actor['x604'] - target['x604'],
                                     actor['y608'] - target['y608'])
        if dist < reach:
            return True
    return False


def resolve_enemy_cast(*, spells, pool_ep: int, pool_ap: int, intel: int,
                       skill17: int, global_mode: bool, flags_f8: int,
                       silenced: bool, cooldown_ok: bool,
                       target_life: int, world=None,
                       rng: random.Random) -> dict:
    """Resolver cast arm end-to-end (staged): gate -> price -> pick
    -> inline debit -> mask 0x200 + enqueue 0xc -> health-current
    effect for IDSPEC_HEALTH_CURRENT specials.

    ``spells`` entries are dicts with base_ep/k_ep/base_ap/k_ap/
    school/school_skill/special_id/special_base/special_k/
    special_flags/aoe_danger. When ``world`` is supplied
    ({caster_grid, target, actors, matrix}; see spell_dangerous),
    each spell's danger is computed from its range (+0x114) and
    flags (+0x10c) instead of the aoe_danger boolean. Pools are
    actor+0x1500 (EP, debited
    unclamped — picker affordability keeps it >= 0) and +0x1504
    (AP, clamped at 0 in the resolver). Other special ids record
    their magnitude via special_value but apply no pool delta in
    this slice (their appliers are separate cases).
    """
    if not cast_gate(len(spells), silenced, cooldown_ok):
        return {'cast': False, 'reason': 'gate'}
    priced = []
    for s in spells:
        if world is not None:
            danger = spell_dangerous(
                s.get('range', 0), s.get('flags_10c', 0),
                world['caster_grid'], world['target'], world['actors'],
                world['matrix'])
        else:
            danger = bool(s.get('aoe_danger', False))
        priced.append((spell_ep_cost(
            s['base_ep'], s['k_ep'], s['school'], s['school_skill'],
            intel, skill17, global_mode, flags_f8),
            spell_ap_cost(
                s['base_ap'], s['k_ap'], s['school'], s['school_skill'],
                intel, skill17, global_mode, flags_f8),
            danger))
    pick = pick_cast_spell(priced, pool_ep, pool_ap, rng)
    if pick is None:
        return {'cast': False, 'reason': 'no-affordable-spell'}
    index, ep_cost, ap_cost = pick
    spell = spells[index]
    result = {'cast': True, 'reason': None, 'spell_index': index,
              'mask': MASK_CAST, 'enqueue': 0xc,
              'ep_cost': ep_cost, 'ap_cost': ap_cost,
              'ep_after': pool_ep - ep_cost,
              'ap_after': max(pool_ap - ap_cost, 0),
              'life_damage_out': 0,
              'target_life_after': target_life}
    if spell.get('special_id') == IDSPEC_HEALTH_CURRENT:
        amount = special_value(spell['special_base'], spell['special_k'],
                               spell_scale(intel, skill17))
        out = health_current_damage(target_life, amount,
                                    spell['special_flags'])
        result['life_damage_out'] = out
        result['target_life_after'] = target_life - out
    return result


# --- Flee branch (FUN_1401d690) and tick override (FUN_14019acc) ---

def flee_action(*, gate_ok: bool, target_pos, target_key,
                weapon_record164=None, weapon_selector_id=-1,
                weapon_getter_record=None, weapon_key_present=True):
    """FUN_1401d690 contained decision (None when the +0x5f4 gate fails).

    Native order: clear +0x63c/+0x638, ring-clear the action queue,
    FUN_1401bb70 move-away toward the target fields (+0x18/+0x1c),
    mask +0xf54 = MASK_FLEE (0x20), FUN_14054ff0 lookup for the
    kind-1 enqueue, +0x2990 = 0, target key to +0x2660.  The weapon
    code is computed through the contained lookup when
    ``weapon_record164`` is bound, else None (unbound stage, as in
    arm_enemy_attack).  ``target_pos``/``target_key`` are the
    caller's decoded *(param_1+0x18/+0x1c) and *(param_1+4).
    """
    if not gate_ok:
        return None
    code = None
    if weapon_record164 is not None:
        code = _weapon_code_lookup(MASK_FLEE, weapon_record164,
                                   weapon_selector_id,
                                   weapon_getter_record,
                                   weapon_key_present)
    return {'mask': MASK_FLEE, 'move_target': target_pos,
            'target_key': target_key, 'weapon_code': code,
            'enqueue': 1}


def pick_hate_destination(entries, records):
    """FUN_1401ae8c hate-list destination pick over explicit inputs.

    ``entries`` is the actor's hate list in order as ``(key,
    priority)`` pairs (native stride 0x10 at actor+0x1658, count
    at +0x2658); ``records`` maps key -> ``(flags_at_+0x14,
    field_at_+0x150, grid_x_at_+0x604, grid_y_at_+0x608)`` or None
    for an absent world record.  The first entry with priority < 2
    whose record is ally-shaped — ``(flags & 0x3e) == 2`` and
    field+0x150 == 0 — yields its grid position; exhaustion yields
    (0, 0).  (Native dereferences the record after the bitmap
    gate without a null recheck; absent records are skipped here
    instead of dereferencing null.)
    """
    for key, priority in entries:
        if priority >= 2:
            continue
        record = records.get(key)
        if record is None:
            continue
        flags14, field150, gx, gy = record
        if (flags14 & 0x3e) == 2 and field150 == 0:
            return (gx, gy)
    return (0, 0)


def tick_override(ap: int, dest, path_ok: bool) -> dict:
    """FUN_14019acc contained decision.

    AP > 3 with a path (FUN_1400ff28 over the stored current->
    destination bracket) enqueues the move (FUN_1401d4b4) and keeps
    AP; AP <= 3, or path failure, zeroes +0x1504 (end turn).  The
    destination itself (FUN_1401ae8c hate-list pick, else (0, 0))
    is a caller world input.
    """
    if ap > 3 and path_ok:
        return {'action': 'move', 'dest': dest, 'ap_after': ap}
    return {'action': 'end_turn', 'dest': None, 'ap_after': 0}


def tick_override_with_path(ap: int, dest, cur, width, height, pass_grid,
                            collision, mgr_w, mgr_h, footprint,
                            blocked_id=-1, budget=400) -> dict:
    """tick_override with path_ok derived via FUN_1400ff28 (find_path).

    Native semantics preserved exactly: ff28 "success" is g-cost
    budget (default 400, the FUN_14019acc argument) exhaustion with a
    parent chain back to ``cur``; frontier exhaustion is failure.
    So a True result may carry only a partial path toward ``dest`` —
    the native caller enqueues the move regardless. World inputs
    (pass grid, collision probe, manager dims, footprint, blocked
    id) stay explicit caller inputs, as in the binary.
    """
    found, _path, _final = find_path(
        width, height, pass_grid, collision, mgr_w, mgr_h,
        cur, dest, footprint, blocked_id=blocked_id, budget=budget)
    return tick_override(ap, dest, found)


# --- Weapon branch + post-pick tail (FUN_14019b84 middle/tail) ---

RESOLVER_MOVE_COEF = -0.5  # _DAT_1408e5a4 (bytes 00 00 00 bf), file-read
RESOLVER_CAST_P_MIN = 0.5  # _DAT_1408e5b0 (bytes 00 00 00 3f), file-read


def acquire_blocker(a_cell, b_cell, *, width, height, pass_grid,
                    blocked1000, admitted_id, registry, flags_of):
    """FUN_14034ae8 port: blocking-actor acquisition along A->B.

    Walks the FUN_1401245c predicate (admitted = attacker's id);
    on the first blocked cell, looks up its occupant in the
    occupancy grid (FUN_14012d2c). Returns the registered actor
    iff the occupant is registered and (flags & 0x3e) == 2
    (native actor+0x14 mask); a clear line, a wall (occupant -1),
    an unregistered occupant, or a flags mismatch all return
    None. The resolver gate passes iff this returns an actor
    (then FUN_140197c8 matrices against THAT actor) — it is not
    a line-clear test (evidence/reach-wrapper-semantics-20261215).
    registry: {occupant_id: actor}; flags_of(actor) -> int.
    """
    clear, cell = reach_walk(a_cell, b_cell, width=width, height=height,
                             pass_grid=pass_grid, blocked1000=blocked1000,
                             blocked_id=admitted_id)
    if clear or cell is None:
        return None
    cx, cy = cell
    if not (0 <= cx < width and 0 <= cy < height):
        return None
    occ = pass_grid[cy * width + cx]
    if occ == admitted_id or occ not in registry:
        return None
    actor = registry[occ]
    if actor is None:
        return None
    return actor if (flags_of(actor) & 0x3E) == 2 else None


def matrix_gate(caster, target, *, group_id_of, relation_id_of,
                group_leader_of, matrix):
    """FUN_140197c8 port: relation gate vs (blocker-)target actor.

    Caster group id (actor+0xf28): -1 -> caster itself supplies
    the relation id; otherwise the registered group-leader actor
    supplies it (world registry DAT_14088dc4). Relation id is
    actor+0x150c; FUN_14016998 indexes the signed-byte matrix
    (DAT_14089fc0) [caster_id][target_id] when both < count,
    else returns 2. Gate passes iff relation > 1.

    Port divergence: an unregistered group leader makes the
    native code dereference null (this=0 then +0x150c); the port
    fails closed (False) instead of faulting.
    """
    gid = group_id_of(caster)
    leader = caster
    if gid != 0xFFFFFFFF:
        leader = group_leader_of(gid)
        if leader is None:
            return False
    a = relation_id_of(leader)
    b = relation_id_of(target)
    n = len(matrix)
    if a < n and b < n and b < len(matrix[a]):
        rel = matrix[a][b]
    else:
        rel = 2
    return rel > 1


def resolver_weapon_branch(*, flagged20, dist, weapon_range, ap, ap_cost,
                           masks, rng, roll08_ok=None, reach_ok=None,
                           gate_ok=None):
    """FUN_14019b84 weapon-branch mask decision (pre-tail).

    Not flagged20 (actor+0x678 & 0x20 clear): uniform RNG pick.
    Flagged: in range (dist-3 <= weapon_range) picks directly;
    otherwise AP below the weapon cost (FUN_1400a014) ends the turn;
    a failed 0.8 roll (FUN_14006288(0.8)), blocker-acquisition
    gate (FUN_14034ae8 via acquire_blocker: reach_ok means a
    registered combat-flagged actor blocks the line) or matrix
    gate (FUN_140197c8 vs that actor) flees (FUN_1401d690); an
    empty mask list moves toward the target (FUN_1401d50c
    param 6); else pick. Returns ('pick', mask) / ('flee', None) /
    ('move_only', 6) / ('end_turn', 0); the three gate results
    are explicit caller inputs.
    """
    if not flagged20:
        return ('pick', rng_weapon_pick(masks, rng)[1])
    if masks and dist - 3 <= weapon_range:
        return ('pick', rng_weapon_pick(masks, rng)[1])
    if ap < ap_cost:
        return ('end_turn', 0)
    if not roll08_ok or not reach_ok or not gate_ok:
        return ('flee', None)
    if not masks:
        return ('move_only', 6)
    return ('pick', rng_weapon_pick(masks, rng)[1])


def resolver_move_cost(weapon_range, dist, path_cost):
    """The tail's move addition: 0 in range, else TRUNC(range*-0.5 + path).

    One shared expression for resolver_weapon_tail and the skirmish
    decision report (fldcw 0xC00, not FUN_1400619c rounding).
    """
    if weapon_range >= dist:
        return 0
    return int(_f32(_f32(weapon_range) * RESOLVER_MOVE_COEF)
               + _f32(path_cost))


def resolver_weapon_tail(*, ap, ap_cost, weapon_range, dist, path_cost,
                         path_found):
    """FUN_14019b84 post-pick AP gate (after fallback retargets).

    path_found is the FUN_14021754 outcome (see resolver_path_forecast:
    the call at 14019d75 precedes the range compare, and only its -1
    is a hard failure). No path after fallbacks: end turn, AP 0.
    In range (weapon_range >= dist): move cost 0 - the numeric
    forecast is not used, but a -1 forecast would already have ended
    the turn. Out of range:
    move = TRUNC(weapon_range * -0.5f + path_cost) (fldcw 0xC00 at
    14019f87, not FUN_1400619c rounding). Affordable
    (ap_cost + move <= ap): execute
    (FUN_1401d598). Else out of range moves toward the target
    (FUN_1401d50c with weapon_range); in-range-but-unaffordable
    ends the turn with AP 0.
    """
    if not path_found:
        return {'action': 'end_turn', 'ap_after': 0}
    move = resolver_move_cost(weapon_range, dist, path_cost)
    if ap_cost + move <= ap:
        return {'action': 'execute', 'ap_after': ap, 'move_cost': move}
    if weapon_range < dist:
        return {'action': 'move_only', 'ap_after': ap,
                'range': weapon_range}
    return {'action': 'end_turn', 'ap_after': 0}


# --- FUN_14021754: pre-move reach forecast (the resolver's path request) ---

PATH_NO_ROUTE = -1        # native -1: blocked destination or no route
PATH_REACH_LIMIT = 0x3D   # native 0x3d: accumulated length reached the limit
REACH_UNIT = 8           # 140217a6: leal 0x8(,%eax,8)
REACH_DEFAULT_LIMIT = 500  # 14021793: movl $0x1f4 (third argument 0)
PATH_MAP_MISSING = 'map-missing'    # port state: no map data for this cell
PATH_COST_MISSING = 'cost-missing'  # port state: route known, no length source


def reach_limit_for(ap, budgeted=True):
    """FUN_14021754 limit: 8*AP+8 when the third argument is nonzero, else 500.

    AP is actor+0x1504 at call time; the resolver passes 0
    (14019d75/14019e34 push 0), so its limit is 500. Same readout as
    ground_movement.reach_limit (parity pinned by test).
    """
    return REACH_UNIT * ap + REACH_UNIT if budgeted else REACH_DEFAULT_LIMIT


def resolver_path_forecast(actor_cell, target_cell, *, blocked, route_cost,
                           kind=None, limit=REACH_DEFAULT_LIMIT):
    """FUN_14021754 as called by the resolver (14019d75, third arg 0).

    Native contract (Server.dll listing 14021754-14021bc7):
      - the destination is stored; the world query (DAT_14088e30
        vtable+0x64)(x, y, 0x100) nonzero -> return -1, no search;
      - destination == actor cell, or actor kind +0x168 == 4 -> 0;
      - else A* FUN_14010d38 over the actor move state; not found -> -1;
      - the route is walked accumulating terrain-weighted step
        lengths ([actor+0x580] per interpolated step); when the
        accumulation reaches the limit -> store/return 0x3d;
      - else store/return accumulation >> 3 (14021b94 sarl $3).
    The result is a FORECAST in the movement-drain units (>>3): not the
    A* g-cost (10/14), not the octile distance and not the AP later
    spent by the executed route.

    blocked(cell) -> True/False/None (None: cell outside the captured map).
    route_cost(target_cell) -> accumulated length in native units, or
      'no-route' when the native planner proves no route, or None when a
      route exists but no length source is recovered.
    kind is actor+0x168 when known (4 returns 0 like the native).
    """
    is_blocked = blocked(target_cell)
    if is_blocked is None:
        return PATH_MAP_MISSING
    if is_blocked:
        return PATH_NO_ROUTE
    if tuple(actor_cell) == tuple(target_cell) or kind == 4:
        return 0
    cost = route_cost(target_cell)
    if cost == 'no-route':
        return PATH_NO_ROUTE
    if cost is None:
        return PATH_COST_MISSING
    if cost >= limit:
        return PATH_REACH_LIMIT
    return cost >> 3


_WAP_C_001 = struct.unpack('<f', bytes.fromhex('0a d7 23 3c'))[0]  # 0x1408dae0
_WEAPON_SKILL_BY_TYPE = {0: 12, 1: 13, 2: 10, 3: 9, 4: 9, 5: 9, 6: 8, 7: 7}


def weapon_ap_cost(*, skills, base_cost=None, weapon_type=None,
                   weapon_flags=0, global_mode=False, flags_f8=0,
                   skill26_value=None):
    """FUN_1400a014 weapon AP cost over explicit inputs.

    Base is the weapon record +0x18 cost, or 10 without a record.
    Skill discount: the governing skill (no record: 14; record
    flags&0x10 with type outside {3,4,5}: 11; else by type
    0->12, 1->13, 2->10, 3/4/5->9, 6->8, 7->7) above 14 cuts
    round619c(30 * base * 0.01f). Skill 26 above 9 scales by
    (1 - 0.05 * min(getter,10)) with FPU ROUND (nearest-even).
    Global mode (actor flags +0xf8): 0x88 doubles (type != 6),
    0x10 adds 7, 0x20 adds 6 for types {0,1,6,7} or flagged types
    outside {3,4,5}, 0x100 adds 6 for unflagged types outside
    {3,4,5}; no record returns the pre-global cost.
    ``skill26_value`` is the vtable[0] getter return, required
    when skills[26] > 9. Returns the AP cost.
    """
    cost = 10 if base_cost is None else base_cost
    discount = False
    if weapon_type is None:
        discount = skills[14] > 14
    elif weapon_flags & 0x10 and weapon_type not in (3, 4, 5):
        discount = skills[11] > 14
    else:
        skill_id = _WEAPON_SKILL_BY_TYPE.get(weapon_type)
        discount = skill_id is not None and skills[skill_id] > 14
    if discount:
        cut = _round0619c(_f32(30 * cost) * _WAP_C_001)
        if cut:
            cost -= cut
    if skills[26] > 9:
        if skill26_value is None:
            raise ValueError('skill26 getter value required')
        g = 10 if skill26_value > 10 else skill26_value
        cost = round((g * -0.05 + 1.0) * cost)
    if not global_mode or weapon_type is None:
        return cost
    if flags_f8 & 0x88 and weapon_type != 6:
        cost *= 2
    if flags_f8 & 0x10:
        cost += 7
    if flags_f8 & 0x20:
        if weapon_type in (0, 1, 6, 7) or (
                weapon_flags & 0x10 and weapon_type not in (3, 4, 5)):
            cost += 6
    if (flags_f8 & 0x100 and not weapon_flags & 0x10
            and weapon_type not in (3, 4, 5)):
        cost += 6
    return cost


def resolver_cast_exhausted(*, already_cast, silenced, spell_count,
                            cooldown_p, picker_found):
    """FUN_14019b84 middle tail: an already-cast actor whose second
    cast attempt finds no spell (FUN_1401a878 picker -1) at
    cooldown p >= _DAT_1408e5b0 (0.5f) ends the turn; the caller
    zeroes +0x1504. silenced/spell_count mirror the native guards.
    """
    return bool(already_cast and not silenced and spell_count
                and cooldown_p >= RESOLVER_CAST_P_MIN
                and not picker_found)


def interval_attribution(*, ap_before, ap_after, ep_before, ep_after,
                         already_cast_before, already_cast_after,
                         admission_ap=None):
    """Attribute an unobserved interval between two resolver decisions.

    +0x698 is set to 1 only by the resolver cast branch (14019c23)
    and cleared only by the turn refresh (140182de); the branch also
    stores MASK_CAST to +0xf54 and debits EP and AP by the picked
    spell's costs (14019c4b-14019c73). A 0 -> 1 transition therefore
    proves at least one cast ran: cast_count_min 1. 0 means "not
    proven", never "absent".

    ep_before - ep_after is that cast's EP cost only while no other
    EP writer runs (the +0x1500 refresh 14017562 and two effect
    sites also write it; no per-tick EP regen was found, but this
    function cannot prove none ran).

    The AP delta is the sum over every action in the interval -
    executor, casts, movement charges, a turn refresh - and is never
    returned as one action's cost (single_action_cost stays None).
    admission_ap is the resolver's predicted price (weapon cost +
    move cost); admission_is_debit only records whether it happens to
    equal the observed delta, which does not bind it to an action.
    """
    cast_proven = bool(already_cast_after) and not already_cast_before
    ap_delta = ap_after - ap_before
    return {
        'ap_delta': ap_delta,
        'cast_count_min': 1 if cast_proven else 0,
        'cast_ep_cost': (ep_before - ep_after) if cast_proven else None,
        'single_action_cost': None,
        'admission_price': admission_ap,
        'admission_is_debit': (None if admission_ap is None
                               else ap_delta == -admission_ap),
    }
