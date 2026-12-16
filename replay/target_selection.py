"""AI target selection (FUN_1401ab74) over recovered candidate lists.

Structures, from the Server.dll full disassembly
(evidence/native-server-full-disassembly-20260916.txt):

Actor candidate list - count at actor+0x2658, capacity at actor+0x265c
(0x100, set by the actor initializer at 140192ce), entries of 0x10 bytes
at actor+0x1658 (1401ad34 ``addl $0x10``). The array is the +0x1c field
of the sub-object at actor+0x163c, appended by FUN_14037048 (sole caller
1401b738, the render/update pass): it walks the world actor registry and
SKIPS the source actor itself (1403713a: registry index == source+0x4),
skips actors whose (flags_14 & 0x3e) != 2, +0x150 != 0 or
*(+0x5e0)+0x244 != 0 (14037128-1403715f), computes dx/dy from the two
actors' +0x604/+0x608, the integer distance (dx*dx+dy*dy, fsqrt, fistp
with the truncating control word 0x0c00), gates on radius world+0x14,
switches on the actor kind (FUN_140224c4, jump table 0x14090194, 8 arms)
and stores four dwords per entry (index pre-doubled, so ``,8`` means
0x10):

    +0x1658  key   registry index of the candidate (the actor's key)
    +0x165c  f3    0 at eight append sites (14037284, 14037330, 140373e6,
                   1403748f, 14037546, 140375f2, 140376ae, 14037753);
                   1 only at 140377f5, the case-0 arm's second append,
                   reached when the first float test fails (140376fc),
                   distance <= this+0x18 (14037785) and FUN_14011d08
                   passes (140377b3). f3 = 1 withholds the score's +4.
    +0x1660  f2    integer distance
    +0x1664  f0    FUN_140378e8 result = relation grid
                   grid[arg1+0x150c][arg2+0x150c] (FUN_14016998)

Scratch array 0x140897a0 holds (score, actor) pairs, stride 8; count
0x14089fa0 (reset at picker entry, 1401ab8d); capacity 0x14089fa4 =
0x100 (stored at 1401d806); sorted by ``qsort(base, n, 8, 0x1401d83c)``
whose comparator returns ``b.score - a.score`` (descending). The picker
pops the head pair and returns its actor.

The earlier evidence line "hate-list picker +0x1658 stride8
count+0x2658" mixed the two arrays: the entry list is stride 0x10;
stride 8 belongs to the scratch pair array.

Picker (1401ab74-1401ae75), per entry i in [0, count):
    rec = registry[key]            (key in [0, world+0x256c), bitmap bit)
    reject if rec is null
    reject if (rec.flags_14 & 0x3e) != 2
    reject if rec.field_150 != 0
    reject if rec.field_14fc <= 0
    base = f0; if the hero query != -1 (see below):
        base = grid[rec.field_150c][hero_key]
    reject if base >= 2
    score = (key == actor+0x6d4 ? 0x1c - f2 : 0)
          + (key == actor+0x6d8 ? 8 : 0)
          - base + 2 - (f2 >> 1) + (f3 ? 0 : 4)
    append (score, rec) unless the scratch is full (0x100)
Sort descending by score and pop the head. count == 0 returns null
without entering the loop; an all-rejected list returns null too.

The FUN_140162e4 query is not a "previous target": its argument is
the string "hero" (0x1408dfb8), so the value is the hero's registry key
(-1 when absent). It runs unless actor+0xf28 == -1 and actor+0x654 == 0
(1401ab8d/1401ae76). The picker then feeds that key as the SECOND index
of the relation grid, while FUN_140378e8 indexes the same table with two
+0x150c values - the index types do not match and are unresolved.

Ties: the native qsort is not stable, so the order among equal scores
is unspecified there. This port keeps the list order among equal scores
(a modeled choice, not a proven native rule).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Sequence

SCRATCH_CAPACITY = 0x100


class MissingTargetInput(LookupError):
    """A previous target exists but the relation grid was not supplied."""


@dataclass(frozen=True)
class HateEntry:
    """One 0x10-byte candidate entry (fields in native order)."""

    key: int
    f3: int = 0      # +0x165c
    f2: int = 0      # +0x1660, integer distance from the builder
    f0: int = 0      # +0x1664, relation grid value from the builder


@dataclass(frozen=True)
class TargetRecord:
    """What the picker reads off the resolved world actor."""

    key: int
    actor: object = None       # model identity (e.g. 'hero')
    flags_14: int = 0
    field_150: int = 0
    field_14fc: int = 0
    field_150c: int = 0


@dataclass(frozen=True)
class TargetContext:
    """Picker-side actor state.

    current/previous: actor+0x6d4 / actor+0x6d8 (compared to the
    candidate key; their semantic roles are not established).
    hero_key: the FUN_140162e4 result for the literal "hero", -1 when
    absent. grid_score: FUN_14016998(world, x, y) for the relation
    table; required whenever hero_key != -1.
    """

    current: int | None = None
    previous: int | None = None
    hero_key: int = -1
    grid_score: Callable[[int, int], int] | None = None


@dataclass(frozen=True)
class Selection:
    """Outcome of one picker call.

    status: 'chosen' | 'missing-input' | 'proven-empty' | 'no-valid-target'
    (missing-input = the list source is not recovered; proven-empty = a
    known empty list; no-valid-target = entries existed, none passed).
    """

    status: str
    chosen_key: int | None = None
    chosen: TargetRecord | None = None
    rejected: tuple = ()      # ((key, reason), ...) in list order
    scored: tuple = ()        # ((key, score), ...) in list order


def score_entry(entry: HateEntry, context: TargetContext,
                record: TargetRecord) -> int | None:
    """Final score for one candidate, or None when it is rejected.

    Exact order of FUN_1401ab74: the base (f0, or the relation grid
    when a previous target exists) is rejected at >= 2; then the
    +0x6d4 / +0x6d8 bonuses, -base, +2, -distance/2 (arithmetic
    shift), +4 for a zero f3.
    """
    base = entry.f0
    if context.hero_key != -1:
        if context.grid_score is None:
            raise MissingTargetInput(
                'hero_key exists but no grid_score was supplied')
        base = context.grid_score(record.field_150c, context.hero_key)
    if base >= 2:
        return None
    score = 0
    if context.current is not None and entry.key == context.current:
        score = 0x1C - entry.f2
    if context.previous is not None and entry.key == context.previous:
        score += 8
    score -= base
    score += 2
    score -= entry.f2 >> 1
    if entry.f3 == 0:
        score += 4
    return score


def select_target(entries: Sequence[HateEntry] | None,
                  context: TargetContext | None = None,
                  resolve: Callable[[int], TargetRecord | None] | None = None
                  ) -> Selection:
    """Port of FUN_1401ab74: filter, score, sort descending, pop head."""
    context = context or TargetContext()
    if entries is None:
        return Selection('missing-input')
    if resolve is None:
        resolve = lambda key: None  # noqa: E731
    if not entries:
        return Selection('proven-empty')
    rejected = []
    scored = []
    for entry in entries:
        record = resolve(entry.key)
        if record is None:
            rejected.append((entry.key, 'unresolved'))
            continue
        if (record.flags_14 & 0x3E) != 2:
            rejected.append((entry.key, 'flags-14'))
            continue
        if record.field_150 != 0:
            rejected.append((entry.key, 'field-150'))
            continue
        if record.field_14fc <= 0:
            rejected.append((entry.key, 'field-14fc'))
            continue
        score = score_entry(entry, context, record)
        if score is None:
            rejected.append((entry.key, 'score'))
            continue
        if len(scored) >= SCRATCH_CAPACITY:
            rejected.append((entry.key, 'full'))
            continue
        scored.append((entry.key, score, record))
    if not scored:
        return Selection('no-valid-target', rejected=tuple(rejected))
    # qsort descending by score; equal scores keep list order here.
    ordered = sorted(scored, key=lambda item: -item[1])
    head = ordered[0]
    return Selection('chosen', chosen_key=head[0], chosen=head[2],
                     rejected=tuple(rejected),
                     scored=tuple((k, s) for k, s, _ in scored))
