# Autonomous RE global plan - 2026-12-21 - Iteration 2781

**RE-C613 closed partial at two starts (2780, 2781); RE-C614 targets the native discrimination at displayed constitution 12.**
[Review r2](reviews/review-RE-C613-r2.md) · [Closure](reviews/archive/RE-C613/closure.json) · [r2 plan](reviews/archive/RE-C613/task-plan-r2.md).
The load path relocates gated clothing to the backpack in memory (worn order;
wallet/worn delegate; the save file is never rewritten; admitted control
10 worn / 124 backpack), and crafted frames at sheet dword 1 = 7/9 match the
retained native re-saves (`[297, 381]`, `[]`). At dword 8 (displayed
constitution 12) the port appends 381 while the retained native re-save
appended 297, and the `ac_con_remeasure` frame set says the opposite of that
save at the same displayed 12. r2 pinned both sides in the tests and bounded
the attribution from retained data: level 20, 10 worn, displayed 12/12,
words 7/8, offset 5; the retained data cannot discriminate which experiment
is wrong, so the gate is unchanged and the port may relocate the wrong
reference at con 12. PORT_ONLY limits stay on the port side; G3 PARTIAL.

## Current strategy

**RE-C614 r1/G3 - [one native load at displayed con 12 decides 297 vs 381](AUTONOMOUS_RE_TASK_PLAN.md).**
Cycle baseline 2781, review baseline 2781, N=4, first possible start 2782.
One native load of the crafted sheet-dword-8 save in the disposable runtime,
observed both ways on the same load: the sheet frame's numeric fingerprint
(displayed con/dex/int, resists, AC, LIFE - distinguishing 297's int+2 row
from 381's dex+2 row and resist intrinsics), then a menu-save read back by
ordered groups, with dword 7/9 controls if the route allows. That pair
discriminates attribution from trigger-time/staging; then the minimal gate
correction if indicated (or the destination record marked superseded), the
relocation test re-pinned to the single native expectation, and the
saved_gate/hero_card consumers verified in the same pass. Runtime scope is
derived afresh from AGENTS.md and the live STATE mode at begin, not inherited
from r2's offline-only limit. RE-C613 closed partial at two starts: r1
landed the in-memory relocation (2 of 3 native re-saves match) and r2 pinned
and bounded the dword-8 contradiction. Review and reporting gates apply;
C8 stays parked.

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
| G3 | Inventory, equipment and trade | Journey ownership/detail, bounded transactions, RL_5 read-only saved records, saved owner-item transfer between worn/backpack persisted through a validated reread, paired-side swap of a worn accessory pair through the saved view, saved worn effect rows and totals, the loaded hero sheet in the saved view with load-time-gated totals, gated-record exclusion observed on a crafted copy, exact modified-world sheet/priority acceptance, candidate wear directories, load-time relocation of gated worn records to the backpack in memory (2 of 3 native re-saves match; dword-8 contradiction pinned and bounded) | Native discrimination at displayed constitution 12 (one same-load frame + re-save pair) and the resulting gate correction, equip/use beyond the measured transfer/swap, a reachable paired-cell refusal, paired-cell semantics for the player and native reload comparison; worn set → active wear profile unproved |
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
