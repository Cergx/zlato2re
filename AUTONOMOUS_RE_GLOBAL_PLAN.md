# Autonomous RE global plan - 2026-12-21 - Iteration 2789

**RE-C616 r1 accepted in part (2787-2789): enumeration and the class-11 probe landed; RE-C616 r2 completes the code binding and the class scope in the same cycle.**
[Review r1](reviews/review-RE-C616-r1.md) · [r1 plan](reviews/archive/RE-C616/task-plan-r1.md) · [r1 reports](reviews/archive/RE-C616/iteration-reports-r1.md) · [Revision](reviews/archive/RE-C616/revision-r1-to-r2.json).
Enumerating all 1848 wearable templates named class 11
(constitution) and class 3 (dexterity) as the unmeasured probes;
one native load at displayed constitution 3 returned header-11
record 265 to the backpack, so the group check covers 11/12/14 and
the port gate was corrected. The Server static pass located the
BT_HERO save writer and slot loader but not the wear-check routine
(Client.dll unsearched); trigger time is bounded, not bound. Header
13 (constitution on all 40 templates) and class 3 (dexterity on
26/42) remain enumerated but unmeasured and ungated in the port.
PORT_ONLY limits stay on the port side; G3 PARTIAL.

## Current strategy

**RE-C616 r2/G3 - [completing the code binding and the class scope (headers 13 and 3)](AUTONOMOUS_RE_TASK_PLAN.md).**
Cycle baseline 2786, review baseline 2789, N=3, first possible start 2790;
starts 2787-2789 preserved. Complete the static route r1 left
half-run: examine the Server sharing-function callers from 2789 for
the wear check, then a targeted Client.dll search; a recovered
routine + call site decides trigger time and may supply the
class/stat table. Probe only what code leaves open: locate class-3
/ header-13 placements in the authoritative Saves corpus offline,
then one crafted native load (sheet dexterity 0 / constitution 1,
702/265 controls) decides each placed class by menu-save RAW
groups. Port correction only for classes a probe or the code gates;
relocation test and saved_gate/hero_card consumers verified in the
same pass. Stop rule: no routine in either module and no placement
closes the cycle at the r2 review with boundaries named - no
live-memory escalation, no repeated UI hunt. Runtime scope is
derived afresh from AGENTS.md and the live STATE mode at begin.
RE-C615 closed partial at two starts (2785-2786); RE-C616 r1 spent
2787-2789 (enumeration, class-11 probe + port correction, bounded
Server static pass). Review and reporting gates apply; C8 stays
parked.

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
| G3 | Inventory, equipment and trade | Journey ownership/detail, bounded transactions, RL_5 read-only saved records, saved owner-item transfer between worn/backpack persisted through a validated reread, paired-side swap of a worn accessory pair through the saved view, saved worn effect rows and totals, the loaded hero sheet in the saved view with load-time-gated totals, gated-record exclusion observed on a crafted copy, exact modified-world sheet/priority acceptance, candidate wear directories, load-time relocation of gated worn records to the backpack in memory following the explicit template constitution requirement (native dword 7/8/9 triple decides both gates; group gate corrected), group packer applying the header-4 weapon's explicit dexterity requirement (702 relocated at displayed dexterity 2 while clothing stayed worn; class-bound explicit requirement, port gate extended and pinned to RAW groups), header-11 clothing gated by constitution (265 relocated at displayed constitution 3; port gate covers 11/12/14), trigger-time membership bounded out of the native UI by the plan's stop rule | Native-code binding of both wear checks (BT_HERO writer/loader located on Server; wear-check routine unidentified, Client.dll unsearched) and class scope beyond the measured exemplars (class 3 dexterity and header 13 constitution enumerated but unmeasured, port gates neither; other classes and a weapon's strength requirement unmeasured; load-time vs save-time relocation unobserved in memory), equip/use beyond the measured transfer/swap, a reachable paired-cell refusal, paired-cell semantics for the player and native reload comparison; worn set → active wear profile unproved |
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
