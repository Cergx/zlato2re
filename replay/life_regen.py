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
- Resting heals at 0.85x credit: the rest trace of the same hero shows
  356-364 game-second intervals against 303-309 idle. The mechanism inside
  the getter does not explain the direction (its x0.85 would speed healing),
  so the rest factor is applied to credited elapsed time empirically.

Measured intervals (game seconds per +1 LIFE, slot4 hero):
constitution 7 / skill20 2 -> 306; constitution 20 -> 228;
constitution 50 or 99 -> 168 (base cap 30); constitution 1 -> 342;
skill20 15 -> 114 (x0.5 branch); skill20 0 -> never.
"""
from __future__ import annotations

CONSTITUTION_DWORD = 1
SKILL20_DWORD = 31
BASE_CAP = 30
REST_CREDIT_FACTOR = 0.85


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
    def from_sheet(cls, dwords, life=0, maximum_life=None):
        return cls(dwords[CONSTITUTION_DWORD], dwords[SKILL20_DWORD],
                   life=life, maximum_life=maximum_life)

    def interval(self):
        return regen_interval_seconds(self.constitution, self.skill20)

    def advance(self, elapsed_game_seconds, resting=False):
        """Credit elapsed game time; return LIFE actually healed."""
        if elapsed_game_seconds < 0:
            raise ValueError('elapsed game seconds must not be negative')
        interval = self.interval()
        if interval is None or interval <= 0:
            return 0
        factor = REST_CREDIT_FACTOR if resting else 1.0
        self.credit += elapsed_game_seconds * factor
        healed = int(self.credit // interval)
        if healed <= 0:
            return 0
        self.credit -= healed * interval
        if self.maximum_life is not None:
            room = max(0, self.maximum_life - self.life)
            healed = min(healed, room)
            if healed == 0:
                self.credit = 0.0
                return 0
        self.life += healed
        return healed

    def advance_rest_hours(self, hours):
        """Credit a port rest of whole hours at the native rest factor."""
        if hours < 0:
            raise ValueError('rest hours must not be negative')
        return self.advance(hours * 3600.0, resting=True)
