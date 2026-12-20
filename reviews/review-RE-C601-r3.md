# RE-C601 · 2026-12-20 · r3 final interval review

**Verdict: close RE-C601 `partial` at the ten-start hard maximum and select
RE-C602 r1/G4.** The r3 interval did what it planned in the hidden-Tk
PORT_ONLY RL_5 Training viewer: one accepted order runs once, a refused Cast
leaves the NPC turn to finish normally, and Training off rolls the movement
state back. The whole route is still a deterministic same-process
comparison of the ported projection, not native draws or native turns.
No extension: `status` reports `cycle_hard_max_reached` (10/10 counted
starts, 2744-2753), so `revise` is refused.

Baseline **2743**; ten completed reports **2744-2753**, none failed,
interrupted or unfinished. 2753's start was recorded after the work and is
counted once; that process defect was already flagged in r2. Review baseline
**2748**, N=5 spent.

## Per-iteration verdicts

### [2749](../evidence/rl5-single-order-completion-20261220.json) - accept, sample-level

One ground click after the cast produces one contiguous `walk_command` True
run, every AP change is a debit, the debits sum to the product's forecast
cost, and 20 post-settlement updates neither run nor debit. Checked in
[the test](../tests/test_skirmish_viewer_path.py#L9252-L9330): `_one_run`,
debit sum against `forecast['cost']`, and the 20 idle samples. Limit: the
journal samples once per Tk update, so two runs inside one update would be
invisible. It does not prove a single dispatch at the executor level.

### [2750](../evidence/rl5-uninterrupted-continuation-20261220.json) - accept the equality, qualify the "next legal cast"

Matched busy/quiet runs at both sizes give equal return state (round,
current actor), equal ordered NPC events, equal pools/LIFE/AP and an equal
next cast state and label, with no reset or re-entry. Excluding the
process-local turn id is legitimate for a cross-run comparison.
**Correction:** the report's "the next legal cast's resulting state" is
misleading - the second cast (`dark_control_last`) is refused as
unaffordable, so no second spell effect is compared. That refusal is itself
a useful continuation check, but it is not an executed cast.

### [2751](../evidence/rl5-structural-rollback-20261220.json) - accept, with the clock bounded

Read immediately after Training off and before the next update: the
movement snapshot diff is empty for every field except `_last_tick`; the
float position, occupancy, world control cell, combat object identity and
all combat fields are equal. The test asserts only that the clock phase
never rewinds below the snapshot and advances with the following update
([assertions](../tests/test_skirmish_viewer_path.py#L9418-L9432)). Treat it
as bounded, never as exact clock restoration. Only the cast-refusal path is
exercised.

### [2752](../evidence/rl5-reentry-fresh-cast-20261220.json) - accept as a wiring proof

After the refresh no stale walk, NPC turn, hero attack or walking flag
remains; re-entering Training restores the pre-Training pools [80,50,38]
and one cast matches `spell_cast_projection` computed from exactly those
inputs (13 EP / 20 AP, LIFE 80->60, EP 37, AP 18, mirror (60,37,18), index
0->1, installed line). This replaces the old check that repeated the cast's
own delta. Limit: the projection shares `resolve_entry_cast` with the
product, so it proves restored inputs, index, mirror and pools - not the
resolver's arithmetic; draw 0 is deterministic, not a native draw.

### [2753](../evidence/rl5-matched-continuation-full-state-20261220.json) - accept

The captured NPC turn keeps its token and run object, is not cancelled, its
run is closed and the slot is empty after normal completion; its five
ordered events equal the quiet branch. The idle `dark_control_last` cast is
refused with no sampled change, including both RNG states. The following
ground order is accepted, settles (73,81)->(73,82) for AP 38->35 with no
pending walk/NPC turn/hero attack, and every sampled field equals the quiet
branch before and after: owner, round, positions, pending work, choice,
LIFE/EP/AP, alive, mirror, `rng`, `arm_rng`, cell. Limits: turn id
excluded; one ground step; the second cast is refused.

**Qualification:** `token_same`/`run_same` are identity reads of the same
captured object. Normal completion rests on `slot_empty`, `run_closed` and
the event equality, not on those identity flags alone.

## Cycle outcome

`partial`. Supported in the withdrawn production viewer at 1280x720 and
1440x1040: exact forecast settlement and net cost of one order; one
contiguous running order with summed debits and no residual work;
busy/quiet equality through the next settled ground order; structural
rollback of movement, occupancy and combat; a re-entered cast matching an
independent projection. The r3 plan's item 4 also asked for the backing and
displayed selector rows/selection, and no r3 iteration recorded them as
present or explicitly absent - that remains open, as does the r2 gap
(clipped control/result bounds beyond layout, finish caught inside the
callback). Feedback through the NPC announcement and the promised return on
a potentially lethal turn were not addressed here. G4 stays PARTIAL.

## Next coherent outcome

**RE-C602 r1/G4, N=6, baseline 2753:** keep the hero's shot result visible
through the NPC response, and make a busy refusal name a possible defeat
instead of promising control that may not return. Same withdrawn viewer,
both sizes, busy/quiet equality retained. Offline PORT_ONLY; no native
parity, general spellbook or save-persistence claim. C8 stays parked.
