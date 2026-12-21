# Autonomous RE global plan - 2026-12-21 - Iteration 2786

**RE-C615 closed partial at two starts (2785-2786), r1 acceptance met; RE-C616 binds both wear checks to their native code.**
[Review r1](reviews/review-RE-C615-r1.md) · [Closure](reviews/archive/RE-C615/closure.json) · [r1 plan](reviews/archive/RE-C615/task-plan-r1.md).
The worn set's template requirements hold one meaningful
non-constitution value (weapon 702 dexterity 13); one native load at
displayed dexterity 2 menu-saved 702 to the backpack while clothing
stayed worn, so the group check is a per-item explicit requirement
with a class-bound stat (clothing constitution, header-4 weapon
dexterity) and the port gate was extended to match. The trigger-time
session found no readable backpack view in the native UI and stopped
per the plan's stop rule; in-memory membership between load and save
stays unobserved. PORT_ONLY limits stay on the port side; G3 PARTIAL.

## Current strategy

**RE-C616 r1/G3 - [binding the two wear checks to their native code, and completing the class scope](AUTONOMOUS_RE_TASK_PLAN.md).**
Cycle baseline 2786, review baseline 2786, N=3, first possible start 2787.
Offline-first: enumerate every wearable template class and its >1
requirement stats from the item-stats population, then locate the
native routines behind the sheet-effect gate and the group packer on
the supported static route and read their call sites (load routine vs
save-pack routine decides trigger time without UI archaeology). A
native probe follows only for an enumerated class with a distinct >1
requirement and a supported crafted-save placement. Port correction
only if the code or a probe contradicts it; relocation test and
saved_gate/hero_card consumers verified in the same pass. Stop rule:
unidentifiable routines and no enumerated class needing a probe close
the question as a boundary - no repeated UI membership hunt, no
live-memory escalation. Runtime scope is derived afresh from AGENTS.md
and the live STATE mode at begin.
RE-C615 closed partial at two starts: 2785 measured weapon 702's
dexterity requirement in the group packer and extended the port gate
by class-bound stat, 2786 bounded trigger-time membership out of the
native UI per the stop rule. Review and reporting gates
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
| G3 | Inventory, equipment and trade | Journey ownership/detail, bounded transactions, RL_5 read-only saved records, saved owner-item transfer between worn/backpack persisted through a validated reread, paired-side swap of a worn accessory pair through the saved view, saved worn effect rows and totals, the loaded hero sheet in the saved view with load-time-gated totals, gated-record exclusion observed on a crafted copy, exact modified-world sheet/priority acceptance, candidate wear directories, load-time relocation of gated worn records to the backpack in memory following the explicit template constitution requirement (native dword 7/8/9 triple decides both gates; group gate corrected), group packer applying the header-4 weapon's explicit dexterity requirement (702 relocated at displayed dexterity 2 while clothing stayed worn; class-bound explicit requirement, port gate extended and pinned to RAW groups), trigger-time membership bounded out of the native UI by the plan's stop rule | Native-code binding of both wear checks and class scope beyond the measured exemplars (other classes, a weapon's strength requirement unmeasured; load-time vs save-time relocation unobserved in memory), equip/use beyond the measured transfer/swap, a reachable paired-cell refusal, paired-cell semantics for the player and native reload comparison; worn set → active wear profile unproved |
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
