<!-- re-plan {"cycle_id":"RE-C394","revision":2,"status":"active","type":"One native-backed L3_1 T38 to L3_2 handoff and exact-edge port differential","global_milestone":"G4","baseline_iteration":2403,"review_baseline":2404,"N":2,"latest_review":"reviews/review-RE-C394-r1.md"} -->
# RE-C394 r2 — Current-run native T38 handoff and exact-edge port differential

## Outcome and accounting

RE-C394 r1 is superseded, not closed. Canonical partial start/report2404 is
preserved in `reviews/archive/RE-C394/iteration-reports-r1.md`; the superseded
plan and revision disposition are `reviews/archive/RE-C394/task-plan-r1.md` and
`reviews/archive/RE-C394/revision-r1-to-r2.json`.

Keep baseline2403 and set review baseline2404. **N2: starts2405–2406 maximum;
review by2406.** Cycle accounting is1/10. Default verifies
`reviews/transitions/RE-C394-r1-to-r2.json`, aligns STATE, then applies `revise`.
No reporter, REPORTS reset, cycle closure or rename. Recheck STOP/owner/workflow
gates before substantive work.

## One coherent native-to-port outcome

C393 wires only the exact PORT_ONLY edge
`l3_1/tg_exit_L3_2.scr → L3_1_T38_transfer → TDSC (5,38,2343,490,17) →
trigger_38.csx` SHA `1f8f2af1...`, destination `l3_2/L3_2_e_L3_1 (24,154,7)`.
The helper stages a non-null supported Player and the production caller installs
it after validation. The retained viewer test observes labels, not the player or
unrelated session populations, and its visible title/status still says no actor.
Native receiver identity, hit-test, handoff, arrival and actor landing remain
unobserved.

R1 corrected prelaunch control/idle/slot3 ordering but then required the absence
of any historical `capture_verified` manifest. That predicate is invalid:
`automation.monitored_run.continue_run` creates `capture_verified` on the current
fresh run after active Procmon/PML preflight and before game launch. R2 uses that
current-run proof, not a global historical scan, and does not spend another start
on gate setup alone.

Deliver one native-backed T38 transition and use it to accept or correct the
exact-edge port consumer. This is not generalized travel or native world parity.

1. **2405 — one current-run native T38 attempt.** Recheck live mode/STOP/owner,
   operator-away idle and slot3 SHA before launch. Create a fresh monitored run
   and verify its own approved project Procmon image/PID, run-local PML and active
   capture before launch; never admit from an old verified manifest. If an actual
   trusted-tool UAC prompt requires confirmation, do not bypass it and record the
   exact user-only prerequisite. Launch only owned disposable slot3, then verify
   PID/argv/image, Client hash, stable owned HWND, loaded L3_1 frame and foreground;
   recheck user activity before every input. Before transition input require
   run-local nonempty screenshot/content positive controls and a source/calibration
   mapping for an active strict-interior T38 point. Bind the live receiver through
   retained static evidence plus read-only runtime identity; never guess screen
   coordinates. Observe hit-test, `WD_LoadArea`, L3_2 arrival and native actor
   landing, or stop at the first missing predicate. Retain pre/post frames, samples,
   source/resource hashes and verified owned cleanup.
2. **2406 — exact-edge port consumer acceptance.** Directly observe the production
   viewer's non-null supported Player, exact entry `(24,154,7)`, preserved unrelated
   session populations and one stale/invalid refusal followed by same-receiver
   retry. Correct stale title/status text so supported PORT_ONLY actor state is not
   described as absent. Compare with native artifacts only if2405 obtained them;
   otherwise state that no native differential was possible. Run only directly
   affected T38/travel/viewer checks. This arm remains background-safe and does not
   wait for native acquisition.
3. **Review at 2406 or earlier achieved acceptance.** Close COMPLETED only for one
   native transition plus the accepted exact-edge port differential. If a native
   predicate remains unobserved, retain any accepted port result and close PARTIAL
   at that first missing predicate; do not manufacture extra starts or claim parity.

## Observable acceptance

- Prelaunch checks do not require an owned foreground target or any historical
  `capture_verified` run. The current fresh run must prove its own active approved
  Procmon/PML capture before owned launch; target image, window, foreground and
  screenshot/content controls are verified afterward and before transition input.
- One authenticated L3_1 frame produces a source/calibration-mapped T38 input.
  The exact receiver/hit-test and `WD_LoadArea` handoff are observed, followed by
  L3_2 arrival and native actor state/landing. PID/argv, screenshots, samples,
  source/resource hashes and cleanup are retained.
- The production port consumer directly exposes non-null supported Player state
  at `L3_2_e_L3_1 (24,154,7)`, preserves unrelated session populations, refuses
  one stale/invalid request before mutation and accepts a same-receiver retry.
  Visible title/status no longer contradicts the supported port actor.
- Native and port results are compared only for this edge. Any port repair is
  source/evidence-backed and covered by focused T38/travel/viewer checks.
- No native launch/input/capture occurs if the operator is active, STOP is set,
  ownership is ambiguous, current-run capture proof is absent, target identity
  cannot be authenticated or input mapping lacks a positive control.

## Necessary reuse and boundaries

Reuse `tests/test_c393_exact_edge.py`, `tests/test_c393_viewer_handoff.py`,
`tests/test_travel.py`, `replay/travel.py`, `replay/input_play.py`, configured
slot3, `automation.monitored_run`/`goldenctl`/lifecycle, the supported slot3
controller primitives and evidence915/917/2400/2401. Replace C394's historical
manifest-absence assertion; do not create a second driver or retain a gate-only
fixture as consumer acceptance.

No new save schema, generalized travel, native parity beyond this edge,
P55/Vega/Konal, quest/Diary installation, commerce, equipment/combat or
speculative optimization. Protected roots remain immutable; executable runtime
only `runtime/disposable/work`. User assistance is not required unless an actual
trusted-tool UAC prompt appears. Immediate safety stop remains authoritative.
Early review is allowed for achieved acceptance, decisive source refutation,
materially invalidated scope, necessary protected-file change or repeated
equivalent failures with no useful in-plan alternative.

Latest review: `reviews/review-RE-C394-r1.md`. G4 remains PARTIAL.
