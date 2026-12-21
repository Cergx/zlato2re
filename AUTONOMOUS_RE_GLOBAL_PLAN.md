# Autonomous RE global plan - 2026-12-21 - Iteration 2818

**RE-C619 closed PARTIAL at the hard maximum (2799-2808): level-19 split closed req(76)=19 and req(297)=20 under the per-record inference with no field bound. RE-C620 closed PARTIAL at two starts (2809-2810): r1 tested parsed template fields, saved-side sub-dword alignments and single-feature formulas - negative in that scope; r2 completed the raw `items.pak` template bytes at byte/short/dword alignment and bounded two-feature formulas - negative again, zero survivors, so no candidate predicted a fourth record and no load was possible. No mechanism was bound and no port change was made in either revision: the rule shipped at 2800 matches every level-20 point and is contradicted below, and the per-record requirement stays an unbound inference. The r2 review closes the leg on the executed scopes, recording that the executed formula bounds are narrower than the r2 plan text. RE-C621 closed PARTIAL at eight starts (2811-2818): r1 classified the reload/manager/getter machinery, identified the admission predicate FUN_1400dec0 and proved its ctx is the sheet object; r2 bound the predicate's float globals (1.0/0.0, so sheet +0x3c is a float state) and the record container layout (+0x44 array, +0x48 count, +0x4c mask, stride 0x14), but the appender, the +0x2c/+0x30/+0x3c writers and the cache provider stay unidentified - the displacement censuses are not class-anchored and no static vtable dword run stores the getters. No classified path reproduces the retained readouts, no replay and no load ran, and no port change was made in either revision; the r2 review closes the cycle PARTIAL under its pre-committed hard close rule (qualifications: A3 not executed as a separate static slice; the retained 2815 log lists 459 hits for displacement 0x3c, not five). RE-C622 selects the new evidence type: runtime capture of the sheet object at modifier-manager entry across the level-4/19/20 points.**
[Review C621 r2](reviews/review-RE-C621-r2.md) · [C621 closure](reviews/archive/RE-C621/closure.json) · [C621 r2 final plan](reviews/archive/RE-C621/task-plan-r2.md) · [C621 r2 reports](reviews/archive/RE-C621/iteration-reports-r2.md) · [Review C621 r1](reviews/review-RE-C621-r1.md) · [C620 r2 review](reviews/review-RE-C620-r2.md) · [C620 closure](reviews/archive/RE-C620/closure.json) · [C620 r2 final plan](reviews/archive/RE-C620/task-plan-r2.md) · [C620 r2 reports](reviews/archive/RE-C620/iteration-reports-r2.md) · [Review C620 r1](reviews/review-RE-C620-r1.md) · [C620 r1 final plan](reviews/archive/RE-C620/task-plan-r1.md) · [C620 r1 reports](reviews/archive/RE-C620/iteration-reports-r1.md) · [Review r3](reviews/review-RE-C619-r3.md) · [C619 closure](reviews/archive/RE-C619/closure.json) · [r3 final plan](reviews/archive/RE-C619/task-plan-r3.md) · [r3 reports](reviews/archive/RE-C619/iteration-reports.md) · [Review r2](reviews/review-RE-C619-r2.md) · [C618 closure](reviews/archive/RE-C618/closure.json).
2799's census over 24 saves: constitution failing 11
(5 sheet-informative), passing 14 (4), dexterity failing
3 (0), passing 2 (0), attention failing 2 (0), other 1525
(165). Base slot1's retained sheet decides the passing
leg (124 passing backpack records, 10 informative, sheet
unmoved); every dexterity/attention record is
sheet-vacuous, so that leg is a named boundary. 2800's
native multi-fail load read the worn-only values
(8, 3, 20, 14, 9, 9, 11), refuting both the fitted reading
(265 kept) and the no-gate reading (int 11/dex 22); the
port was narrowed so a failing backpack record also
passes the sheet-effect gate with its own con word, and
reproduced the control resave and base slot1 (116 tests
OK). 2801's crafted level-4 save (displayed con 10, 297
and 381 both failing and both passing the level-4 gate
arithmetic) read native (8, 8, 20, 13, 9, 7, 11): neither
record contributed, refuting additive and single-record
readings and contradicting word+level//4 (7+1 <= 10 yet
excluded); worn effect 8 on ref 6 and effect 11 on ref 76
(header 15; con words 13 and 3) also did not apply, which
no current candidate explains - a level-independent
word+5 fits the three backpack points but not ref 76.
PORT_ONLY throughout; G3 PARTIAL (trigger-time boundary,
gate level dependence unmeasured, native structure
unidentified, exemplar-based class model, classes 9/15/17
and header 8 beyond 918 unmeasured).

