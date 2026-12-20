# Autonomous RE global plan - 2026-12-21 - Iteration 2780

**RE-C612 closed completed at two starts (2778, 2779); RE-C613 targets the load-time wear-gate relocation.**
[Review r2](reviews/review-RE-C612-r2.md) · [Closure](reviews/archive/RE-C612/closure.json) · [r2 plan](reviews/archive/RE-C612/task-plan-r2.md).
The saved owner-item view reports the hero sheet the save would load from ONE
`hero_card(world)` read (maximum LIFE/ENERGY/AP, AC, capacity, immunities,
named bonuses, effect totals), excludes load-time-gated records from the worn
totals, marks a gated record and keeps the raw container order, with unchanged
working-copy bytes in both sizes. The r2 acceptance made the modified-world
summary exact both ways, the worn totals equal to the card, the priority
consumer equal to an independent `native_priority` (62 crafted / 63 admitted)
and removed the silent raw fallback. PORT_ONLY limits stay: value-level hidden
Tk, one admitted save fixture, no native reload comparison, G3 PARTIAL.

## Current strategy

**RE-C613 r2/G3 - [the load-time wear contradiction is pinned](AUTONOMOUS_RE_TASK_PLAN.md).**
Cycle baseline 2779, review baseline 2780, N=3, first possible start 2781.
The load path now relocates gated clothing to the backpack in memory (worn
order, wallet/worn delegate, file untouched; admitted control 10/124), and two
of the three pinned native re-saves match. At constitution 12 the native
re-save appended 297 while the port appends 381 - the `ac_con_remeasure` frame
set says the opposite of that save at the same displayed con 12. r2 pins the
contradiction as a fixture-backed test and bounds the attribution from
retained data only; the gate is unchanged without a new native measurement.
RE-C612
closed completed at two starts: r1 observed the exclusion end to end and r2
made the acceptance exact (summary both ways, card totals, priority consumer
62/63, admitted control, no silent fallback). Review and reporting gates
apply; C8 stays parked.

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
| G3 | Inventory, equipment and trade | Journey ownership/detail, bounded transactions, RL_5 read-only saved records, saved owner-item transfer between worn/backpack persisted through a validated reread, paired-side swap of a worn accessory pair through the saved view, saved worn effect rows and totals, the loaded hero sheet in the saved view with load-time-gated totals, gated-record exclusion observed on a crafted copy, exact modified-world sheet/priority acceptance, and candidate wear directories | Load-time relocation of gated worn records to the backpack (native re-saves pinned), equip/use beyond the measured transfer/swap, a reachable paired-cell refusal, paired-cell semantics for the player and native reload comparison; worn set → active wear profile unproved |
| G4 Travel, combat, quests and ending | Finite travel and quest handoffs, stepped RL_5 Training handover, shot feedback through the NPC response, conditional busy label, known self-cast debit, forecast movement endpoint and net cost, single-order completion, matched busy/quiet continuation, structural Training rollback, live status-record reader join with observed expiry and two live records, single-call combined worn+status aggregation with hand-pinned multi-record aging, bounded calculations and separate native observations, save-clock combined aggregation | An older live record removed while a newer one repacks, product-level clock-gated rows, connected progression and ending; RL_24/P55/Diary and C593 retaliation route parked |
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
