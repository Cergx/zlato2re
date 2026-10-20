# RE-C028 revision 1 — early achievement review

**Verdict: CONTINUES, acceptance incomplete; `continue_existing_budget`.** Reviewer:
`ReStrategistC028Review`. Keep the same cycle, outcome, r1 plan, baseline/review
baseline1012 and N3. Iteration1013 is finished exactly once; **1/3 starts consumed,
two remaining**, cycle hard maximum10. No revision, extension, closure, successor,
REPORTS reset, activation or results reporter is authorized by this review.
The early-review achievement assertion is rejected, not the delivered repair.

## Independently checked reality

Read AGENTS and the complete cycle protocol, active plan, STATE/sole NEXT, LOOP,
GLOBAL_PLAN, USER_ACTIONS, REPORTS/status, product1013, canonical report, retained
1009 failure, actual scale1/2 result JSON, verifier, changed mover/planner/test
regions and commit `a171011ed8fb168a50007ccf7c22ce9fa285a508`.
`python tools/re_workflow.py status` initially returned the pending C028 review.
Exactly one1013 start and one completed report exist. The canonical body matches
the report verbatim after boundary whitespace trimming; SHA-256 is
`5441a326ffb14c6d72208dd692f16bae59d6723b1cb8975cd18b1b6b1488cd0e`.
Input hashes, prior workflow status and screenshot checks are retained in
`reviews/archive/RE-C028/review-r1-inputs.json`.

The commit and current source contain coordinated self-route rejection,
destination-cell completion and zero-displacement `UnsupportedRoute` handling,
with command-state rollback. These are meaningful bounded producer/caller repairs,
not a broad Tk catch or extra routing family. The real-chain regression source
uses the admitted1006 snapshot and original NE/north/return sequence. Reported
25/25 tests, red/green mutation and full-suite/validator results were **not rerun**;
those remain author-reported verification, not independently executed checks here.
No separate red/green execution log was supplied in the assigned run directory.

**The consumer artifacts at independent inspection did not support the claimed
two-scale acceptance** (immutable inspection hashes in the input snapshot):

- Inspected `viewer-scale1/viewer-result.json` had **9 events, one error,
  `clean_exit:false`**. Its last phase is `return-window-trace`; the harness fails
  `assert not movement.moving` at line370. The error records world918,697,
  destination/current76,77, next76,78, one-cell route76,77, `moving:true` and repeated
  tick97. This is retained failing-consumer evidence, not a successful final run.
  That JSON did not pin old-module/mutation versus final repaired-run identity;
  it does not prove the current source is still broken.
  Existing later screenshot filenames cannot replace the missing successful event
  chain. All three screenshots referenced by this failing JSON hash correctly.
- Inspected scale2 JSON had **19 events, zero recorded errors, `clean_exit:true`**.
  It retains the NE oracle915.74755859375,697.521728515625/heading6, north oracle
  918.70947265625,617.557861328125, successful return with current/next/destination
  76,77, `moving:false`, and subsequent north movement/idle. Return tick counts
  are **81→120**, not product/report80→119. All seven referenced screenshots hash
  correctly. The active-rejection before/after arrays are value-equal; no byte
  serialization was demonstrated. They cover destination, float, velocity, clock,
  heading and moving, not every private route/turn field.
- Every recorded camera at both scales is **176,294**. The verifier never invokes
  follow. Thus this run has fixed-camera input/recovery evidence, not composed
  follow/post-camera-command preservation required by the active plan. Prior C026/
  C027 results remain valid prior contracts, not proof of the new repair composed
  with follow. Reuse them; do not repeat their entire acceptance campaign.
- `sample_series` observes presentation selection state; it does not read moving
  displayed pixels. Idle screenshots and a changing selected frame sequence alone
  do not independently prove live displayed animation after recovery. Reuse the
  existing scheduled-display observation pattern for the bounded continuation.
- `counters['tracebacks']` is initialized empty and asserted empty, but never fed by
  a Tk callback-error hook. `errors` records guarded harness failures; clean_exit
  means that list is empty, not independently that no unhandled Tk exception was
  printed. Actual tick continuity is useful evidence; retain attributable callback
  errors/stderr rather than trusting this vacuous empty counter.

