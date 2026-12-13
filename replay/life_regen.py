"""Native passive LIFE regeneration, ported from Server.dll.

Live-measured and statically read (2026-12-12, guardhouse slot4 hero plus
controlled save_editor variants; see runs/regen-watch/exp*.json):

- The per-actor tick (Server 0x1405719c, called from 0x1402a402) heals LIFE
  when the type-20 parameter sum is non-zero; zero sum means NO healing.
- The divisor getter (Server 0x14009598) computes, in float:
      base = clamp(int(modifier7(param[1])), 1, 30)   # param[1] = constitution
      sum20 = param sum of type 20                     # native skill 20
      value = 6.0 - 0.1 * (base + sum20)               # constants at
                                                       # 0x1408da88/0x1408da8c
      if sum20 >= 10: value *= 0.5                      # 0x1408da70
      value = clamp(value, 1.0, 20.0)
      edi = int(value * 60.0)                          # 0x14092774
  and the heal amount is elapsed_game_seconds // edi.
- Two further getter branches (x0.85 when a global mode flag is set and the
  actor flag dword has bit 0x20; x0.55 when the type-5 sum reaches 15) sit
  behind that same global flag. It was OFF in every guardhouse idle/control
  measurement (a type-5 sum of 15 changed nothing), so they are NOT applied
  here; their mode is unidentified.
- The type-20 sum is native skill 20, i.e. hero-sheet dword 31 (skills start
  at dword 11). Sheet dword 1 is constitution. Both were proven by
  single-parameter save edits: only d31=2 alone restored regeneration.
  Native skill 20's game name is Знахарство (Healing), Scout group entry
  #3 of 27 skills (sdb user_interface keys 49..75 in native-id order;
  proven live: a hero with only d31=7 shows 7 under Знахарство and 0
  under Атлетизм, which is native skill 26 = sheet dword 37).
- Resting is NOT a 0.85x credit factor (an early fit from one coarse trace).
  During accelerated rest the world clock advances in ~120 game-second
  ticks and each heal resets the pending elapsed (remainder past the
  divisor is discarded): spacing is ceil(edi/120)*120 game seconds.
  Measured: edi 306 -> 360 (10/hour), 228 -> ~240, 168 -> 240 (15/hour),
  114 -> ~120. A preserved-remainder model predicts mixed 120/240
  spacings and 21/hour at edi 168; observed uniform 240 and 15/hour.
  Native tick lengths vary with frame time, so counts per hour vary
  slightly (const20 measured 13-15); the port uses exact 120s quanta.

Measured intervals (game seconds per +1 LIFE, slot4 hero):
constitution 7 / skill20 2 -> 306; constitution 20 -> 228;
constitution 50 or 99 -> 168 (base cap 30); constitution 1 -> 342;
skill20 15 -> 114 (x0.5 branch); skill20 0 -> never.
"""
from __future__ import annotations

STRENGTH_DWORD = 0
CONSTITUTION_DWORD = 1
EXPERIENCE_DWORD = 8
SKILL20_DWORD = 31
BASE_CAP = 30
REST_TICK_SECONDS = 120


def regen_interval_seconds(constitution, skill20):
    """Game seconds per +1 LIFE, or None when the native gate blocks healing."""
    total = int(skill20)
    if total <= 0:
        return None
    base = min(max(int(constitution), 1), BASE_CAP)
    value = 6.0 - 0.1 * (base + total)
    if total >= 10:
        value *= 0.5
    value = min(max(value, 1.0), 20.0)
    return int(value * 60.0)


