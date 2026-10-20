<!-- re-plan {"cycle_id":"RE-C028","revision":1,"status":"active","type":"bounded movement robustness integration","global_milestone":"G2","baseline_iteration":1012,"review_baseline":1012,"N":3,"latest_review":"reviews/review-RE-C027.md"} -->

# RE-C028 — Keep the RL_5 consumer live across bounded return/replan failure

## Coherent outcome and budget

The known return from `(76,68)` toward `(76,77)` was accepted, moved south, then
raised an internal segment assertion and killed Tk movement rescheduling.
Deliver a **bounded live-consumer recovery contract**: existing supported movement
and explicit unsupported-route rejection must not leave the real RL_5 viewer
silently frozen; a subsequent valid command must still move, animate and settle.
Do not add southward indirect routing or mask an invalid producer with a broad
exception catch. The proposed occupancy/zero-length-waypoint cause is unverified.

**G2; baseline/review baseline1012; revision1; N=3 unique starts,0/3 consumed.**
Normally the interval covers dependent reproduction/source analysis, supported
producer/caller repair and actual consumer verification; these are checkpoints
within one outcome, not a quota or three one-query iterations. Finish early and
request review if the full outcome is achieved. Every failed/interrupted start
counts; cycle hard maximum10. No C028 implementation or acceptance is claimed yet.

RE-C027 genuinely completed1009–1012, final r4,4 starts (final interval1/2).
Its resource-backed presentation now has actual scale1/2 consumer and scheduled
display-linked frozen/restored proof. Archives: `reviews/archive/RE-C027/`;
review: `reviews/review-RE-C027.md`; transition: `reviews/transitions/RE-C027.json`.
No continuation of its acceptance work is selected; no report/start is discarded.
Default must verify/activate the transition and complete one closed-C027 results
report before C028 RE. Current STOP/primary-ownership gates remain independent.

## Required existing producers and callers

- `runs/iteration1009-presentation/observed-mover-assertion.txt` preserves the
  failing sequence, traceback, world progression and unverified cause hypothesis.
  Reuse it as ground truth; do not rerun merely to confirm the report.
- `replay/ground_routes.py:NativeRouteWorld` supplies captured terrain/occupancy,
  direct paths and bounded NW/NE indirect paths; `UnsupportedRoute` is the existing
  unsupported-domain contract. Follow the exact live producer, not a second planner.
- `replay/ground_movement.py` owns command admission, selected entity, integer/
  float state, turn/segment/occupancy-replan publication and processed tick clock.
  Trace the failing producer/state/consumer boundary before choosing a fix.
- `replay/input_play.py` ground binding and `movement_tick` are the intended
  consumer. Presentation and follow observe motion and must continue working.
- Reuse retained `iteration1006-northeast-detour-command` input and C026 native
  route/float/heading oracles, `tests/test_ground_movement.py` and related existing
  regressions. The C027 verifier is a useful capture pattern, not a requirement
  to rerun its entire acceptance or create another framework.

## Dependent work and observable acceptance

1. **Recover the exact failing contract using existing inputs.** Follow command,
   planner output, occupied-cell boundary, segment selection and callback scheduling
   at the observed return sequence. Retain detached route/index/current-next-cell,
   float/velocity/heading, destination/error/clock and occupancy cell/value records.
   Use a focused failing regression that exercises the real producer chain; a
   manually fabricated invalid mover or fixture-only result cannot close the cycle.
   Distinguish actual zero-length/duplicate waypoint behavior from the hypothesis.
   Reuse known positive NW/NE/direct routes and unsupported-family controls.
2. **Repair the supported producer/consumer contract end-to-end.** Supported routes
   must retain native-backed results. Unsupported work must reject before accepting
   an invalid plan or reach the existing explicit bounded stop/error contract,
   whichever the recovered in-scope boundary supports. Preserve published floats
   and processed clock; no invented snap, route, occupancy clearance or arrival.
   Ensure the subsequent valid command is usable, not merely that an exception
   vanished. Update all affected callers, focused regressions and movement/launch
   documentation; remove any superseded contradictory behavior/comment. Do not
   catch arbitrary AssertionError/Exception in Tk, special-case the observed target
   or weaken a route-domain guard. A legitimate reached waypoint is not globally
   invalid just because one producer returned it at the wrong boundary.
