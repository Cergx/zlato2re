<!-- re-reports {"cycle_id":"RE-C028","revision":1,"review_baseline":1012,"N":3} -->

# Active autonomous RE iteration reports

RE-C028 r1, G2, baseline/review baseline1012, N3; **0/3 starts consumed**.
Target: keep the existing RL_5 movement consumer live across the retained
return/replan failure and a subsequent valid command. Preserve bounded route
support, native-backed float/clock/oracles and observing presentation/follow.
No C028 implementation, new route family or consumer acceptance is claimed yet.

RE-C027 genuinely completed1009–1012, final r4, **4 unique starts**, final
interval1/2 at review baseline1011. Four canonical completed reports and starts,
including1012 exactly once, were archived verbatim and byte/hash verified before
this reset: `reviews/archive/RE-C027/task-plan-r4.md`, `iteration-reports.md`,
`closure.json`. Earlier revision archives/dispositions remain immutable; stale
activation prose and earlier overclaims are qualified by the final review.

Delivered behavior: admitted resource-backed RL_5 idle/walk/facing presentation,
actual scale1/2 normal scheduled-display proof, follow/current-camera continuity,
retained native movement oracles and occupancy-value differential.1012 closes
the display-linked ablation: frozen16/20 samples, one appearance with live world
translation and required failure; restored18/22 samples, four moving row6
appearances and required pass; zero reconstruction mismatches in both windows.
This is PORT_ONLY presentation, not natural admission/native animation parity.
The southward return/replan assertion remains a separate unverified-cause hazard,
selected for bounded recovery in C028 rather than silently repaired or forgotten.

Review: `reviews/review-RE-C027.md`; transition: `reviews/transitions/RE-C027.json`.
Default must verify/activate, align STATE high-water1012 and sole NEXT, then
dispatch one closed-C027 results reporter and await verified acknowledgement
before C028 RE. No activation, reporting completion, RE start, native launch or
STOP change is claimed here; live pending/ack status belongs to default.

Append canonical start/report markers below through `tools/re_workflow.py`.

<!-- re-start {"iteration": 1013, "iteration_id": "Iteration1013", "cycle_id": "RE-C028", "started_utc": "2026-10-20T01:41:21.759484+00:00"} -->

<!-- re-report {"iteration": 1013, "iteration_id": "Iteration1013", "cycle_id": "RE-C028", "outcome": "completed", "body_sha256": "5441a326ffb14c6d72208dd692f16bae59d6723b1cb8975cd18b1b6b1488cd0e"} -->
# Iteration1013 — RE-C028 r1, G2: bounded live-consumer recovery for the retained RL_5 return/replan failure

## What was recovered

The retained ground truth (`runs/iteration1009-presentation/observed-mover-assertion.txt`)
recorded a frozen RL_5 viewer: the south return `(76,68)->(76,77)` was accepted, the
controller walked south to world `(918,697)`, and then the viewer's own movement tick
raised a bare `AssertionError` that escaped `ground_movement.advance()`, which only
catches `UnsupportedRoute`. The tick stopped rescheduling, so the world froze with
`moving=True` and every later click was ignored. Its cause was explicitly recorded
as an UNVERIFIED candidate follow-up.

Iteration1013 reproduced that failure exactly against the pre-repair modules and
recovered the mechanism:

The actor walks south from `(76,68)` toward the destination cell `(76,77)`. On the
tick whose published float crosses into `(76,77)`, `_publish_step` recomputes the
prospective `next_cell` `(76,78)`, whose 3x3 footprint is occupied by actor 2.
`_check_route_cell` therefore asks the planner for an occupancy replan. At that
moment `current_cell == destination == (76,77)`, so the request is a route from the
destination cell **to itself**. The recovered native planner answered that self-route
with the degenerate one-cell route `[(76,77)]`; `_select_segment` then computed a
segment with displacement `(0,0)` and a bare `assert dx or dy` fired. `advance()` only
catches `UnsupportedRoute`, so the `AssertionError` escaped into the Tk callback and
killed the tick.

Observed pre-repair trace at the failure: `current_cell [76,77]`, `next_cell [76,78]`,
`destination [76,77]`, `obstacle_next_cell 2`, route after replan `[[76,77]]`,
`route_index 1`, `route_retry 1`, `float_world [918.70947265625,697.557861328125]`,
`stop_world [918,697]`, `_select_segment` target `[76,77]` with delta `[0,0]`,
raising `AssertionError` and leaving the world frozen at `moving=True`.

