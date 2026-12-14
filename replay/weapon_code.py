"""Attack-kind code lookup FUN_14054ff0 of the Server calculator manager.

Contained port over explicit stage inputs, following the
replay/stat_training.py staging pattern: every native input the
lookup reads is a parameter, nothing is loaded from world tables.

Native shape (evidence/ai-weaponcode-scoped-20261215.json,
evidence/weaponcode-vcalls-bound-20261215.json,
evidence/weapon-slot28-getter-20261215.json,
evidence/actorkind-b048-bound-20261215.json):

* ``this`` is the calculator manager (DAT_14088e00 class); the
  actor record is validated through the world table
  (DAT_14088dc4+0x2564 records / +0x2568 bitmap / +0x256c count) and
  ``(record+0x14 & 2) == 0`` or a null record throws.
* vcall slot+0x14 (FUN_14053e08) selects the weapon effect id or
  -1.  On -1 the code comes from the actor record capability bits
  at +0x164 in fixed order 0x10000->8, 0x20000->9, 0x40000->10,
  0x80000->11 (the FUN_1402b228 call in that branch is resultless);
  no bit set throws.
* Otherwise vcall slot+0x28 (FUN_14051060) must return the effect
  record+4 pointer, else throw.  With ``masked = mask & 0x1e0``:
  when FUN_1402b228(actor) reports absent, the code comes from the
  +0x164 bits in per-mask priority orders (_ABSENT_ORDERS); when
  present, a switch on the record type field (record+0x8, read as
  *(returned+4)) with flag tests on record+0xc (read as
  *(returned+8)) selects among codes 8..11, and every unmatched
  combination throws.

Library-only for now: no consumer binds DAT_14088df8-style effect
records to port actors yet (combat_sim reads final_mask only), so
this pins the contained semantics for a future consumer.  Throw
paths return None.

The FUN_14053e08 weapon-effect selector is ported below as
``select_weapon_effect`` over explicit inputs (evidence/
weaponcode-vcalls-bound-20261215.json): present effect records in
owner order, the FUN_1402b048 record+0x260 kind predicate result,
the mode parameter, and the manager vcall+0x58 gate result.  Its
result feeds ``weapon_code`` as ``selector_id``.
"""
from __future__ import annotations

_NO_WEAPON_ORDER = ((0x10000, 8), (0x20000, 9), (0x40000, 10),
                    (0x80000, 11))

_ABSENT_ORDERS = {
    0x20: ((0x80000, 11), (0x10000, 8), (0x20000, 9), (0x40000, 10)),
    0x40: ((0x10000, 8), (0x20000, 9), (0x40000, 10), (0x80000, 11)),
    0x80: ((0x40000, 10), (0x20000, 9), (0x10000, 8), (0x80000, 11)),
    0x100: ((0x20000, 9), (0x10000, 8), (0x40000, 10), (0x80000, 11)),
}


def _first_bit(bits, order):
    for bit, code in order:
        if bits & bit:
            return code
    return None


