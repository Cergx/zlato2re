# Autonomous RE global plan — 2026-12-20 · Iteration 2763

**RE-C604 closed completed at two starts.** [Final review](reviews/review-RE-C604-r2.md).
The applied cast effect is now the native five-dword status record, aged by the
battle round clock, joined to the ported hero-card stat reader (the named
`resist_chopping` bonus) with the Training snapshot lifecycle. It remains a
deterministic hidden-Tk comparison of the PORT_ONLY projection.

## Current strategy

**RE-C605 r1/G4 — [the worn sheet and the live status record aggregate once, natively](AUTONOMOUS_RE_TASK_PLAN.md).**
Baseline and review baseline 2763, N=6, first possible start 2764. RE-C604 left
the worn-only and status-only totals as separate fields; separate sums are not
the native semantics when a status row is a REPLACE or RELATIVE row. RE-C605
computes the combined total from one `hero_card.effect_totals(worn,
status_records)` call over the real worn rows and the live records, keeps the
partial values as provenance, and checks replace/relative cases with synthetic
rows while the additive `0x450` case stays live. Prior limits stay: the live
round-3 removal is unobserved and the elapsed convention is the port's.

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
| G4 Travel, combat, quests and ending | Finite travel and quest handoffs, stepped RL_5 Training handover, shot feedback through the NPC response, conditional busy label, known self-cast debit, forecast movement endpoint and net cost, single-order completion, matched busy/quiet continuation, structural Training rollback, live status-record reader join with model expiry, bounded calculations and separate native observations | Combined worn+status aggregation, multi-record aging, connected progression and ending; RL_24/P55/Diary and C593 retaliation route parked |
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
