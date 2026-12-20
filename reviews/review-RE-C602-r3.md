# RE-C602 · 2026-12-20 · r3 interval review

**Verdict: accept r3's observations and close RE-C602 as `completed` at the
recorded sample level.** All five r3 plan items are covered by two starts
(2759-2760) with honest limits: the spellbook selector is a real registered
control, entries 1 and 3 execute as themselves, entry 2 is an explicit refusal
with the selection kept, the busy refusal on a selected admitted entry is inert
with a matched quiet NPC turn, and the executed selected cast changes only its
projected fields. The outcome is achieved; no further test-only variant is
prescribed, and the next cycle takes up the applied cast effect.

## Accounting

- Cycle RE-C602: baseline **2753** preserved; **seven** unique starts counted
  (2754-2760); hard maximum 10, **three** starts remain unused.
- This interval: review baseline **2758**, **N=5**, two starts **2759, 2760**,
  both `completed`. Late-recorded starts 2755 and 2760 are counted once each.
- No failed, interrupted, research-only or unfinished start. Revision ranges:
  r1 2754-2755, r2 2756-2758, r3 2759-2760.

## Per-iteration verdicts

### [2759](../evidence/rl5-spellbook-selector-20261220.json) - accept

The cast control now owns a Listbox selector whose values equal the loaded
save's ordered entries `[dark_boiling_blood, dark_control_last,
elem_brick_wall]` with initial selection `[0]`, driven through its registered
`<<ListboxSelect>>` event rather than internal state. At both sizes entry 1
executes exactly its projection ([50,38]->[37,18], LIFE 80->60, selection
[1]); entry 2 is refused `unaffordable` with the full sample unchanged and the
selection kept on [1]; entry 3 selected directly executes
([37,18]->[32,8], LIFE delta 0, selection wraps to [0]); a fresh Training
session restarts at [0]. The 2756 "selector absent" assertion was replaced by
the actual values - new behavior, not a weakened check.

Qualification: withdrawn-viewer, value-level, PORT_ONLY. Entry 3's declared
effect is reported only through pools/LIFE/mirror/index - no consumer state
shows the effect itself (see the next outcome). Entry 2 never executes.

### [2760](../evidence/rl5-selected-busy-and-isolation-20261220.json) - accept with qualification

During an NPC turn, entry 3 is selected through the event while its projection
admits a cast; the Cast refusal at callback entry keeps the selection on [2]
and leaves the complete sample (pools, LIFE, alive, mirror, index, round,
current, positions, cell, pending, `rng`, `arm_rng`) unchanged. The NPC turn
completes normally (5 ordered events, not cancelled, hero in round 2) and the
returned sample, ordered events and turn summary equal the quiet run.
Afterwards entry 1 is selected and cast: idle ticks are inert, and the cast
changes exactly pools [50,38]->[37,18], LIFE 35->26, mirror and index, with
owner, round, positions, cell, pending, alive, `rng` and `arm_rng` equal.

Qualification: the 2760 start was recorded late after the work - the third
late start of the session (2753, 2755, 2760). This is a repeated process
defect, counted once; it does not change the product verdict. No valid no-cast
control exists (a run without the cast diverges in AP/turn structure), so
isolation rests on consecutive samples. Value-level sampling: a post-callback
tick can repaint the NPC stage over a refusal (observed in 2758).

## Corrections

- None new for this interval. 2757's busy attempt at index 1 (the refused
  entry) remains corrected by 2758.
- The late-start record in 2760 is a process correction, not an evidence
  correction.

## Limits

- Every result is a deterministic hidden-Tk value comparison of the
  PORT_ONLY projection, which shares `resolve_entry_cast` with the product:
  this is a wiring proof, not independent spell math, a native draw or a
  native turn.
- Entry 2 (`dark_control_last`) was never executed; it stays an explicit
  refusal unless its own projection admits it. No pool edits were made to
  force it.
- No valid no-cast control; one admitted save fixture; no pixel capture; the
  selector is exercised at both client sizes only.

## Cycle outcome

`completed` for the r3 target "choose a spellbook entry and cast it as itself"
at the recorded sample level. G4 remains PARTIAL: per-entry cast effects,
connected progression and the ending, and native draw/turn comparison remain
open. No native contract, general spellbook support or save persistence is
claimed.

## Next coherent outcome

**RE-C603 r1/G4, N=6, review baseline 2760: apply an executed cast's effect,
not only its pools.** `spell_cast_projection` returns only
`cast/reason/idspec/ep_cost/ap_cost/delta/caster_*/target_life`, and
`run_demo_cast` applies only pools/LIFE; the resolver's `effect_row`,
`side_row` and `result_flags` (magic_cost `_append_row`, `IDSPEC_BUFF`
families) never reach the consumer. For `elem_brick_wall` a cast therefore
reports success while no declared effect exists in the consumer state.
Reproduce that first, carry the effect fields into the shared state, apply
them through an effect ledger, and verify their lifecycle (Training off,
re-entry, ticks) without weakening the existing refusal and isolation checks.
