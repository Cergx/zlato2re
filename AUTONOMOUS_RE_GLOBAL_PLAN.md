# Autonomous RE global plan - 2026-12-21 - Iteration 2795

**RE-C616 closed PARTIAL at nine starts (2787-2795): the group packer's class/stat scope and both measured companion follows are decided natively and carried in the port, which now matches native TOTAL worn losses on every measured load; RE-C617 decides the one remaining same-mechanism question - whether relocation happens at load or at save-pack.**
[Review r4](reviews/review-RE-C616-r4.md) · [final plan](reviews/archive/RE-C616/task-plan-r4.md) · [reports](reviews/archive/RE-C616/iteration-reports.md) · [Closure](reviews/archive/RE-C616/closure.json).
2795 decided the last r4 residue with two pre-registered native
loads on the slot2 route (RAW groups, world clocks verified):
742 pre-bagged with 918 worn at sheet attention 0 left 918 worn
(649b9a1f), and the attention-20 control kept both (2045f721) -
so 918 follows class-5 742's relocation EVENT, not an own
header-8 rule, and the port gained the measured header-8-on-
header-5 follow (scope: that pair only; 2794 refuted a general
companion rule for header 4). With 2787-2794 this completes the
class model as measured: 11/12/13/14 -> constitution, 3/4 ->
dexterity, 5 -> attention, header-10 ammo following header-3
relocations only. The tenth cycle start was deliberately
unspent at r4 acceptance. PORT_ONLY limits stay on the port
side; G3 PARTIAL (trigger time, exemplar-based class model,
classes 9/15/17 and header 8 beyond 918 unmeasured).

## Current strategy

**RE-C617 r1/G3 - [deciding the relocation trigger time: load vs save-pack](AUTONOMOUS_RE_TASK_PLAN.md).**
Cycle baseline 2795, review baseline 2795, N=3 (shorter bounded
interval: one pre-registered discrimination pass on a
demonstrated route, conditional correction merged into the same
pass; review early on acceptance), first possible start 2796.
The port relocates gated worn records in memory at load (2780),
matching every measured end readout (written-save RAW groups),
but the retained dword-8 native record (2783) has the sheet
APPLYING the group-dropped 297's effect row after load while the
written save holds 297 in the backpack - so the native
in-memory worn membership between load and save, and which worn
effects the hero carries during play after such a load, is still
unobserved, and the port may strip gated effects too early.
Decide it with the 2783 sheet-effect fingerprint captured after
load and BEFORE any menu-save at a pre-registered setting where
the group gate and the effect gate disagree by construction;
menu-save RAW groups then confirm the file side. Correct only
what is decided: save-pack timing -> port keeps written groups
in memory at load and packs gated records out on write;
load-time exclusion on the sheet -> port model stands, boundary
closed as decided. Stop rule: if no setting separates the
checks before save, record the blocker verbatim and close it as
a boundary this cycle - no debugger/memory escalation, no
repeated static search (2790 negative stands), no renewed UI
panel hunt (2786 stands). Runtime scope derives afresh from
AGENTS.md and the live STATE mode at begin. RE-C616 closed
PARTIAL at 9/10 starts (2787-2795); review and reporting gates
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
| G3 | Inventory, equipment and trade | Journey ownership/detail, bounded transactions, RL_5 read-only saved records, saved owner-item transfer between worn/backpack persisted through a validated reread, paired-side swap of a worn accessory pair through the saved view, saved worn effect rows and totals, the loaded hero sheet in the saved view with load-time-gated totals, gated-record exclusion observed on a crafted copy, exact modified-world sheet/priority acceptance, candidate wear directories, load-time relocation of gated worn records to the backpack in memory following the explicit template constitution requirement (native dword 7/8/9 triple decides both gates; group gate corrected), group packer applying the header-4 weapon's explicit dexterity requirement (702 relocated at displayed dexterity 2 while clothing stayed worn; class-bound explicit requirement, port gate extended and pinned to RAW groups), header-11 clothing gated by constitution (265 relocated at displayed constitution 3; port gate covers 11/12/14), header-13 clothing gated by constitution and header-3 by dexterity (330 relocated at displayed constitution 5, 713 at displayed dexterity 1; port gate covers 11/12/13/14 and 3/4), class-5 attention (742 returned at displayed attention 1) with worn header-10 ammo following a header-3 relocation only (919 event-bound follow; header-4 relocation leaves ammo worn, 2794) and worn header-8 companion 918 following a header-5 relocation event only (2795: 918 stays worn when 742 is pre-bagged, both kept at high attention; port carries both measured follows, no general companion rule) - port TOTAL worn losses equal native on every measured load, static route completed in both modules without identifying the wear-check routine, trigger-time membership bounded out of the native UI by the plan's stop rule | Relocation timing inside load (port relocates in memory at load; native sheet at dword 8 applies the group-dropped 297's effect after load, so load-vs-save-pack timing and post-load worn effects stay unobserved - selected for RE-C617), exemplar-based class model (packer code not recovered; class 16 rests on the sentinel word plus the class-5 measurement), classes 9/15/17 and header 8 beyond 918, strength/wisdom/intellect classes never worn-observed, equip/use beyond the measured transfer/swap, a reachable paired-cell refusal, paired-cell semantics for the player and native reload comparison; worn set → active wear profile unproved |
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
