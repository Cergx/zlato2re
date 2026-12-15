"""Bonus-bank stat setters of the Server calculator (0x1400axxx family).

Seven __thiscall clones share one template on the calculator receiver
(DAT_14088e00): set a stat's effective value to ``target``.  Effective
value is ``base + delta`` where base is a field of the copied person
row (+0x50..+0x68) and delta is the stat's own slot (+0x16c..+0x184);
the stat getters confirm the pairing (e.g. LUCK 0x1400d458 reads
+0x68 modified, then adds +0x184; CONSTITUTION 0x1400d610 adds +0x170).

Two modes, selected by param_3:

* mode != 0 -- the only mode the sole direct caller uses.  The script
  parameter dispatcher FUN_140409d4 matches a name string and calls
  each setter once with mode=1 (census: exactly one direct call site
  per setter, all in that dispatcher).  If target != effective, the
  difference is added to slot +0x16c in EVERY clone (asm-verified
  ``addl %ebp, 0x16c(%ebx)`` in all seven; for STRENGTH +0x16c is its
  own delta slot, for the other six it is not -- their getters add
  their own delta slot, so the spill lands on the STRENGTH delta).
  The port mirrors the bytes, anomaly included.
* mode == 0 -- bank buy/refund.  Raising effective from top to target
  costs k bank points for each step to k = top+1..target, deducted
  from the shared bank slot +0x194; a step is bought only while
  ``bank + gate < k`` is false, where gate is slot +0x78 read once
  (it counts toward affordability but is never deducted, so the bank
  can go negative down to -gate).  Buying stops at the first
  unaffordable step and keeps the partial purchases.  Lowering
  refunds sum(k for k in target+1..top) to the bank and decrements
  delta per step.  target < base refuses (mode 0 only).

Common prologue, in native order: cap check first
(``target < 1 or target > cap`` -> 0, where cap is the explicit input
standing for ``*(DAT_1407fb64 + 0x8c)`` — the ``ch_max_primary_value``
setting entry (default 30,0x25 flags; Server settings registry
FUN_14003884 line 106, evidence/training-cap-setting-20261214.json);
callers pass the current setting value, default 30), then, if the key differs
from the selected slot +0x14, FUN_14007e20 reloads the calculator
row for that key (that side effect persists even when the rest is a
no-op or a refusal below).  The unrolled native loops (groups of
5 refund / 4 buy) are the closed forms traced in the asm; this port
runs the equivalent per-step loop.

Explicit-input stage: ``slots`` maps calculator field offsets to
ints and is never mutated; ``reload(key)`` returns the fresh slots
FUN_14007e20 would install.  Library-only for now (audit gate: a
progression-UI / save-editor-training consumer is not yet scoped;
like the other staged ports this pins the contained semantics for a
future consumer).  Mode 0 reachability: the census shows exactly one
direct call per clone, all from the dispatcher with mode=1, and a
whole-image scan for stored little-endian pointers to all seven
entries finds none (positive control: known calculator-vtable
targets 0x14053e08/0x140557d0 each appear once) -- so in the shipped
image the mode-0 buy/refund branch is unreachable.  It is ported
because the clones contain it; its tests pin contained semantics,
not reachable native behavior.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Mapping, Union


@dataclass(frozen=True)
class StatSetter:
    address: int       # Server.dll entry (image base 0x14000000)
    base_offset: int   # person-row field in the copied row block
    delta_offset: int  # stat's own delta slot


STAT_SETTERS = {
    'STRENGTH': StatSetter(0x1400b824, 0x50, 0x16c),
    'CONSTITUTION': StatSetter(0x1400b5e8, 0x54, 0x170),
    'DEXTERITY': StatSetter(0x1400b3ac, 0x58, 0x174),
    'PERCEPTION': StatSetter(0x1400b170, 0x5c, 0x178),
    'INTELLIGENCE': StatSetter(0x1400acf8, 0x60, 0x17c),
    'WISDOM': StatSetter(0x1400af34, 0x64, 0x180),
    'LUCK': StatSetter(0x1400aabc, 0x68, 0x184),
}

SPILL_OFFSET = 0x16c   # mode != 0 accumulator in every clone
BANK_OFFSET = 0x194    # shared remainder spent by mode-0 buys
GATE_OFFSET = 0x78     # affordability-only field, read once per call


@dataclass(frozen=True)
class StatTrainingResult:
    ok: bool
    reloaded: bool
    slots: dict          # new dict; the caller's mapping is untouched


def set_stat_target(stat: Union[str, StatSetter],
                    slots: Mapping[int, int], *,
                    key: int, selected_key: int, cap: int, target: int,
                    mode: int,
                    reload: Callable[[int], Mapping[int, int]] = None
                    ) -> StatTrainingResult:
    """One setter call: ``this=key`` person, desired effective ``target``."""
    setter = STAT_SETTERS[stat] if isinstance(stat, str) else stat
    if target < 1 or cap < target:
        return StatTrainingResult(False, False, dict(slots))
    work = dict(slots)
    reloaded = False
    if key != selected_key:
        if reload is None:
            raise ValueError('reload required when key != selected_key')
        work.update(reload(key))
        reloaded = True
    base = work[setter.base_offset]
    delta = work[setter.delta_offset]
    top = base + delta
    if target == top:
        return StatTrainingResult(True, reloaded, work)
    if mode != 0:
        work[SPILL_OFFSET] = work[SPILL_OFFSET] + (target - top)
        return StatTrainingResult(True, reloaded, work)
    if target < base:
        return StatTrainingResult(False, reloaded, work)
    bank = work[BANK_OFFSET]
    if target < top:
        for k in range(target + 1, top + 1):
            bank += k
            delta -= 1
    else:
        gate = work[GATE_OFFSET]
        for k in range(top + 1, target + 1):
            if bank + gate < k:
                break
            bank -= k
            delta += 1
    work[setter.delta_offset] = delta
    work[BANK_OFFSET] = bank
    return StatTrainingResult(True, reloaded, work)


# Script-parameter dispatch order of FUN_140409d4 (decompiled
# 2026-12-15; anonymous string VAs read in-image: LIFE @0x140917c8,
# LUCK @0x140917ec, WISDOM @0x1409181c). The seven stat setters are
# this module's scope; ENERGY/LIFE/REPUTATION branches write actor
# fields outside the calculator slots (ENERGY direct +0x1500 store,
# LIFE via the FUN_14019674 setter rule, REPUTATION via FUN_1400aa18)
# and are reported handled without slot mutation here.
SCRIPT_PARAM_ORDER = ('ENERGY', 'LIFE', 'REPUTATION', 'STRENGTH',
                      'CONSTITUTION', 'DEXTERITY', 'LUCK', 'PERCEPTION',
                      'INTELLIGENCE', 'WISDOM')


def apply_training_param(name, value, slots, *, key, selected_key, cap,
                         reload=None) -> dict:
    """FUN_140409d4 contained slice for the seven stat setters.

    Matches the script parameter name exactly (native strcmp chain);
    stat names route to set_stat_target with mode=1 (the dispatcher's
    only mode). ENERGY/LIFE/REPUTATION return handled=True with the
    raw value (their native writes target actor fields outside the
    calculator slot map). Unknown names are unhandled, mirroring the
    native fall-through.
    """
    if name in STAT_SETTERS:
        result = set_stat_target(name, slots, key=key,
                                 selected_key=selected_key, cap=cap,
                                 target=value, mode=1, reload=reload)
        return {'handled': True, 'kind': 'stat', 'stat': name,
                'result': result}
    if name in ('ENERGY', 'LIFE', 'REPUTATION'):
        return {'handled': True, 'kind': name.lower(), 'value': value}
    return {'handled': False, 'kind': None}


REP_LO_OFFSET = 0x04    # reputation clamp bound (native this+4)
REP_HI_OFFSET = 0x08    # reputation clamp bound (native this+8)
REP_VALUE_OFFSET = 0x6C  # stored reputation in the copied block


def _round619c(x: float) -> int:
    """FUN_1400619c: trunc(x +/- 0.5) by sign of x (round-half-away)."""
    return int(x + 0.5) if x > 0 else int(x - 0.5)


def reputation_value(slots, modified: float):
    """FUN_1400cc0c slice: effective reputation getter.

    ``slots`` are the post-reload calculator slots; ``modified``
    is the explicit FUN_14007fb0(clamped_raw, 0x1c) result. The
    raw slot +0x6c is clamped to [lo, hi] (the native writes the
    clamp back -- returned as clamped_raw for the caller to
    store), rounded, and clamped to [lo, hi] again.
    """
    lo = slots[REP_LO_OFFSET]
    hi = slots[REP_HI_OFFSET]
    clamped_raw = min(max(slots[REP_VALUE_OFFSET], lo), hi)
    value = _round619c(modified)
    value = lo if value <= lo else hi if value >= hi else value
    return value, clamped_raw


def apply_reputation_change(slots, *, key, selected_key, target,
                            current_rep, stat2, stat3,
                            settings_on=False, flags_f8=0, reload=None):
    """FUN_1400aa18: set reputation toward ``target``.

    Native order preserved, including the quirk that ``target``
    is clamped to [lo, hi] from the PRE-reload slots before the
    FUN_14007e20 reload replaces them. ``current_rep`` is the
    explicit FUN_1400cc0c result on the post-reload slots.
    delta = clamped_target - current_rep; positive delta doubles
    when cb64 stat idx2 > 4, then halves (arithmetic >>1) when
    the settings flag is on and flags field +0xf8 has bit
    0x400000; negative delta doubles when cb64 stat idx3 > 4.
    The vcall publish (slot+0x4c) fires iff delta != 0; slot
    +0x6c then accumulates delta. The caller's mapping is never
    mutated. Returns {'slots', 'delta', 'published', 'reloaded'}.
    """
    work = dict(slots)
    lo = work[REP_LO_OFFSET]
    hi = work[REP_HI_OFFSET]
    clamped = hi if target > hi else lo if target < lo else target
    reloaded = False
    if key != selected_key:
        if reload is None:
            raise ValueError('reload required when key != selected_key')
        work.update(reload(key))
        reloaded = True
    delta = clamped - current_rep
    if delta > 0:
        if stat2 > 4:
            delta *= 2
        if settings_on and (flags_f8 & 0x400000):
            delta >>= 1
    elif delta < 0:
        if stat3 > 4:
            delta *= 2
    published = delta != 0
    work[REP_VALUE_OFFSET] = work[REP_VALUE_OFFSET] + delta
    return {'slots': work, 'delta': delta, 'published': published,
            'reloaded': reloaded}
