# Autonomous RE global plan - 2026-12-21 - Iteration 2798

**RE-C618 closed PARTIAL at two starts (2797-2798): the sheet effect list is discriminated as worn plus backpack records failing their group requirement (census refutes a per-record field, a file-edit probe refutes a worn snapshot, retained frames refute wholesale all-owned), the port now aggregates sheet effects from that one source for the card, the saved view and the priorities, and the executed acceptance shows the native intelligence 11 on the control resave; RE-C619 validates the fitted rule's unmeasured scope.**
[Review r1](reviews/review-RE-C618-r1.md) · [final plan](reviews/archive/RE-C618/task-plan-r1.md) · [reports](reviews/archive/RE-C618/iteration-reports.md) · [Closure](reviews/archive/RE-C618/closure.json).
2797's offline census found 297's record semantically
identical worn vs natively packed (runtime pointer
dwords only), and its pre-registered probe - 297 in the
backpack by file edit alone, never worn in that file,
sheet con 8 - read intelligence 11 with the resave
keeping it bagged. Wholesale all-owned is refuted by
the retained base frames. The fitting rule (worn plus
backpack records failing their class-bound group
requirement) fits every retained and new point and was
implemented in 2798 as one shared source
(`save_reader.load_hero_effect_mods`) for `hero_card()`
and `input_play.read_save_state`, with executed
saved-view acceptance on a working copy of the control
resave (intelligence 11, totals equal to an independent
hero_card call, priority the same stored value), base
sheets unchanged and 116 targeted tests OK at both
window sizes. PORT_ONLY limits stay on the port side;
the rule is an inference from clothing 297, so G3
PARTIAL (trigger-time boundary, unvalidated rule scope
and unidentified native structure, exemplar-based class
model, classes 9/15/17 and header 8 beyond 918
unmeasured).

## Current strategy

**RE-C619 r1/G3 - [validating the scope of the sheet effect-source rule before trusting it beyond clothing 297](AUTONOMOUS_RE_TASK_PLAN.md).**
Cycle baseline 2798, review baseline 2798, N=3 (shorter bounded
interval: one offline population census, pre-registered
native legs only where a live ambiguity remains, correction
merged with consumer acceptance; review early on acceptance
or the stop rule), first possible start 2799.
The port's sheet-effect input is now one shared set - worn
records plus backpack records failing their class-bound
group requirement (`save_reader.load_hero_effect_mods`) -
which reproduces every retained and new native point, but
its measured base is one clothing record (297, constitution
family) read in two placements. The code applies the same
condition to the dexterity families (3/4), the attention
family (5), passing backpack wearables and simultaneous
failing records, none of which has been read natively.
Decide offline first: enumerate backpack records across
the corpus and retained resaves with captured native
sheets by family, pass/fail at the displayed stat and
sheet-visible effect rows, naming the denominator beside
every count, and pre-register expected sheet values under
the fitted rule and its live alternatives before any new
native load. Native legs only where the census leaves an
ambiguity: a passing bagged 297 (fitted rule: no
contribution), a failing bagged dexterity/attention
record with a sheet-visible row, and two failing records
only if still live. Correct only what is contradicted,
with saved-view consumer acceptance at both window sizes
in the same pass; if every staged leg fits, keep the rule,
record the validated scope, and let the unidentified
native structure stay a named boundary with no successor
of its own. Stop rule: an unstaged leg or a probe
contradicting every stated hypothesis closes that leg as
a boundary with no port change on it - no
debugger/memory escalation, no repeated static search
(2790 stands), no renewed UI hunt (2786 stands), trigger
time not re-opened. Runtime scope derives afresh from
AGENTS.md and the live STATE mode at begin. RE-C618 closed
PARTIAL at 2/3 starts (2797-2798); review and reporting gates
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
| G3 | Inventory, equipment and trade | Journey ownership/detail, bounded transactions, RL_5 read-only saved records, saved owner-item transfer between worn/backpack persisted through a validated reread, paired-side swap of a worn accessory pair through the saved view, saved worn effect rows and totals, the loaded hero sheet in the saved view with load-time-gated totals, gated-record exclusion observed on a crafted copy, exact modified-world sheet/priority acceptance, candidate wear directories, load-time relocation of gated worn records to the backpack in memory following the explicit template constitution requirement (native dword 7/8/9 triple decides both gates; group gate corrected), group packer applying the header-4 weapon's explicit dexterity requirement (702 relocated at displayed dexterity 2 while clothing stayed worn; class-bound explicit requirement, port gate extended and pinned to RAW groups), header-11 clothing gated by constitution (265 relocated at displayed constitution 3; port gate covers 11/12/14), header-13 clothing gated by constitution and header-3 by dexterity (330 relocated at displayed constitution 5, 713 at displayed dexterity 1; port gate covers 11/12/13/14 and 3/4), class-5 attention (742 returned at displayed attention 1) with worn header-10 ammo following a header-3 relocation only (919 event-bound follow; header-4 relocation leaves ammo worn, 2794) and worn header-8 companion 918 following a header-5 relocation event only (2795: 918 stays worn when 742 is pre-bagged, both kept at high attention; port carries both measured follows, no general companion rule) - port TOTAL worn losses equal native on every measured load, static route completed in both modules without identifying the wear-check routine, trigger-time membership bounded out of the native UI by the plan's stop rule (2796: sheet independent of worn group, timing closed as a named boundary), one shared sheet-effect input for every consumer (worn plus backpack records failing their group requirement; census and pre-registered probe discriminate it, executed saved-view acceptance intelligence 11, base sheets unchanged - PORT_ONLY inference from clothing 297, scope validation selected for RE-C619) | Relocation timing inside load (named boundary by the RE-C617 stop rule: sheet independent of worn group, UI route bounded out 2786, static route negative 2790), sheet effect-source rule scope (fitted rule validated only for clothing 297; dexterity/attention families, passing backpack wearables and multiple failing records unmeasured, native structure unidentified - selected for RE-C619), exemplar-based class model (packer code not recovered; class 16 rests on the sentinel word plus the class-5 measurement), classes 9/15/17 and header 8 beyond 918, strength/wisdom/intellect classes never worn-observed, equip/use beyond the measured transfer/swap, a reachable paired-cell refusal, paired-cell semantics for the player and native reload comparison; worn set → active wear profile unproved |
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