The retained native route-comparison window
(`evidence/scenarios/slot1-rl5-route-comparison.json`, segment `route-forward`)
corroborates the correct shape: the native actor parks at `current_cell [69,78]` with
`next_cell [69,78] == destination [69,78]` and performs **no** recovery — it never
enters the cell beyond its destination and never replans from its destination to itself.

## What was repaired

Three coordinated boundaries, all producer/consumer side:

1. **Producer** — `replay/ground_routes.py`: `NativeRouteWorld.plan` returns `None`
   when `start == destination`. A route from a cell to itself has no walkable waypoint,
   because the actor already stands there; the native route buffer duplicates its
   terminal destination, so that request cannot be answered with a walkable route and
   must not be answered with one.
2. **Movement** — `replay/ground_movement.py`: `_check_route_cell` returns early when
   `current_cell == destination`. The route is complete; the occupied prospective cell
   lies beyond the destination and must not be entered, and replanning there would ask
   the planner for a self-route. This matches the mover's own completion condition in
   `advance()` and the retained native arrival samples.
3. **Consumer** — `replay/ground_movement.py`: `_select_segment` raises the module's
   existing `UnsupportedRoute` contract for a zero-displacement waypoint instead of a
   bare assertion, so a degenerate producer result reaches the explicit bounded
   stop/error path (`route_error` set, `moving=False`, velocity reset) instead of
   aborting the consumer. `command_screen` catches that same contract around the
   initial segment selection and restores the previous
   destination/route/index/retry/error/heading, so a rejected command leaves the active
   destination, published float and processed clock untouched.

Explicitly not done: no broad `AssertionError`/`Exception` catch in Tk; no
special-casing of the observed target `(76,77)`/`(76,78)`; no route-domain guard
weakened (the occupied-cell replan path, the conservative replan slice, the
southward-indirect rejection, the HUD band exclusion and the unsupported-terrain
rejections are unchanged); no snap, route, occupancy clearance or arrival invented
(published floats and the processed clock are unchanged); no new routing capability
(southward indirect routing stays rejected, the supported direct-ray domain is
unchanged).

## How it was verified

**Observing regression** (`tests/test_ground_movement.py`) drives the real producer
chain — the admitted `iteration1006-northeast-detour-command` snapshot, the real
`GroundMovement` planner and segment selector — through the retained three-command
sequence. Against the pre-repair modules it fails with the retained `AssertionError`
inside `_select_segment`, so it reproduces the old defect rather than a fixture-only
failure. A deliberate narrow reintroduction of only the route-complete guard in
`_check_route_cell` also fails it, so the regression observes the recovered boundary
specifically and not merely "an exception stopped happening". After restoration all
four new tests pass, and the whole movement module suite is 25/25.

**Actual consumer** (`runs/iteration1013-return-recovery/viewer_verify.py`): fresh real
Tk RL_5 sessions at scales 1 and 2, the retained admitted1006 world input, driven by
real `Label <Button-1>` clicks through the viewer's own ground bind. 19 ordered events,
`clean_exit true`, 0 errors at both scales.

- The already-supported NE detour still arrives at the retained native oracle
  (cell `(76,77)`, float `(915.74755859375,697.521728515625)`, heading 6).
- The already-supported north extension still arrives at the retained native float
  `(918.70947265625,617.557861328125)`.
- The retained failing return now completes: world `(918,697)`, float
  `(918.70947265625,697.557861328125)`, `current_cell == next_cell == destination ==
  (76,77)`, `moving=False`, `route_error` null. The viewer's own movement tick kept
  rescheduling through the return (scale 1: 65 -> 99 tick calls, scale 2: 80 -> 119) and
  no unhandled traceback escaped into the consumer.
- A subsequent valid command still moves, animates (>=2 distinct walking frames in one
  direction row) and settles, with no route error.
- A rejection during an **active** movement leaves the active destination, published
  float, velocity, processed clock, heading and moving flag byte-identical; the
  unsupported click reports the honest bounded error and the HUD-band click issues no
  command at all.

**Honest separation of classes.** The NE detour and north extension arrivals remain the
retained native-corroborated oracles. The southward return's arrival float is
**PORT_ONLY calculated** recovery: the retained native capture covers the north/east
detour and the north extension, not a southward return. The native-corroborated facts
used for it are the route shape (the native `clear-return` window shows a southward
direct ray with the duplicated terminal destination) and the arrival shape (the native
actor parks at the destination cell with `next_cell == current_cell == destination`).

