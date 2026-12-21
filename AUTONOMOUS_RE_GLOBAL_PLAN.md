# Autonomous RE global plan - 2026-12-21 - Iteration 2796

**RE-C617 closed PARTIAL at one start (2796): the pre-registered control proved the native sheet's effect list ignores worn-group membership, so trigger time closes as a named boundary by the plan's stop rule and no port timing change was made; RE-C618 identifies that effect list's source and corrects the port sheet/totals that under-report group-relocated records.**
[Review r1](reviews/review-RE-C617-r1.md) · [final plan](reviews/archive/RE-C617/task-plan-r1.md) · [reports](reviews/archive/RE-C617/iteration-reports.md) · [Closure](reviews/archive/RE-C617/closure.json).
2796 pre-registered the membership control on the retained
native dword-8 resave (297 already in the backpack in the
file, 381 worn): the sheet after load, before any save,
showed intelligence 11 with every value identical to the
original dword-8 load and the frame differing only in 7
corner pixels - so the sheet effect list ignores worn-group
membership, the fingerprint cannot discriminate load-time
vs save-pack relocation, and trigger time closed as a named
boundary per the plan's stop rule. No port change for
timing; the load-time relocation of the worn/backpack lists
still matches both measured end readouts. Recorded successor
consequence: the port aggregates sheet effects over the worn
group only, so on group-relocated records its loaded
sheet/totals under-report (the control would show
intelligence 9 vs native 11). PORT_ONLY limits stay on the
port side; G3 PARTIAL (trigger-time boundary, unidentified
effect source, exemplar-based class model, classes 9/15/17
and header 8 beyond 918 unmeasured).

## Current strategy

**RE-C618 r1/G3 - [identifying the sheet effect source and correcting the port's under-reported sheet](AUTONOMOUS_RE_TASK_PLAN.md).**
Cycle baseline 2796, review baseline 2796, N=3 (shorter bounded
interval: one offline census, at most one pre-registered
native pair, one scoped port correction with consumer
acceptance; review early on acceptance or the stop rule),
first possible start 2797.
The port's worn/backpack lists match every measured native
end readout, but its sheet-effect input aggregates the worn
group only (`hero_card` over group-2 records;
`read_save_state` totals the same set), while the native
sheet applies a group-relocated record's row (2796:
intelligence 11 with 297 in the backpack; port would show
9). The source is unidentified - all owned records, a
per-record field/flag, or another container. Decide offline
first: compare the 297 record across worn / natively packed
/ never-packed backpack copies and check retained native
sheets against worn-only and all-owned predictions, naming
the population beside every count; pre-register expected
sheet values before any new native load. Correct only what
is decided, effect-gate filtered and scoped to the measured
evidence; the file-group lists and load-time list
relocation stay unchanged. Stop rule: if no file-visible
source separates the readings, record the blocker verbatim,
make no port change and close the source as a boundary -
no debugger/memory escalation, no repeated static search
(2790 stands), no renewed UI hunt (2786 stands), trigger
time not re-opened. Runtime scope derives afresh from
AGENTS.md and the live STATE mode at begin. RE-C617 closed
PARTIAL at 1/3 starts (2796); review and reporting gates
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
| G3 | Inventory, equipment and trade | Journey ownership/detail, bounded transactions, RL_5 read-only saved records, saved owner-item transfer between worn/backpack persisted through a validated reread, paired-side swap of a worn accessory pair through the saved view, saved worn effect rows and totals, the loaded hero sheet in the saved view with load-time-gated totals, gated-record exclusion observed on a crafted copy, exact modified-world sheet/priority acceptance, candidate wear directories, load-time relocation of gated worn records to the backpack in memory following the explicit template constitution requirement (native dword 7/8/9 triple decides both gates; group gate corrected), group packer applying the header-4 weapon's explicit dexterity requirement (702 relocated at displayed dexterity 2 while clothing stayed worn; class-bound explicit requirement, port gate extended and pinned to RAW groups), header-11 clothing gated by constitution (265 relocated at displayed constitution 3; port gate covers 11/12/14), header-13 clothing gated by constitution and header-3 by dexterity (330 relocated at displayed constitution 5, 713 at displayed dexterity 1; port gate covers 11/12/13/14 and 3/4), class-5 attention (742 returned at displayed attention 1) with worn header-10 ammo following a header-3 relocation only (919 event-bound follow; header-4 relocation leaves ammo worn, 2794) and worn header-8 companion 918 following a header-5 relocation event only (2795: 918 stays worn when 742 is pre-bagged, both kept at high attention; port carries both measured follows, no general companion rule) - port TOTAL worn losses equal native on every measured load, static route completed in both modules without identifying the wear-check routine, trigger-time membership bounded out of the native UI by the plan's stop rule (2796: sheet independent of worn group, timing closed as a named boundary), sheet effects aggregated over the worn group only in the port (native applies group-relocated 297's row; effect source unidentified - selected for RE-C618) | Relocation timing inside load (named boundary by the RE-C617 stop rule: sheet independent of worn group, UI route bounded out 2786, static route negative 2790), sheet effect-list source (all owned records vs per-record field vs another container unidentified; port under-reports group-relocated records - selected for RE-C618), exemplar-based class model (packer code not recovered; class 16 rests on the sentinel word plus the class-5 measurement), classes 9/15/17 and header 8 beyond 918, strength/wisdom/intellect classes never worn-observed, equip/use beyond the measured transfer/swap, a reachable paired-cell refusal, paired-cell semantics for the player and native reload comparison; worn set → active wear profile unproved |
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
