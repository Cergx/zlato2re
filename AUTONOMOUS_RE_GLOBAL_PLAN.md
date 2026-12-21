# Autonomous RE global plan - 2026-12-21 - Iteration 2784

**RE-C614 closed partial at three starts (2782-2784), r1 acceptance met; RE-C615 settles the group check's scope and trigger time.**
[Review r1](reviews/review-RE-C614-r1.md) · [Closure](reviews/archive/RE-C614/closure.json) · [r1 plan](reviews/archive/RE-C614/task-plan-r1.md).
One native load at displayed constitution 12 decided 297 vs 381: the sheet
applies the effect gate (tail[10] + level//4) while the written save's
groups follow the explicit template constitution requirement (297: 13,
381: 12), fitting the dword 7/8/9 triple on both readouts. The port's
group relocation was corrected to the measured file rule
(`_group_gated_worn_mods`), the relocation test re-pinned with no
contradiction branch, and the saved_gate/hero_card consumers verified.
Trigger time inside load and requirement stats beyond constitution
(attention probed negative) remain unmeasured. PORT_ONLY limits stay on
the port side; G3 PARTIAL.

## Current strategy

**RE-C615 r1/G3 - [the group check's scope and trigger time: which stats, and load or save](AUTONOMOUS_RE_TASK_PLAN.md).**
Cycle baseline 2784, review baseline 2784, N=3, first possible start 2785.
Other-stat probes on the demonstrated crafted-save route (each non-zero
template requirement stat of 297/381 besides constitution/attention
zeroed at dword 9, menu-save RAW group readback) and one trigger-time
session (native inventory membership right after load, before any save,
differential dword 8 vs 9) with an explicit stop rule if membership is
not readable. Port correction only if an observation indicates one
(multi-stat gate or save-time relocation); relocation test re-pinned and
saved_gate/hero_card consumers verified in the same pass. Runtime scope
is derived afresh from AGENTS.md and the live STATE mode at begin.
RE-C614 closed partial at three starts: 2782 pre-registered offline
after the then-current session blocked native launches, 2783 decided
297 vs 381 on one load and corrected the group gate, 2784 completed the
7/8/9 triple and bounded attention out. Review and reporting gates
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
| G3 | Inventory, equipment and trade | Journey ownership/detail, bounded transactions, RL_5 read-only saved records, saved owner-item transfer between worn/backpack persisted through a validated reread, paired-side swap of a worn accessory pair through the saved view, saved worn effect rows and totals, the loaded hero sheet in the saved view with load-time-gated totals, gated-record exclusion observed on a crafted copy, exact modified-world sheet/priority acceptance, candidate wear directories, load-time relocation of gated worn records to the backpack in memory following the explicit template constitution requirement (native dword 7/8/9 triple decides both gates; group gate corrected) | Group-check scope and timing (other requirement stats; load-time vs save-time relocation), equip/use beyond the measured transfer/swap, a reachable paired-cell refusal, paired-cell semantics for the player and native reload comparison; worn set → active wear profile unproved |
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