## Current strategy

**RE-C622/G3 - [capturing the sheet object at runtime at modifier-manager entry (operands, record array, cache dwords) across the level-4/19/20 points, then replaying and correcting only a bound mechanism](AUTONOMOUS_RE_TASK_PLAN.md).**
Cycle baseline/review baseline 2818, N=6, first possible
start 2819, hard maximum 10. RE-C621 closed PARTIAL at
eight starts (2811-2818): the static census identified
FUN_1400dec0 and its sheet-object ctx, bound the float
globals 1.0/0.0 and the container layout (+0x44/+0x48/
+0x4c, stride 0x14), and left the appender, the
+0x2c/+0x30/+0x3c writers and the cache provider
unbound - executed static routes (displacement censuses,
vtable dword run) are not class-anchoring; no replay,
no load, no port change.
C619 closed PARTIAL at all 10 starts: r1 decided the
passing-backpack leg and named the sheet-vacuous
dexterity/attention leg a boundary; r2 refuted every sole
gate (level-10 split); r3's hunt found no dword field in
the fixed part of the saved records and no corpus separator
for word+5 vs displayed>=12, and its level-15/18/19 loads
closed req(76)=19, req(297)=20 under the per-record
inference (req(6) in [5,10]) with no field bound. The
per-record level requirement stays an INFERENCE; the
saved-vs-template source reading is a named rival as a sole
explanation (refuted by the level dependence in 2809).
C620 closed PARTIAL at two starts: r1 (2809) parsed
template fields, saved-side int8/int16 at every offset and
single-feature formulas - negative in that scope; r2
(2810) raw `items.pak` template-record bytes at
byte/short/dword alignment (155-byte common length; 76
bytes of native property words) and bounded two-feature
formulas over eleven features - both negative, zero
survivors, so no candidate predicted a fourth record and
no load was possible; no port change in either revision.
The r2 review records that the executed formula bounds
(k in {2,3,5,10}, b in [-10,10]) are narrower than the
plan text and closes on the executed negative plus the
fourth-record rule, not on plan-bounds exhaustiveness.
C622 r1/G3 (runtime capture, a new evidence type - the
static census is closed, not extended): anchor the
sheet object at FUN_14007fb0 entry on disposable base
slot1 with a positive control (ECX=this, requested id;
+0x44/+0x48/+0x4c layout and +0x50 cache dwords
readable), then capture +0x2c/+0x30/+0x3c, the record
array and the mask on base level-20, crafted level-4
(all excluded) and level-19 split (76 in, 297 out)
saves, joining captured records to the same save's
worn/backpack/status lists; hardware-write-watch the
anchored object's operand fields and record array
during load only if captures show those quantities
discriminate. Then offline-replay any captured
candidate against every retained point; at most one
further pre-registered discriminating load only if
bound rivals survive; correct the port only to a
bound mechanism, with saved-view consumer acceptance
at both sizes and base level-20 sheets unchanged; the
clothing relocation gate stays unchanged unless
implicated. Close rule: a completed runtime capture
with no fitting path, or a failed anchor/watch after
bounded harness repair, ends C622 PARTIAL as a
boundary at its review - no further method slice on
this leg without a new evidence type; acceptance
likewise closes the cycle. Interim port rule stays
(word + level//4), labelled contradicted below
level 20. Runtime scope derives afresh from AGENTS.md
and the live STATE mode at begin. C8 stays parked.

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
| G3 | Inventory, equipment and trade | Journey ownership/detail, bounded transactions, RL_5 read-only saved records, saved owner-item transfer between worn/backpack persisted through a validated reread, paired-side swap of a worn accessory pair through the saved view, saved worn effect rows and totals, the loaded hero sheet in the saved view with load-time-gated totals, gated-record exclusion observed on a crafted copy, exact modified-world sheet/priority acceptance, candidate wear directories, load-time relocation of gated worn records to the backpack in memory following the explicit template constitution requirement (native dword 7/8/9 triple decides both gates; group gate corrected), group packer applying the header-4 weapon's explicit dexterity requirement (702 relocated at displayed dexterity 2 while clothing stayed worn; class-bound explicit requirement, port gate extended and pinned to RAW groups), header-11 clothing gated by constitution (265 relocated at displayed constitution 3; port gate covers 11/12/14), header-13 clothing gated by constitution and header-3 by dexterity (330 relocated at displayed constitution 5, 713 at displayed dexterity 1; port gate covers 11/12/13/14 and 3/4), class-5 attention (742 returned at displayed attention 1) with worn header-10 ammo following a header-3 relocation only (919 event-bound follow; header-4 relocation leaves ammo worn, 2794) and worn header-8 companion 918 following a header-5 relocation event only (2795: 918 stays worn when 742 is pre-bagged, both kept at high attention; port carries both measured follows, no general companion rule) - port TOTAL worn losses equal native on every measured load, static route completed in both modules without identifying the wear-check routine, trigger-time membership bounded out of the native UI by the plan's stop rule (2796: sheet independent of worn group, timing closed as a named boundary), one shared sheet-effect input for every consumer (worn plus backpack records failing their group requirement; census and pre-registered probe discriminate it, executed saved-view acceptance intelligence 11, base sheets unchanged - PORT_ONLY inference from clothing 297, scope validation selected for RE-C619) | Relocation timing inside load (named boundary by the RE-C617 stop rule: sheet independent of worn group, UI route bounded out 2786, static route negative 2790), sheet effect-source gate at low level (passing-backpack leg decided by retained base sheet in 2799; dexterity/attention failing records sheet-vacuous = named boundary; level-20 multi-fail load narrowed inclusion to gate-passing records, but the level-4 load contradicted word+level//4 and worn header-15 effects 8/11 - gate level dependence unmeasured, native structure unidentified (C621 closed PARTIAL at eight starts: predicate, sheet-object ctx, float globals 1.0/0.0 and container layout bound statically; appender, operand writers and cache provider unbound, executed static routes non-anchoring; RE-C622 runtime capture selected); C619 closed PARTIAL at the hard maximum - the level-19 split closes req(76)=19 and req(297)=20 under the per-record inference with no field bound (req(6) in [5,10]); data hunt completed negative in RE-C620 (2809 parsed/sub-dword/single-feature, 2810 raw bytes/two-feature, executed scopes), leg closed as a boundary; native reader identification in RE-C621 closed PARTIAL at eight starts (predicate, sheet ctx, float globals and container layout bound; appender/operands/provider unbound), runtime capture in RE-C622), exemplar-based class model (packer code not recovered; class 16 rests on the sentinel word plus the class-5 measurement), classes 9/15/17 and header 8 beyond 918, strength/wisdom/intellect classes never worn-observed, equip/use beyond the measured transfer/swap, a reachable paired-cell refusal, paired-cell semantics for the player and native reload comparison; worn set → active wear profile unproved |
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
