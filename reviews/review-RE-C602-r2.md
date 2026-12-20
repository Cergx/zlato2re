# RE-C602 · 2026-12-20 · r2 interval review

**Verdict: accept r2's recorded observations, but revise the approach
(`revise_approach`) instead of closing.** The per-entry chain is honest about
what it observed, yet the cycle's own title - every spellbook entry casts its
own projection - is not achieved: only the first entry executed, the second was
an explicit unaffordable refusal and the third was never cast because the Demo
Cast button always consumes the *next* entry and no selector exists. An
unaffordable entry therefore blocks every later entry for the rest of the
session. The missing piece is a player action (choose an entry), not another
assertion.

Baseline **2753** preserved, review baseline **2755**, N=6. Three starts in
this interval: **2756, 2757, 2758**, all `completed`. Five starts are counted in
the cycle (2754-2758); five remain in the hard maximum of 10. No late start in
this interval. 2755's late start was the prior interval's process defect.

## Per-iteration verdicts

### [2756](../evidence/rl5-per-entry-cast-chain-20261220.json) - accept with qualification

At 1280x720 and 1440x1040 the loaded save's ordered entries are
`[dark_boiling_blood, dark_control_last, elem_brick_wall]`, and the cast
control's subtree contains no backing or displayed selector rows (recorded
absence, checked, not assumed). Entry 1 as the first cast of a fresh session
executes exactly its projection: 13 EP/20 AP, LIFE 80->60, EP 37/AP 18, alive,
mirror (60,37,18), index 0->1, installed line naming it. Entry 2 refuses
`unaffordable` (53 EP/30 AP) with pools, LIFE, mirror, index, `rng` and
`arm_rng` unchanged. Entry 3 is unreachable (index stays 1) although executable
from the initial pools (5 EP/10 AP).

Qualification: the unreached entries are recorded only by a projection
computed from the current pools, never executed. The refusal is correctly
counted as a boundary, not a passed cast - but that boundary is the reason the
outcome is incomplete, not a reason to close.

### [2757](../evidence/rl5-entry-cast-isolation-20261220.json) - accept with a correction

Ten idle ticks leave the full sample unchanged. The executed
`dark_boiling_blood` cast changes exactly pools [50,38]->[37,18], LIFE 80->60,
mirror (60,37,18) and index 0->1; owner, round, positions, hero cell, pending,
alive, `rng` and `arm_rng` stay equal. The busy attempt keeps the choice with the
sample unchanged, and the NPC turn completes (5 ordered events, not cancelled,
hero in round 2) equal to the quiet run.

**Correction:** the busy attempt in this iteration ran at index 1 - the entry
the same run had just refused - not at the admitted entry. So it did not test a
busy refusal of an entry whose projection is admitted. 2758 corrects this. The
record's own limit (no valid no-cast control: a run without the cast diverges in
AP/turn structure) is honest and remains.

### [2758](../evidence/rl5-admitted-entry-busy-isolation-20261220.json) - accept

This is the correction: during the NPC turn at index 0 with the first entry's
projection admitted, the Cast callback's label at entry is the NPC-turn refusal
with the choice kept, and the complete sample (pools, LIFE, alive, mirror,
index, round, current, positions, cell, pending, `rng`, `arm_rng`) is equal
before and after the synchronous refusal. The NPC turn completes normally and
the busy run's returned sample, ordered events and turn summary equal the quiet
run. After the return the executed cast still changes only
pools/LIFE/mirror/index.

Qualification: a tick after the callback can repaint the NPC stage over the
refusal (observed at 1280x720, not at 1440x1040), so the refusal is read at
callback entry - a value-level read, not a settled visible state. No valid
no-cast control exists; isolation rests on the consecutive samples. Entry 3 is
still never executed.

## Cycle outcome

`partial` for r2 at the recorded sample level: one entry executed and matched,
one explicit refusal, one entry unreachable. All observations are
deterministic PORT_ONLY hidden-Tk value comparisons, not native turns or draws.
The cycle remains open (RE-C602, same ID, all five starts 2754-2758 preserved).

## Next coherent outcome

**RE-C602 r3/G4, N=5, review baseline 2758:** make the spellbook entry a real
player choice. Add a selector to the cast control listing the known entries,
select entry 3, and cast it as itself against its own projection; keep entry 1's
executed match and entry 2's explicit refusal with unchanged state and a kept
selection; extend the busy refusal and the executed-cast isolation to the
selected entry. Update the existing test's selector assertion from "absent" to
the actual values - honestly, as new behavior. Offline PORT_ONLY hidden Tk at
both sizes, same boundaries (no seeding, no pool editing to make entry 2
affordable, no spell-rule/cost/RNG changes). C8 stays parked.