Main subsequently explicitly confirmed the cause of the artifact mismatch:
its deliberate OLD-CODE ablation overwrote the default scale1 acceptance path;
the product tick figures came from the earlier pre-rejection-phase-fix pair.
Main is preserving/tagging that failed attempt, regenerating repaired-code
scale1 acceptance and correcting its evidence/STATE with disclosure. This is an
attributed delivery correction, not independently observed completion here, and
does not close the separate follow/modal/display acceptance gap. Main confirmed
that neither real follow nor modal exclusion was exercised by1013. The review
does not require reproducing the already-known old-code failure again.

## Labels, cause and boundaries

Keep the recovered source-chain account separate from native execution: the report's
“recovered native planner answered” describes the Python recovered planner used in
the failing port chain, **not a new observed native self-route command**. Arrival
shape corroboration does not prove every native replan instruction or make a
native self-route impossible. The south return float918.70947265625,697.557861328125
remains PORT_ONLY calculated recovery. Native-backed NE/north retained oracles,
captured terrain/fixed occupancy and admitted entity identity remain bounded.
Southward indirect routing, dynamic actors, natural admission and native camera/
animation parity remain unsupported. No new native experiment is required.

## Remaining coherent work within the existing two starts

The next separately counted milestone is **complete and preserve the original
bounded live-consumer acceptance**, not another root-cause census or new feature:

1. Preserve/differentiate the existing failing run and any successful retained
   attempt with pinned source/module identities. Recover an already-existing
   successful scale1 record if available; otherwise exercise the restored producer
   through the original command sequence in a new attributable port run. Do not
   rerun merely to confirm the known failed record, overwrite it or use orphaned
   screenshots as final acceptance. Correct product/STATE claims explicitly while
   preserving the canonical1013 report and completed iteration accounting.
2. Compose recovery, subsequent valid command, scheduled displayed movement/idle
   and the existing real follow/manual/current-camera input at scales1/2. Show a
   nonzero camera movement and a post-movement command using that actual camera;
   preserve HUD/modal exclusions and active-rejection state. Retain callback/tick
   liveness and attributable error capture, source hashes and clean owned shutdown.
   Reuse1006 inputs, native oracles, existing viewer/mover and C027 display capture;
   no general harness rewrite, performance project or new routing quadrant.

These are dependent checkpoints of one acceptance outcome, not a quota of two
iterations. Local artifact/harness fixes and in-scope method changes need no new
review. Request review on demonstrated complete outcome, original N3 exhaustion,
material invalidation/protected-file need, or repeated equivalent failures with
no useful in-plan alternative. Do not review each missing edge. No new approval
or user-only prerequisite exists.

## Operational assessment and disposition

The visible benefit is recovery from callback death to usable later commands, not
measured speedup. No CPU optimization is justified. Repeated producer-only visual
claims and mutable run-directory reuse demonstrate an observation/provenance
bottleneck; preserve attempts and reuse the existing consumer observation method
rather than spend starts on a new framework. Two pre-existing suite failures are
reported in the canonical report; they were not rerun or silently repaired here.
Optional UA-C023-ATTACH remains dormant; UA-OMO-VERSION remains fulfilled. LOOP,
implementation/evidence/results/STATE and active plan/REPORTS are intentionally
unchanged by this reviewer. No native process, tests/build, other agent, git stage
or commit was launched. Actual model routing must be verified by parent metadata.

Resolution receipt: `reviews/transitions/RE-C028-r1-review.json`, a same-plan review
disposition, **not** a ready cycle activation or revision receipt. The workflow CLI
has no same-plan review acknowledgement command; record resolved last_review and
clear pending review under this assignment's explicit status-resolution authority,
preserving active_cycle/last_transition/reporting and budget. `verify-transition`/
`activate` and `verify-revision`/`revise` are inappropriate: no cycle or interval
has changed. Do not call them on the disposition. No closed-cycle reporter inputs.

Default STATE alignment: keep high-water1013/history/all135 lesson IDs through136,
qualify the asserted two-scale achievement with this review's actual artifacts,
and keep **exactly one** NEXT: C028 r1 continues with1/3 consumed/two remaining;
next authorized counted work completes attributable scale1/2 original-sequence
recovery and composed follow/display acceptance as above. Do not dispatch another
review for this already-reviewed state, refinish1013 or start a successor/reporter.