**Suite.** `python -m unittest tests.test_ground_movement` — 25 tests, OK.
`python tests/run_all.py` — 382 tests; the only two failures are pre-existing and
unrelated to this iteration: `tests/test_cscript_dialogue_subset.py` raises the
unmodified file's `NameError: _calculated_retained_kotar_repeat`, and
`tests/test_kotar_reply_focus_preflight.py` pins `automation/lifecycle.py`, which is
dirty in the working tree from unrelated work.

**Cleanup.** The verifier exited through its own owned Tk shutdown; the only stderr
noise is the pre-existing Tk `focus_force()` teardown traceback that is also present
in the retained C027 run log. No GoldenLand/DXWnd/native process was started. Owned Tk
windows were destroyed on Quit and the harness restored every patched tkinter entry
point.

## Documentation

`replay/README.md` now states the three route boundaries separately (a self-route has
no walkable waypoint; the route is complete at the destination cell; a zero-displacement
waypoint fails closed through `UnsupportedRoute`), names the retained failure it
repairs, and records the Iteration1013 consumer acceptance including the explicit
PORT_ONLY label on the southward return's arrival float.

## Status and next

The C028 r1 outcome — a bounded live-consumer recovery contract, demonstrated in the
real RL_5 consumer at both scales with an observing regression that fails on the old
defect — is achieved. No cycle closure, successor selection or results report is
claimed here; that belongs to the review workflow. The accounting keeps this as the
first C028 start (1 of 3).
<!-- /re-report -->

<!-- re-start {"iteration": 1014, "iteration_id": "Iteration1014", "cycle_id": "RE-C028", "started_utc": "2026-10-20T05:41:25.854782+00:00"} -->

<!-- re-report {"iteration": 1014, "iteration_id": "Iteration1014", "cycle_id": "RE-C028", "outcome": "completed", "body_sha256": "d7a173ec0add2d7705054f06920354cb22060d87dd5eb6f128e8eee02f30d185"} -->
# Iteration1014 — RE-C028 r1, G2: the composed RL_5 consumer acceptance of the repaired movement contract

## What this iteration was

Iteration1013 repaired the retained RL_5 return/replan failure and demonstrated the
recovery at scales 1 and 2, but the RE-C028 r1 review accepted the repair while
judging the CONSUMER ACCEPTANCE incomplete. It named three gaps, and it recorded
that the review's own inspection saw a *failing* scale1 artifact — which turned
out to be the file my old-code ablation had overwritten, not a defect in the
repaired code (already disclosed in `evidence/product-iteration-1013.json`).

The three gaps were:

1. an attributable scale1/2 recovery, with the real follow/current-camera input,
   the modal exclusion and the scheduled DISPLAYED movement/idle proof;
2. a displayed temporal proof that is display-based rather than selection-based;
3. attributable callback-error capture rather than an unpopulated counter.

Iteration1014 closes all three. No production code changed.

## What was exercised

The harness is `runs/iteration1014-acceptance-composition/viewer_verify.py`, re-derived
from the corrected Iteration1013 harness (phase-tagged callback capture, 20-field
rejection comparison, source-identity pinning, `--run-tag`) and extended with the
composition phases. Its output goes to its own run directory; the Iteration1013
artifacts were not touched.

Both scales ran the same ordered sequence through the REAL viewer and its REAL
bindings: idle start → NE detour → north extension → the retained failing return →
the real follow button → a command issued from the moved camera → the stationary
idle window → a rejection during an active movement → manual pan → the inventory
modal → finish. 28 ordered events, `clean_exit:true`, 0 errors at both scales.

**Attributable recovery.** The NE detour still arrives at the retained native oracle
`(915.74755859375,697.521728515625)` heading 6, and the north extension at
`(918.70947265625,617.557861328125)`. The retained failing return still completes
with an honest status: world `(918,697)`, `current_cell == next_cell == destination
== (76,77)`, `moving=False`, `route_error` null, and the viewer's own movement tick
kept rescheduling across the command. Each result JSON pins the SHA-256 of all six
dependency files and of the harness itself.

