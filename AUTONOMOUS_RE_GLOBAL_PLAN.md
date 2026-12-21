# Autonomous RE global plan - 2026-12-21 - Iteration 2794

**RE-C616 r3 accepted (2792-2794): class 5 tests attention and worn ammo follows a header-3 relocation only - both decided by pre-registered native loads and carried in the port; RE-C616 r4, the final interval, decides the one remaining same-mechanism residue - why worn companion 918 followed class-5 742.**
[Review r3](reviews/review-RE-C616-r3.md) · [r3 plan](reviews/archive/RE-C616/task-plan-r3.md) · [r3 reports](reviews/archive/RE-C616/iteration-reports-r3.md) · [Revision](reviews/archive/RE-C616/revision-r3-to-r4.json).
2792 scanned the corpus and retained resaves offline and
pre-registered three discriminating loads. 2793 decided them:
742 (header 5) returned at displayed attention 1 - class 5 tests
attention, and the port gate now covers 11/12/13/14 ->
constitution, 3/4 -> dexterity, 5 -> attention; worn ammo 919
(header 10) has no own rule at displayed dexterity 1 and follows
its header-3 weapon's relocation event, which the port now
implements with header-3 scope. 2794 showed the follow is
header-3-specific: a header-4 relocation left 919/920/921 worn,
so no general companion rule is supported. One discrepancy
remains on the class-5 load: native worn losses were [742, 918],
the port drops only [742]; the header-8 companion 918 followed
742 for a cause not yet decided. PORT_ONLY limits stay on the
port side; G3 PARTIAL.

## Current strategy

**RE-C616 r4/G3 - [deciding the header-8 companion dependency (918 on 742)](AUTONOMOUS_RE_TASK_PLAN.md).**
Cycle baseline 2786, review baseline 2794, N=2 (the hard maximum
leaves exactly two starts after 8 consumed), first possible start
2795; starts 2787-2794 preserved. Decide why worn companion 918
(header 8, no requirement block) followed class-5 742 to the
backpack natively while the port leaves it worn: offline scan for
any already-discriminating worn-918 case, then pre-registered
discriminating crafted loads on the slot2 route (742 pre-bagged,
918 worn, sheet attention 0; attention-high control keeping both)
decided by menu-save RAW groups. Port correction only for what
the decision indicates - if event-bound, worn header-8 follows a
relocated header-5 record, scope the measured pair only - pinned
to native total worn-group losses, saved_gate/hero_card consumers
green in the same pass. Stop rule: at most two starts, then the
cycle closes at the r4 review with G3 PARTIAL in every outcome -
no third start, no live-memory escalation, no repeated UI hunt,
no re-opened static search (trigger time stays a named boundary;
classes 9/15/17 and header 8 beyond 918 stay unmeasured). Runtime
scope is derived afresh from AGENTS.md and the live STATE mode at
begin. RE-C616 r3 spent 2792-2794 (offline scan + pre-registration;
class-5 attention and header-3 ammo follow decided and ported;
header-4 negative). Review and reporting gates apply; C8 stays parked.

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
| G3 | Inventory, equipment and trade | Journey ownership/detail, bounded transactions, RL_5 read-only saved records, saved owner-item transfer between worn/backpack persisted through a validated reread, paired-side swap of a worn accessory pair through the saved view, saved worn effect rows and totals, the loaded hero sheet in the saved view with load-time-gated totals, gated-record exclusion observed on a crafted copy, exact modified-world sheet/priority acceptance, candidate wear directories, load-time relocation of gated worn records to the backpack in memory following the explicit template constitution requirement (native dword 7/8/9 triple decides both gates; group gate corrected), group packer applying the header-4 weapon's explicit dexterity requirement (702 relocated at displayed dexterity 2 while clothing stayed worn; class-bound explicit requirement, port gate extended and pinned to RAW groups), header-11 clothing gated by constitution (265 relocated at displayed constitution 3; port gate covers 11/12/14), header-13 clothing gated by constitution and header-3 by dexterity (330 relocated at displayed constitution 5, 713 at displayed dexterity 1; port gate covers 11/12/13/14 and 3/4), static route completed in both modules without identifying the wear-check routine, trigger-time membership bounded out of the native UI by the plan's stop rule | The header-10 ammo dependency (919 followed its gated weapon natively while the port leaves it worn; cause undecided - weapon dependency, own header-10 rule, or worn-group effect), attention measured only on class 12 (classes 5/16 rest on that inference), classes 8/9/15/17 carrying no requirement block, strength/wisdom/intellect classes never worn-observed, load-time vs save-time relocation unobserved in memory, equip/use beyond the measured transfer/swap, a reachable paired-cell refusal, paired-cell semantics for the player and native reload comparison; worn set → active wear profile unproved |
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