3. **Verify the actual intended consumer at scales1/2.** From the admitted1006
   world, use real bindings for the already-supported NE detour and north extension,
   then the original return/replan command. Show the supported result or explicit
   bounded rejection/stop with an honest status; never label a frozen moving=True
   world successful. Retain callback/tick liveness and no unhandled traceback,
   then send a valid existing-domain command and observe translation, live
   phase/facing/frame presentation, world-correct camera/input and settled idle.
   Exercise a rejection during active movement to show existing destination/float/
   clock semantics survive; preserve default/manual/follow and HUD/modal exclusions.
   Keep native oracle comparison separate from PORT_ONLY failure/recovery policy.
   An observing regression must fail on the old defect (or deliberate narrow
   reintroduction) and pass after restoration. Close owned Tk/instrumentation.

**Completed means:** the real RL_5 consumer no longer dies at the retained bounded
return/replan failure, subsequent legitimate movement works at both scales, and
existing native-backed movement/presentation/camera contracts are preserved with
explicit unsupported-domain errors. A caught assertion, source-only guard, fixture,
headless-only liveness check, native capture or extra direction support is not
consumer acceptance. Do not silently replace the original failing route with an
easier one; only the subsequent recovery command may be chosen within support.

## Scope, methods and review

Default may follow necessary local dependencies, change methods and repair harness
issues without review. Use existing code/evidence first; no native launch is
required for this port robustness outcome. Native movement semantics remain only
as supported by retained evidence. Any new rejection/recovery policy must be
explicit PORT_ONLY unless independently proven; no native parity upgrade.

Review on achieved outcome, N3 interval checkpoint, materially invalidated route/
scope, necessary protected-file change, or repeated equivalent failures with no
useful in-plan alternative. Do not review each query/iteration/local obstacle.
At a review the strategist decides extend/revise/honest close-and-reselect; no
automatic extension, count reset, renamed edge cycle or new approval gate.

No new routing quadrant, general planner/world admission, dynamic NPC/formation,
animation family/graph, native camera policy, occlusion, combat/equipment, VM,
travel/voice transport, checkpoint polish or harness redesign. C017/C020 admission,
C023/C024 exhausted campaigns and P382/Ivlis remain paused. Do not suppress
exceptions merely to preserve screenshots or declare unknown native behavior.

This is correctness/integration, not optimization. The observed stopped callback
and inability to issue later commands are the operational baseline; successful
live recovery is the observable benefit. Prior click-blocking measurements are
not proof of a required performance repair. Measure if the chosen change adds
material per-tick work; no speculative caches/telemetry or speedup claim.

## Safety and activation handoff

Resolve host paths through `automation.host_paths`. Protected authoritative/legacy
inputs remain immutable; outputs stay inside project_root, game/runtime writes only
under disposable/work. Preserve unrelated changes and LOOP. Operator STOP and UAC
confirmation rules remain; only the operator clears STOP. Optional UA-C023-ATTACH
is dormant, not a prerequisite or permission for native input. UA-OMO-VERSION is
fulfilled; do not change model routing or selected official driver.

This ready successor plan is pending default's verified C027 activation/reporting;
it starts no RE and launches no driver. Default preserves STATE high-water1012,
history and all135 lesson IDs through136, marks C027 completed/archived with four
starts1009–1012, and aligns active summary/sole NEXT to C028 r1,N3,0/3.
First verify/activate `reviews/transitions/RE-C027.json`, dispatch one genuine
closed-C027 reporter and await verified acknowledgement. Only then, under live
STOP/one-primary/standing-authorization gates, begin the next separately counted
iteration toward this outcome. Do not finish1012 again. Reviews/reporting are not
RE starts; no strategist STATE/status/evidence/implementation/results edit.