def maximum_life_from_sheet(dwords, modifier_rows=(), applicable=None):
    """Maximum LIFE from a hero sheet: the native Server 0x1400c304
    composition (stat getters for strength/constitution, the
    0x1400cbc0 tier loop, modifier 0x16), ported in
    replay.alt_factor.pool_bound_c304.

    With no rows the modifiers are identity: correct for the naked
    base heroes (slot4 36, slot0/slot8 21, slot3 42, all live-observed).
    An equipped hero needs its worn modifier rows: slot1 then gives
    80 (live-observed sheet maximum) instead of the identity-only 63.
    The second parameter bank (bonus array) is absent from a save
    sheet and stays unapplied, as on the native sheet read.
    """
    from replay.alt_factor import (cc84_clamp, pool_bound_c304, pool_tier,
                                   stat_getter)
    from replay.modifier_eval import modifier_apply

    app = applicable if applicable is not None else (lambda row: True)

    def mod(modifier_id):
        return lambda value: modifier_apply(value, modifier_id,
                                            modifier_rows, app)

    strength = stat_getter(int(dwords[STRENGTH_DWORD]), mod(6), 0, False,
                           BASE_CAP)
    constitution = stat_getter(int(dwords[CONSTITUTION_DWORD]), mod(7), 0,
                               False, BASE_CAP)
    tier = pool_tier(cc84_clamp(int(dwords[EXPERIENCE_DWORD])))
    return pool_bound_c304(strength, constitution, tier, mod(0x16))


def regen_interval_from_sheet(dwords):
    """Native interval from a 71-dword hero sheet (hero_record layout)."""
    return regen_interval_seconds(dwords[CONSTITUTION_DWORD],
                                  dwords[SKILL20_DWORD])


class LifeRegen:
    """Elapsed-credit accumulator with the native snapshot semantics.

    ``advance`` credits game seconds and returns whole LIFE healed; the
    remainder stays credited, matching the evenly spaced native events.
    ``maximum_life`` caps healing when given (native caps at the stat max);
    None means uncapped, for callers that do not carry a maximum.
    """

    def __init__(self, constitution, skill20, life=0, maximum_life=None):
        self.constitution = constitution
        self.skill20 = skill20
        self.life = life
        self.maximum_life = maximum_life
        self.credit = 0.0

    @classmethod
    def from_sheet(cls, dwords, life=0, maximum_life=None,
                   modifier_rows=(), applicable=None):
        if maximum_life is None:
            maximum_life = maximum_life_from_sheet(
                dwords, modifier_rows, applicable)
        return cls(dwords[CONSTITUTION_DWORD], dwords[SKILL20_DWORD],
                   life=life, maximum_life=maximum_life)

    def __eq__(self, other):
        if not isinstance(other, LifeRegen):
            return NotImplemented
        return (self.constitution, self.skill20, self.life,
                self.maximum_life, self.credit) == \
            (other.constitution, other.skill20, other.life,
             other.maximum_life, other.credit)

    def __hash__(self):
        return hash((self.constitution, self.skill20, self.life,
                     self.maximum_life, self.credit))

    def interval(self):
        return regen_interval_seconds(self.constitution, self.skill20)

    def _apply_heal(self, healed):
        if self.maximum_life is not None:
            room = max(0, self.maximum_life - self.life)
            healed = min(healed, room)
            if healed == 0:
                self.credit = 0.0
                return 0
        self.life += healed
        return healed

    def advance(self, elapsed_game_seconds):
        """Credit idle elapsed game time; return LIFE actually healed."""
        if elapsed_game_seconds < 0:
            raise ValueError('elapsed game seconds must not be negative')
        interval = self.interval()
        if interval is None or interval <= 0:
            return 0
        self.credit += elapsed_game_seconds
        healed = int(self.credit // interval)
        if healed <= 0:
            return 0
        self.credit -= healed * interval
        return self._apply_heal(healed)

    def advance_rest_seconds(self, elapsed_game_seconds):
        """Credit accelerated-rest time in native ~120s world ticks.

        Each tick adds REST_TICK_SECONDS of pending elapsed; reaching the
        divisor heals pending//interval and discards the remainder.
        """
        if elapsed_game_seconds < 0:
            raise ValueError('elapsed game seconds must not be negative')
        interval = self.interval()
        if interval is None or interval <= 0:
            return 0
        healed = 0
        ticks = int(elapsed_game_seconds // REST_TICK_SECONDS)
        for _ in range(ticks):
            self.credit += REST_TICK_SECONDS
            if self.credit >= interval:
                healed += int(self.credit // interval)
                self.credit = 0.0
        self.credit += elapsed_game_seconds - ticks * REST_TICK_SECONDS
        return self._apply_heal(healed)

    def advance_rest_hours(self, hours):
        """Credit a port rest of whole hours under the native tick model."""
        if hours < 0:
            raise ValueError('rest hours must not be negative')
        return self.advance_rest_seconds(hours * 3600.0)