def weapon_code(mask, record164, selector_id, getter_record, key_present):
    """FUN_14054ff0 over explicit stage inputs; None where native throws.

    ``record164`` is the actor record +0x164 capability bits (None
    stands for the invalid-record throw).  ``selector_id`` is the
    FUN_14053e08 result (-1 = no weapon effect).  ``getter_record``
    is ``(type, flags)`` = (record+0x8, record+0xc) of the
    FUN_14051060 record, or None when the getter returned 0.
    ``key_present`` is FUN_1402b228(actor) for the getter-present
    branch.
    """
    if record164 is None:
        return None
    if selector_id == -1:
        return _first_bit(record164, _NO_WEAPON_ORDER)
    if getter_record is None:
        return None
    weapon_type, weapon_flags = getter_record
    masked = mask & 0x1e0
    if not key_present:
        order = _ABSENT_ORDERS.get(masked)
        return _first_bit(record164, order) if order is not None else None
    flag10 = bool(weapon_flags & 0x10)
    flag01 = bool(weapon_flags & 0x1)
    if weapon_type == 0:
        if not flag10:
            if not flag01:
                if masked == 0x100:
                    return 9
                if masked == 0x80:
                    return 10
            else:
                if masked == 0x100:
                    return 9
                if masked == 0x80:
                    return 10
                if masked == 0x40:
                    return 9
        else:
            if masked == 0x80:
                return 8
            if masked == 0x20:
                return 11
        return None
    if weapon_type == 1:
        if not flag10:
            if not flag01:
                if masked == 0x100:
                    return 9
                if masked == 0x40:
                    return 9
            else:
                if masked == 0x100:
                    return 9
                if masked == 0x40:
                    return 8
        else:
            if masked == 0x100:
                return 10
            if masked == 0x20:
                return 11
        return None
    if weapon_type == 2:
        if not flag10:
            if masked == 0x80:
                return 10
        else:
            if masked == 0x80:
                return 10
            if masked == 0x20:
                return 11
        return None
    if weapon_type in (3, 4, 5):
        return 11 if masked == 0x20 else None
    if weapon_type == 6:
        if masked == 0x20:
            return 8
        if masked == 0x40:
            return 10
        return None
    if weapon_type == 7:
        if masked == 0x40:
            return 8 if flag01 else 9
        return None
    if weapon_type == 0x1c:
        if masked == 0x40:
            return 8
        if masked == 0x20:
            return 11
        return None
    return None


_WEAPON_TYPES = frozenset((0, 1, 2, 3, 4, 5, 6, 7, 0x1C))


def select_weapon_effect(effects, *, record_valid=True,
                         kind260_nonzero=False, mode=0,
                         vcall58_zero=False):
    """FUN_14053e08 weapon-effect selector over explicit inputs.

    ``effects`` is the owner's present, non-null effect records in
    owner order as ``(effect_id, type_at_+0x8, flags_at_+0xc)``
    triples (the native skips null and -4 sentinel record slots;
    callers filter those).  ``record_valid`` folds the actor-record
    null / ``(record+0x14 & 2) == 0`` and null-owner -1 returns.
    ``kind260_nonzero`` is FUN_1402b048(actor) != 0 (record+0x260);
    ``mode`` is the selector's param_2 (the FUN_14054ff0 call site
    passes -1, leaving probe polarity to the kind predicate);
    ``vcall58_zero`` is the manager vcall+0x58 result being 0
    (consulted only when the gate is armed).  Returns the
    selected effect id or -1.

    Native flow: probe bit is 0x1000 when the kind predicate fires
    or mode==1, else 0x2000 (mode==0 forces 0x2000).  Scanning in
    order, an effect whose probe bit is clear but whose 0x3000
    mask is nonzero is an immediate candidate: it returns at once
    unless the vcall+0x58 gate is armed (no 0x40 flag seen) and
    reports zero.  Otherwise (probe clear and 0x3000 mask clear)
    allowlisted types 0..7/0x1c are remembered (last one wins);
    effects with the probe bit set are skipped entirely.  At
    exhaustion the remembered id (or -1) is returned under the
    same gate.
    """
    if not record_valid:
        return -1
    probe = 0x2000
    if kind260_nonzero:
        probe = 0x1000
    if mode == 1:
        probe = 0x1000
    elif mode == 0:
        probe = 0x2000
    gate_armed = True
    remembered = -1
    for effect_id, eff_type, eff_flags in effects:
        if eff_flags & probe:
            continue
        if eff_flags & 0x3000:
            if eff_flags & 0x40:
                gate_armed = False
            if effect_id == -1:
                return -1
            if gate_armed and vcall58_zero:
                return -1
            return effect_id
        if eff_type in _WEAPON_TYPES:
            if eff_flags & 0x40:
                gate_armed = False
            remembered = effect_id
    if remembered == -1:
        return -1
    if gate_armed and vcall58_zero:
        return -1
    return remembered
