<!-- re-plan {"cycle_id":"RE-C025","revision":1,"status":"active","type":"PORT_ONLY movement/view integration","global_milestone":"G6","baseline_iteration":1002,"review_baseline":1002,"N":3,"latest_review":"reviews/review-RE-C024-final-after-1002.md"} -->

# RE-C025 — Keep the calculated RL_5 mover in view and commands world-correct

## Coherent outcome, baseline and budget

Deliver an explicitly opt-in **PORT_ONLY follow-controlled-entity camera**
through the existing playable RL_5 viewer. Calculated movement must feed the
actual viewport, and subsequent ground clicks must use that updated view to
command the intended supported world cell. A camera helper or image fixture
without the real movement/input consumer is not completion.

**G6; baseline/review baseline1002; N=3 unique substantive starts**, including
failed/interrupted/research-only work; initially0. N is a maximum, not a quota.
Activation awaits default's independent verification/activation of
`reviews/transitions/RE-C024.json`; no substantive start before activation.
The three dependent checkpoints below are not three one-query assignments.

RE-C024 r1 genuinely closed **blocked999–1002,4/4 research-only** with voice
acceptance unmet and no production/audio/gameplay change. Its native voice
outcome is not continued, renamed or budget-extended here. Final review:
`reviews/review-RE-C024-final-after-1002.md`; exact plan/reports/closure:
`reviews/archive/RE-C024/`. The earlier review remains unchanged.

## Actual baseline and required reuse

- `replay/ground_movement.py:GroundMovement.controlled` resolves the selected
  registered entity. Its calculated position, route and clock are existing
  production inputs; captured native samples/arrivals are comparison data,
  never follower/position/command inputs.
- Reuse `camera`, `screen_to_world`, `pan_camera`, `command_screen` and `advance`
  coherently; keep one authoritative view origin rather than a competing
  renderer/input camera. A camera-only action must not mutate entity float,
  route, destination, heading, occupancy or processed tick clock.
- `replay/input_play.py:compose_movement_view` crops the composed world using
  that camera. `movement_tick`, `on_ground_click` and `pan_viewport` are the
  actual tick/input/render callers. Read their refresh/status and all affected
  callers before changing them, including scale1/2 and manual controls.
- The existing RL_5 frame is1024×768 with world viewport1024×720; the current
  ground-input exclusion begins at y630 to protect the HUD. Reuse the actual
  unobscured ground band, scenario scene dimensions and frame/scale transform,
  not the central-80% crop of other modes. Maintain screen-space HUD/controls.
- `tests/test_ground_movement.py` and the retained RL_5 scenario/route
  comparisons independently observe calculated positions, ticks and target
  transforms. Reuse those expectations, without requiring their independent
  manual-camera assertions to become native-follow assertions.
- `replay/README.md` documents bounded terrain/fixed native occupancy and
  southwest/axis indirect-route support. Preserve those exact limits, rejected
  targets and the separately labelled frozen synthetic occupancy control.
  Do not turn this into a new movement, save/admission or L1_3 terrain campaign.

## Dependent work and intended-consumer acceptance

1. **Close the existing position→view→command contract.** Read the selected
   entity, scene/viewport dimensions, composition, tick/refresh, scaled event
   conversion and HUD exclusion together. Establish an observing baseline for
   an existing supported RL_5 movement and manual-pan/second-click sequence.
   Use existing admitted inputs and independent expected movement states.
   Implement the bounded policy in this same work when the interfaces suffice;
   do not spend an iteration merely naming the camera methods or building a
   fixture. No new native launch/Ghidra prerequisite is selected.
