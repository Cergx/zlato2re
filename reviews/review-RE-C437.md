# RE-C437 r1 early review — CLOSED PARTIAL at1/10; select RE-C438

**Decision: `close_partial` → RE-C438 r1/G4/N3.** Baseline/review baseline2527;
the single canonical start/report2528 is `partial` (final interval1/3, cycle1/10).
No failed, interrupted or unfinished start remains. The nine unused C437 ceiling
starts do not transfer. Early review is required because the planned ordinary
route to the only authored `never_7` producer is materially invalidated. No
extension, accounting reset or same-outcome rename is made.

## Actual behavior and limits

- The supplied ordinary packaged-exit closure from `l10_1` contains23 levels and
  no `l11_*`. All16 packaged edges targeting `l11_*` originate inside the `l11`
  cluster; `external_edges_into_l11_cluster` is empty. The only authored
  `StageEnable(never,never_7)` producers are `l11_2.p242` and
  `l11_1_1.p247` (including scenario variants), outside that closure.
- `tests.test_quest_registration` passed11 tests as a positive consumer control.
  This proves the existing root-first Kotar projection, not a reachable P251
  prerequisite or a native Journal transition.
- Iteration2528 added no product change, route, checkpoint, quest grant, native
  execution or graphical acceptance. The full C437 target—completed child55 plus
  enabled child56 and an exact installed Diary row through an ordinary route—is
  unsupported by the retained packaged graph. Repeating the BFS or inventing an
  l11 admission has no demonstrated information gain.

## Reached product gap and bounded supported outcome

Current code deliberately leaves P251's ordered requests as diagnostics:
`QuestRegistrations.enqueue` rejects a stage whose root is not already admitted
or queued; `consume` indexes an existing root for child records; and
`DiaryRegistrations.receive` rejects child-first delivery.
`PlacedTerminalSession._prepare_calculated_close` catches that unsupported case
and returns no calculated close state. This is narrower than the native drain
bound in C355: an unknown root is allocated from the child record, a missing
status0 child is appended, and a missing status1 child is ignored.

Therefore a genuinely supported subset remains on the already reachable P251
route: consume authored `StageEnable(never,never_8)` into calculated root48 with
child56 enabled, then consume `StageComplete(never,never_7)` as the native
missing-child status1 no-op. Child55 must remain absent and the calculated Diary
must remain empty. This is not a manual grant, a replacement for the unavailable
l11 producer, or a weakened completion rule.

## Successor — RE-C438 r1/G4/N3

C438 is a distinct consumer-correctness outcome, not a rename of C437's full
Diary goal. Baseline/review baseline2528; next2529; review by2531; N3:

1. **2529 — pin the exact stage-first native contract.** Reuse C355's
   `0x1405A46C` decompilation and source-bound P251 batch. Execute the unchanged
   native drain bytes over a bounded empty-manager fixture for root48/child56
   enable followed by child55 completion, with existing-root and missing-child
   positive/negative controls. Retain the exact output/notification shape; do
   not infer a Diary row from a child-only notification.
2. **2530 — implement the bounded calculated consumer.** Allow only source-bound
   stage enable to allocate an unknown root at drain time; preserve atomic
   refusal, fixed root capacity and the status1 missing-child no-op. Keep Server
   calculated registration state separate from Client Diary state, expose both
   in `inspect`, and do not fabricate root/date/selector fields beyond the
   recovered record projection. Add focused consumer tests, including reordered
   and duplicate requests.
3. **2531 — ordinary intended-consumer acceptance.** Through one ordinary
   `replay.placed_terminal` P251 run, reach13497/9015, close13499 and reopen13503.
   Require root48 child56 enabled, child55 absent, empty Diary, exact ordered
   request ledger, `L06=41`, Hero532×1/812×995 and recipient5 retained. Prove
   reopen adds no duplicate state. Verify existing checkpoint support preserves
   the exact state or refuses by name without silent loss; add no save schema
   unless the reached consumer requires it. Re-run P251, quest-registration and
   Kotar positive controls after the final edit.

No l11 route, manual quest mutation, synthetic checkpoint, native arm, generalized
quest VM, Diary-row fabrication, equipment/commerce or optimization claim. All
behavior remains PORT_ONLY unless separately observed. G4 and
`project_complete:false` remain PARTIAL/incomplete.

## Archives and default handoff

Verbatim final r1 plan and pre-reset reports are archived as
`reviews/archive/RE-C437/task-plan-r1.md` and
`reviews/archive/RE-C437/iteration-reports.md`. `closure.json` declares
`cycle_closed:true`, outcome`partial`, range2528–2528 and count1/10. Reporter
inputs are `reviews/archive/RE-C437/reporter-inputs.json`. The ready close receipt
is `reviews/transitions/RE-C437-to-RE-C438.json`, written last after the new C438
report header is empty.

Default independently verifies the specialist bridge receipt/result and exact
`@slow` invocation, records the pending review, runs `verify-transition`, aligns
factual STATE/NEXT without rewriting owner edits, then `activate`. Dispatch and
acknowledge one C437 reporter before begin2529. This review performs no
activation, reporter dispatch, implementation, evidence edit or test.

Recommended sole Current NEXT: **RE-C438 r1/G4/N3 (baseline/review baseline2528;
next2529, review by2531): consume P251's reachable stage-first batch into exact
calculated root48/child56 state, preserve the absent-child55/empty-Diary boundary,
and verify ordinary CLI/Kotar/checkpoint behavior. PORT_ONLY. RE-C437 CLOSED
PARTIAL at1/10; activation/reporter gate before begin2529.**

Unresolved blocker: no user-only action. The full P251 Diary installation remains
parked until a genuinely supported ordinary producer for `never_7` exists.