**Real follow and the current camera.** Invoking the real *Enable camera follow
(PORT_ONLY)* button right after the repaired return — where the actor's float is
`(918.709...,697.558...)` in cell `(76,77)` — moved the camera `(176,294) ->
(176,342)`, which is the same camera the retained Iteration1008 capture reached. The
screen point of the retained Iteration1008 target `(78,68)` resolves to cell
`(78,68)` with that camera and to cell `(78,63)` with the stale pre-follow camera:
a five-row discriminator, not a one-row one. A command issued from the moved camera
reached the intended cell and settled.

**Displayed temporal proof, movement and idle.** A marker-exclusion signature over
the actor crop was tried first and REJECTED: on the diagonal route its window-wide
overlay exclusion swallowed every opaque actor pixel (`opaque_pixels 430`,
`compared_pixels 0`), which is exactly the non-discriminating check the review
named. The retained Iteration1012 method is used instead: every sample's SCHEDULED
display is reconstructed from its own retained production state through the SAME
production compositor and compared pixel-exactly, with the display bytes captured
before any forced refresh and the comparison made after the window. The walking
and post-follow windows are pixel-exact with 0 reconstruction mismatches, and the
stationary idle window takes 60 fixed samples at 30ms at an identical world
position with `anim tb_stay`, 12 distinct fed frames AND 12 distinct
scheduled-display frames, ZERO forced refreshes inside the window, and all 60
samples pixel-checked with 0 mismatches. A broken automatic repaint trigger cannot
pass that window.

**Manual pan and the modal.** The real *Pan view down* control disabled follow and
moved the camera without changing the entity's float position. With the inventory
preview modal open, a real ground click issued NO command: all 16 command-relevant
mover state fields were unchanged and the route error status was not even set.

**Rejection during an active movement.** A supported move to `(76,68)` was issued
and, while the mover was genuinely walking, a HUD-band click and an
outside-terrain click were made. All 20 compared mover state fields — including
the route buffer, its index, the retry flag, the turn state, the pending-cell flag
and the camera — were byte-identical before and after, and the walk continued to
its own destination.

**Attributable callback capture.** The harness installs a real
`root.report_callback_exception` hook, and its NON-VACUITY is proven by a
deliberately failing Tk callback that the hook must capture before the real phases
begin (one capture recorded in each artifact). Both runs report 0 acceptance-phase
callback tracebacks; the pre-existing Tk `focus_force()` teardown race is attributed
to the teardown phase rather than appearing as unattributed stderr noise.

## The red/green execution log the review asked for

The review recorded that the "fails on the old defect" claim was author-reported
and that no red/green execution log was supplied.
`runs/iteration1014-acceptance-composition/red_green_log.py` produces one as an
inspectable artifact, and it never modifies the working tree: every RED case runs
against a SCRATCH copy of the production modules loaded into `sys.modules` under
the production names, with the module SHA-256 identical before and after the whole
log.

| case | source | result |
| --- | --- | --- |
| GREEN | repaired production modules | exit 0, 25 tests pass |
| RED-1 | pre-repair modules from git `a171011^` | exit 1 — the retained `AssertionError` in `_select_segment` (`assert dx or dy`) |
| RED-2 | repaired modules minus ONLY the `_check_route_cell` route-complete guard | exit 1 — `next_cell (76,78) != (76,77)`: without the guard the actor would enter the occupied cell beyond its destination |
| GREEN | repaired production modules again | exit 0 |

## Honest classification

The NE detour and north extension arrivals remain the retained native-corroborated
oracles. The repaired southward return's arrival float
`(918.70947265625,697.557861328125)` is **PORT_ONLY calculated** recovery, and the
post-recovery follow-up leg's arrival is PORT_ONLY too: it starts from the repaired
south return rather than from `(76,68)`, so the retained Iteration1008 arrival world
`(942,616)` does not transfer — only the arrival CELL `(78,68)` is the retained
target. The follow camera value `(176,342)` and the target cell `(78,68)` ARE
retained Iteration1008 values. The displayed proof is pixel-exact reconstruction
against the production compositor, not a native-rendered animation identity proof.

## Status and next

The RE-C028 r1 outcome — the original bounded live-consumer acceptance, composed
with the real follow/manual/current-camera input, the modal exclusion, the
scheduled displayed movement/idle proof and attributable callback capture — is
achieved and demonstrated at scales 1 and 2. No cycle closure, successor selection
or results report is claimed here; the review owns that decision.
<!-- /re-report -->
