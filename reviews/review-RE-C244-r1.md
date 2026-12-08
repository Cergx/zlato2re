# RE-C244 r1 review — revise the same integration

Decision: **revise_approach**, RE-C244 remains open. Original outcome retained;
acceptance_met:false, cycle_closed:false, project_complete:false. Revision2/G1/N3,
baseline2017, review_baseline2020; next2021, review by2023/before2024. Three starts
2018–2020 count toward10; seven ceiling starts remain. Iteration2020 late begin
is disclosed and preserved, not backdated or excused as setup.

## Actual behavior and original acceptance

1. **Bounded installation supported.** Source and reported tests show the fresh
   l1_3 Kotar farewell13649/15021/13699 installs calculated root482/value0/flag1,
   child483 incomplete, pending empty and localized rows. GameClock.fresh() is
   explicit calculated provenance, not native time. The actual request ledger
   remains separate; unsupported families stay request-only. This does not yet
   establish coherent calculated-state ownership across every affected caller.
2. **Bounded ordinary run() surface supported; complete criterion partial.** The
   retained regressions exercise localized output, repeated read, post-close open
   refusal preserving the diary and Restart clearing/reopening. They call
   PlacedTerminalSession.run(StringIO(...)), not production main or an OS child;
   inputs are fixed numeric keys, not derived from offered output. Fresh reopening
   is asserted by view presence, not a subsequent output-derived offered action.
   Do not upgrade these tests into the plan's full held-main acceptance.
3. **Atomic same-child contract not proven.** In test_native_diary_root_group.py
   165–187, fail_once raises while mock.patch remains installed; the exact callable
   is restored only after run exits. Immediate retry still traverses that mock.
   Assertions count printed refusal/close/root strings and inspect final non-None
   diary; there is no fault-boundary comparison of owner/committed/request/
   registration/rows/publication state. The direct test131–152 checks four fields
   and restores after its exception context, not before raise. Printed “state
   unchanged” is product text, not an observing predicate. No harness rollback is
   evident, but absence of rollback does not prove preservation. Criterion3 partial.

## Concrete integration defects/risks found by source inspection

- placed_session.py2127 invokes _prepare_calculated_close on every candidate,
  including non-close pages. placed_terminal.py102–122 ignores view and rebuilds
  QuestRegistrations/DiaryRegistrations from the cumulative ledger with a fresh
  clock/catalog each time;124–130 clears installed fields on None. The named
  close-only admission is not enforced. Subsequent unrelated page choices can
  acquire a new catalog dependency or reset/recalculate derived state. This is a
  structural finding; no new reachable gameplay route was executed by reviewer.
- _snapshot_transition (placed_session.py1887–1910) excludes all three new fields.
  select_speaker2004–2016 may open/install a close, then reject the non-page result
  and restore that snapshot. Derived fields therefore lie outside the existing
  transactional rollback contract. Actual authored reachability is untested.
- resume has no calculated-field installation/retirement contract. The live
  quest-request guard1385–1387 already refuses many incompatible loads: do not
  claim a demonstrated stale successful Load. Audit reachable restore branches
  and repair only the affected ones; preserve P551 request-only semantics and
  explicit unsupported checkpoint behavior. No new schema is authorized.

## Executable decision

One concrete next action: **complete the installed calculated diary's production
transition lifecycle and demonstrate its pre-install refusal/retry through the
ordinary main consumer**, within the same C244 outcome. Enforce supported close
admission, give all three calculated fields coherent snapshot/restore/Restart and
existing-load semantics, and retain installed progress across unrelated transitions
according to the documented bounded contract. Do not guess broader quest semantics
or replay unsupported requests. A no-op/non-calculated result must not accidentally
mean destructive retirement.

Use one passive held-main observer: derive choices from actual output; record the
last pre-fault and first post-fault states, including all affected live handles and
owner/committed/request/registration/row state; restore the exact captured callable
before the injected exception escapes; retry the identical action immediately in
the same process, once, without observer rollback. Then inspect one installed root/
child/reward, repeat read, named reentry refusal, Restart/empty and fresh offered
play. Prefer an existing ordinary child harness; a pipe/preload implementation is
not mandatory if production main and continuity are directly observed honestly.
No generic envelope, broad checkpoint campaign or mutation-count project.

Retain observing regressions for actual changed lifecycle edges. Run narrow affected
registration/terminal/P551/save contracts only after implementation. Do not add a
new proof-only cycle or promote old partial cycles. N3 is a finite maximum, not
three manufactured steps; review early on achieved outcome or material invalidation.

## Verification, bottlenecks and boundaries

Reviewer read evidence2018–2020, source/test assertions and workflow status; no game,
RE experiment, tests/build/formatter, agent or git operation. Reported2020 scopes:
root11/11 in21.688s, save8/8 in0.450s and31/31 in1.678s;2019 P551/restart5/5 in20.432s.
These are retained reports, not reruns or a full terminal suite. Timing is not a
comparative performance baseline; optimization **UNMEASURED**.

Real bottleneck is lifecycle integration plus observational strength, not missing
native data or an entire quest subsystem.2018 installation,2019 readout and2020
refusal are dependent progress, not equivalent failed acquisitions. Further native
F5/menu-save/INT3/text/panel probes cannot close this production gap. PORT_ONLY;
native Journal/timing, opaque saved fields and whole-game completion remain open.
No user-only blocker. UA-C023-ATTACH optional/deferred; UA-OMO-VERSION fulfilled.
STOP, mode, owner, role routing and input protection unchanged; LOOP needs no edit.

## Artifacts and parent application

Archives: reviews/archive/RE-C244/task-plan-r1.md and
iteration-reports-before-r2.md, byte-verbatim before replacement; supplementary
global-plan-before-r2.md/user-actions-before-r2.md. Revision disposition:
reviews/archive/RE-C244/revision1-closure.json (cycle_closed:false).
Recovery: reviews/transitions/RE-C244-r1-to-r2.pre-revision.json.
Ready receipt LAST: reviews/transitions/RE-C244-r1-to-r2.json.

Parent verifies bridge role/identity/success/actual usage/nonempty result, then
verify-revision; aligns factual STATE and applies revise, NOT activate. Preserve
Iteration2020, all2018–2020 starts/reports, late begin, history and lessons. Suggested
sole NEXT: “RE-C244 r2/G1/N3; review2020; next2021, by2023: finish calculated diary
transition ownership and ordinary-main atomic source-fault retry; PORT_ONLY.”
No cycle close, REPORTS reset or closed-cycle reporter; reporter inputs:null.
