# Autonomous RE global plan — 2026-12-20 · Iteration 2762

**RE-C603 closed completed at one start.** [Final review](reviews/review-RE-C603-r1.md).
An executed cast's declared effect row now reaches the consumer as a
copy-on-write record with the Training snapshot lifecycle, matched at both
sizes against the entry's independently loaded declaration. It remains a
deterministic hidden-Tk comparison of the PORT_ONLY projection, and at that
close the record was inert: nothing consumed its packed duration.

## Current strategy

**RE-C604 r2/G4 — [the live status record feeds the ported stat reader and expires](AUTONOMOUS_RE_TASK_PLAN.md).**
Baseline 2761 preserved, review baseline 2762, N=6, first possible start 2763.
Start 2762 entered the applied row into the native record model
(`status_append`), aged it by the round clock (`tick_timed_durations`) and
proved the live repack plus the model expiry. The r1 review
([review](reviews/review-RE-C604-r1.md)) corrected the reader boundary:
`hero_card` does consume status rows (`modifier_value`; id 19 =
`resist_chopping`), the RL_5 consumer just never joined them. r2 joins the live
record to that reader, shows the named bonus while alive and after the repack,
and its reversion at expiry - live at round 3 if the hero survives the second
NPC turn, otherwise at the recorded boundary with the real record. The
Training lifecycle, refusals and the matched busy/quiet turn stay unchanged.

This is a deterministic PORT_ONLY projection, not a native spellbook or
random draw. Leave last-AP killing shots unclaimed and C8 parked without
a sourced draw. Review and reporting gates apply. No pool edits make a
refused entry affordable; a refusal stays a boundary.

[One session](runs/night-autonomy-20261220/session.json), 2026-12-20
00:24:17Z–09:24:17Z, never extended. No game, DXWnd, visible windows,
desktop input/capture, legacy access or push. No game data, PNGs, dumps
or saves in commits. The [18 December queue](docs/NIGHT_QUEUE_2026-12-18.md)
ended under R10 with zero game sessions. Its [unmet wear dependencies](reviews/archive/RE-C597/task-plan-r1.md)
remain parked, not prerequisites for this consumer.

## System and blocker ledger — all milestones PARTIAL

| ID | Supported scope | Remaining boundary |
| --- | --- | --- |
| G1 Dialogue and effects | Bounded Kotar and Commander closes, re-entry and reward conservation in the port | General authored effects, owner and Journal continuity across play |
| G2 Start, movement and interaction | Calculated Journey speaker selection, moving refusal, approach, Kotar dialogue and travel to the priest | Uninterrupted walk and earned state across choices, integrated fresh start, occupancy and native comparison |
| G3 Inventory, equipment and trade | Journey ownership/detail, bounded transactions, RL_5 read-only saved records and candidate wear directories | Saved detail continuity, equip/use/transfer and persistence; worn set → active wear profile unproved |
| G4 Travel, combat, quests and ending | Finite travel and quest handoffs, stepped RL_5 Training handover, shot feedback through the NPC response, conditional busy label, known self-cast debit, forecast movement endpoint and net cost, single-order completion, matched busy/quiet continuation, structural Training rollback, bounded calculations and separate native observations | Per-entry cast effects, connected progression and ending; RL_24/P55/Diary and C593 retaliation route parked |
| G5 Save and load | Finite PORT_ONLY checkpoints, held refusal/retry and fresh readers for specific states | General world, actor, owner, script, quest and date restoration without loss or duplicate effects |
| G6 Presentation and fidelity | Resource-backed movement frames, resolved participant bodies and diagnostic markers; bounded UI and audio | Wear draw order, anchor and save changes in the final frame; participant ordering, occlusion and native comparison |

## Whole-project completion criteria

`project_complete:false`. Deliver a reproducibly runnable build from packaged
fresh start to ending. Movement, input, interaction, dialogue, inventory,
equipment, travel, combat, loot, trade, quests and save/load must work together.
Verify camera, rendering, UI and sound on those routes. Require a proven native
contract, port and observing regressions with reproducible comparisons, protected
inputs and owned cleanup. Distinguish calculated behavior, captured/admitted
cases, PORT_ONLY behavior and unknowns. A viewer, parser or fixture alone is not
a finished slice.

STATE owns facts and the sole NEXT; `AUTONOMOUS_RE_TASK_PLAN.md` owns cycle
scope. See `AUTONOMOUS_RE_LOOP.md` and the cycle workflow for gates. Consult
[history](docs/AUTONOMOUS_RE_GLOBAL_PLAN_HISTORY.md) selectively. The detailed
pre-compaction ledger, limits and corrections remain verbatim in
[the C594 archive](reviews/archive/RE-C594/global-plan.md).
