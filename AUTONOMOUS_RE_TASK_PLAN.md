<!-- re-plan {"cycle_id":"RE-C374","revision":1,"status":"active","type":"Production moving-actor retarget through the actual Journey marker callback","global_milestone":"G2","baseline_iteration":2324,"review_baseline":2324,"N":3,"latest_review":"reviews/review-RE-C373.md"} -->
# RE-C374 r1 — Production moving-actor retarget consumer proof

## Outcome and accounting

Complete C366's implemented moving-actor marker retarget through the actual
production Tk callback. C366 landed the narrow gate but never exercised the
exact P756→P551 route, registration refusal/retry or reply568. C365 now supplies
a materially different, safely available real-widget/mocked-mainloop child
pattern; use it instead of another desktop probe, anchor-only start or cloned
handler.

C373 final r2 is CLOSED PARTIAL at5/10; its unused ceiling starts do not
transfer. Cycle baseline/review baseline2324; **N3, starts2325–2327 maximum**.
Review and genuinely close at2327 whether acceptance is complete or partial.
N is a ceiling, not a quota. Default verifies/activates the C373→C374
transition, aligns STATE, waits for acknowledged C373 reporting, passes live
STOP/owner/workflow gates, then runs
`python tools/re_workflow.py begin --iteration 2325`.

## One integrated outcome

1. **Actual production callback child.** Extend
   `tests/c365_panel_roundtrip_child.py` into a focused C374 child. Reuse
   C331/C332's earned walking `l10_5` state; do not inject owner, coordinates
   or a hand-built session. Capture the real `PlacedTerminalSession`, create
   real Tk widgets through production `input_play.main`, and deliver a Tk
   `<Button-1>` event to the actual bound image-label callback at a current
   marker box. A small shared callback seam is permissible only when the
   widget binding still traverses it; no cloned handler, replaced planner/VM
   or direct `session.run` substitute.
2. **Reached A→B retarget and refusal.** Bind A to a source-backed current
   actor with a reached multi-step plan (`L0.P756_killer2` if reachable) and B
   to `L10.P551_Debted_Woman (43,109)` with a distinct path from A's presented
   XY. Let A advance on its own token, then send B's event while A is MOVING.
   Inject one named, one-shot B timer-registration refusal after B's plan is
   built. Immediately compare A's token/timer, presented XY, selection, frame,
   owner/progress and requests; restore the exact binding and retry the same B
   event. A must retire once; a stale A callback must not move B or open A.
3. **Authored continuation.** Drive the accepted B token through the production
   tick/arrival path to the ordinary P551 offer5077/568 and invoke the actual
   reply control. Consume568 exactly once, commit
   `L13_female1_povtor=1.0`, retain `L12_Colonel_povtor=1.0`, `532×1 + 812×1000`,
   ordered requests and all unrelated progress. Repair only defects reached by
   this callback route.

## Observable acceptance

- A distinct child process creates real Tk widgets and invokes production
  `input_play.main`; the actual label-bound marker callback, production motion
  publisher/tick, planner, session loader and reply consumer remain in use.
  Tests may replace `Tk.mainloop` and deterministic timer driving only.
- Retain the source-backed A/B rows, reached plans, child PID, event coordinates,
  before/refused/retry/arrival projections and named diagnostic. A advances;
  B retargets without Stop or Go; the one-shot refusal leaves A live and B
  unpublished; the identical B event succeeds after restoration.
- The stale A token is STOPPED/retired exactly once and cannot advance B or
  open A. B reaches P5515077/568; reply568 produces only the declared
  `L13_female1_povtor` delta with owner, ledger, ordered requests, `L12` and
  diary unchanged. Tk callback exceptions are captured and empty after the
  named refusal is handled.
- Preserve named same-actor, stale/ambiguous-row, open-page and exit-motion
  refusals plus prior ground behavior. Focused directly affected
  actor/ground/exit tests pass; a broad skipped/error-heavy Tk file is not
  acceptance.
- This is calculated PORT_ONLY widget-consumer evidence. Programmatic Tk event
  delivery is not OS pointer input, foreground proof, screenshot/visual proof,
  native admission or native/captured parity.

## Dependent work and checkpoints

- **2325:** land the distinct-child actual marker-event route, bind reached A/B
  plans and observe the positive A→B retarget. Do not stop at a fixture, source
  assertion or exported detached callable.
- **2326:** reach the one-shot B registration refusal, retain the immediate
  A-preservation projection, restore the exact binding and prove same-event
  retry plus stale-A rejection. Repair only a reached product defect.
- **2327:** complete B arrival and P5515077/568 with exact progress retention,
  reconcile focused regressions/evidence, then review and genuinely close.
  No new schema, source census, generic persistence or renamed continuation.

## Necessary reuse and boundaries

Reuse `tests/c365_panel_roundtrip_child.py`, C331/C332 earned walking inputs,
`replay/input_play.py::journey_marker_click`, `journey_actor_plan`,
`journey_publish_motion`, `journey_motion_tick`, `journey_finish_actor` and the
existing P551 reply consumer. Do not reopen C373's Journey Load transaction,
C371 native-fixture admission, C362 Journal/child-text work or C352/C363/C364
P55 stock research.

No native GoldenLand launch/debugger, native save parity, OS pointer input,
screenshot/visual claim, new checkpoint schema, installed quest/Diary,
commerce, Vega, whole-world restore or optimization claim. Protected roots stay
immutable. Default may repair local harness issues within this outcome without
review. Early review only for achieved outcome, materially invalidated
route/scope, necessary protected-file change, repeated equivalent failures
without a useful in-plan alternative, or immediate safety stop. User assistance
is not required.

At2327, close `completed` only if the actual callback retarget, one-shot
refusal/same-event retry, stale-A rejection and P551 continuation are all
observed; otherwise close `partial` with the exact reached behavior. G2 remains
PARTIAL.

Latest review: `reviews/review-RE-C373.md`.