2. **Integrate one supported PORT_ONLY follow action end to end.** Add a
   visibly labelled opt-in viewer control, off by default so existing manual
   behavior remains. On enable/re-enable, center the current controlled entity
   in the unobscured ground band and clamp the camera to scene/viewport bounds;
   on calculated position changes, apply that same policy. At clamped edges,
   obey bounds rather than promise an impossible exact center. Manual
   H/J/K/L/buttons disable follow before panning; re-enable reacquires the
   same selected entity. This explicit port policy has no native smoothing,
   lag, dead-zone or camera-parity claim. Reuse the existing world compositor,
   current camera input transform, refresh/status and lifecycle; migrate all
   affected callers/tests and launch/coverage documentation together. Avoid
   another camera framework or per-tick world-state mutation.
3. **Exercise actual intended consumers and observing controls.** In fresh
   actual Tk RL_5 sessions at scale1 and2, enable follow, send an existing
   supported ground command through its real callback, observe calculated
   position and rendered camera change, then issue a second supported click
   after that camera change. Verify the exact intended destination and
   calculated arrival, not merely a changed screenshot or helper return.
   Observe the actor in the unobscured ground region, expected clamping, fixed
   HUD, manual disable/pan, and re-enable/reacquire without changing world
   state. Keep unsupported/blocked terrain, HUD and modal-input rejection;
   do not bypass a guard to make the scenario pass. Compare the same world
   command/tick sequence with follow off/on: float position, route, heading,
   occupancy and clock must agree. Reuse independent native movement
   expectations without claiming native camera fidelity. Ablate the follow
   producer→render connection and separately stale the post-pan click origin
   in controlled observing checks; acceptance must fail, then pass on restore.
   Keep all ablations out of production and close owned Tk callbacks/windows.

**Completed means** a usable labelled action through calculated movement,
actual scene composition and subsequent world-correct commands, with actual
Tk evidence at both supported scales, independent movement regressions and
observing ablation/restore. No helper-only test, prerecorded moving sprite,
camera coordinates logged without rendered output, or screenshot without
command/arrival observation meets acceptance.

Required documentation must distinguish native-supported bounded movement,
captured scenario/occupancy admission, proxy actor art, and the new PORT_ONLY
camera policy. It is a presentation/input improvement, not new world areas,
natural actor admission, native camera following or whole-game progression.
No physical performance or speedup claim is selected or implied.

## Review, stops and boundaries

Default may repair local tests/harnesses, follow needed existing callers and
change implementation methods within this target without per-iteration review.
Review on achieved outcome/N, materially invalidated route/scope, necessary
protected-file change, or repeated equivalent failures with no useful in-plan
alternative; immediate safety stops remain. Do not manufacture three starts.

Do not resume C024 source/Type12/voice/resource tracing or alter calculated
audio timing. C023 travel, C017 admission, C020 terrain, P382 equipment, Ivlis
invocation, checkpoint polish and repeated farewell/tooltip conformance remain
paused. No full native camera subsystem, unrestricted terrain, dynamic NPCs,
new save format, cache/telemetry/optimization framework or user approval gate.
Optional dormant `UA-C023-ATTACH` cannot block this executable port route.

Resolve project roots through existing host configuration; immutable inputs
remain read-only and intentional outputs stay under project_root. Follow
applicable Tk ownership/smoke rules when the implementation owner verifies.
Any separately justified native experiment requires its own applicable safety
procedure and does not revive exhausted budgets. No protected-input writes,
policy/model-map changes, `/loop` or invented native state.

## Strategic handoff

The integration change is deliberate: the selected position producer and real
render/input consumers already exist, so the bounded implementation does not
wait on another unidentified native serializer/service. PORT_ONLY policy is
honest and independently useful, not a claim that C024 succeeded.

C024 consumed4 starts with0 voice contracts/production changes; C023 consumed10
with0 continuity observations. These are observable fragmentation proxies,
not CPU measurements or proof either native feature is impossible. Usage/time
unavailable; no measured speedup. Reuse existing actual-viewer lifecycle rather
than select another query/harness-only cycle.

Default verifies/activates the ready C024 transition, aligns STATE high-water1002
and its sole NEXT without compaction, and dispatches exactly one C024 reporter
from the final-r1 archive, complete reports, final review and blocked closure.
No new RE before verified activation; parent checks actual OMP routing metadata.