<!-- re-plan {"cycle_id":"RE-C085","revision":1,"status":"active","type":"PORT_ONLY resource-backed scene overview camera navigation in the existing RL_5 viewer","global_milestone":"G2","baseline_iteration":1392,"review_baseline":1392,"N":3,"latest_review":"reviews/review-RE-C084-r3.md"} -->

# RE-C085 — Navigate the existing RL_5 scene through an overview

## Coherent outcome and accounting

In the EXISTING RL_5 playable Tk viewer, expose a resource-backed scene overview
with the live camera rectangle and selected mover marker. An ordinary pointer
click selects a clamped camera view through the existing shared camera action;
it NEVER moves an entity, selects a dialogue target, attacks, travels or reveals
native world state. Then use the current camera for supported movement and the
existing Zemfira dialogue/party-policy route in the SAME session.

This is a new PORT_ONLY navigation capability, not a native minimap reproduction,
another terminal, a diagram-only fixture or a renamed door/attack/equipment hunt.
The port's decoded scene is not native fog-of-war or actor-discovery semantics.
Keep captured/admitted scene, movement, identity and presentation limits explicit.

C085r1/G2/N3, baseline/review1392, cycle0/10, interval0/3;
first1393, mandatory review no later than1395. N3 is a maximum, not three required
fragments. All substantive starts, including failed/interrupted work, count;
hard cycle max10. Local producer/harness repair and dependency following inside
this outcome need no review. No attendance-only starts or polling.

C084 CLOSED PARTIAL finalr3/G2,1383–1392=10/10, all ten PARTIAL, none unfinished/
failed/interrupted. ALL four original door acceptance items UNMET; no new gameplay.
Slot0 selection/Temple preview/save-area metadata supports an L1_3 scenario,
not a current live door identity/action/result/reverse. No r4/start11/renamed
door-target/trigger/admission hunt. C082/C083 stay PARTIAL10/10 and parked;
C081 stays COMPLETED with zero original open gates. Other verdicts unchanged.

## Necessary inputs and reuse

1. Reuse the current configured RL_5 scene/resource resolver and decoded scene
   composition in replay/scene_render.py and replay/input_play.py. Bind overview
   dimensions to the SAME scene used by the ordinary viewport and to the existing
   GroundMovement scenario scene_size/viewport_extent. Resolve any discrepancy
   before accepting map input; no arbitrary independent atlas or guessed transform.
2. Reuse GroundMovement.camera, controlled.world_position, pan_camera and the
   existing viewer pan_viewport/follow path. Overview click means center the
   viewport on that selected scene point, clamp to existing camera bounds and
   disable follow just as ordinary manual pan does. Publish camera/target/overlay
   updates together through existing refresh, not a second independent camera.
3. Reuse the actual displayed overview image rectangle for pointer mapping at the
   supported scales and after ordinary layout changes; margins/outside points
   are not map input. Label the control and markers PORT_ONLY. Do not map scene
   clicks into the overview or let overview clicks fall through to world actions.
4. Reuse existing selected mover, supported terrain/occupancy/routes, current-camera
   Zemfira target projection, generated dialogue, party and stored policy. No
   new native actor/proximity admission, unrestricted route or VM is necessary.
5. Reuse existing actual Tk acceptance/capture/foreground/cleanup conventions and
   inspectable supported state. No new observer framework, renderer or floor.
   If an equivalent overview producer exists, integrate it instead of duplicating.

## Joined dependent execution

Start with a compact source-to-consumer coordinate contract: current scene extent,
viewport extent, camera origin, mover world position and fitted overview rectangle.
Build the smallest resource-backed static overview from existing decoded scene
content; cache per scene/size. Draw live camera/player overlays from current state.
Do not re-decode/resample the whole scene on every movement tick or copy hidden
actor state into an invented native minimap.

Integrate ordinary click-to-camera into the existing RL_5 window and shared camera
action, including current-scene/current-widget/context gates. Complete the first
usable path and run it in the same substantive iteration where feasible; do not
close separate starts for finding dimensions, a marker, callback or clamp query.

Drive actual pointer navigation to two distinct views (including an edge-clamped
case), show matching main-scene/camera/overview pixels and markers, then execute
supported ordinary movement and current-camera Zemfira entry/order/close. Retain
the SAME mover/session/party and observe that a subsequent overview operation uses
the progressed state. Compare mapping and camera bounds independently from raw
dimensions/input coordinates, not the new callback's own result as oracle.

Exercise relevant no-mutation refusals and one connection-only camera-application
failure, restore the exact callable and retry the SAME click in the SAME session.
One joined observing drive plus ordinary accessibility at the other supported
scale; do not manufacture a repeated full matrix/check count or checkpoint task.
If attended, perform useful background-safe implementation/producer work and leave
actual GUI acceptance unclaimed; do not steal foreground or spend starts polling.

## Observable intended-consumer acceptance

- Ordinary configured RL_5 viewer displays a readable resource-backed overview,
  PORT_ONLY label, current camera rectangle and selected mover marker. Independent
  source dimensions and actual image geometry account for the overlays and click
  transform. Actual pixels, not only getters/event counters, demonstrate consumption.
- Actual pointer clicks in the overview select two distinct camera views, including
  clamping at an edge; main-scene content and rectangle change coherently. The
  selected mover's world/cell/route and owner/dialogue/party/policy state do not
  change from camera navigation; follow is disabled through ordinary manual-pan
  policy. Existing pan/follow remain usable and their changes update the overview.
- In the SAME viewer/session, complete supported movement to a new settled cell;
  player marker tracks that world position independently of the camera. Current-
  camera Zemfira targeting reaches the existing generated order route and closes
  with its supported party/policy state. Subsequent camera navigation retains the
  progressed mover/session and correct target projection; no reset/teleport.
  Native identity/proximity/AI/path parity is not claimed.
- Outside/margin, stale/foreign-scene, active-dialogue, moving or competing-window
  overview requests refuse without supported-state mutation or world-click
  fallthrough. A connection-only camera-application failure preserves camera,
  follow, mover and full supported session state. Restore the exact callable and
  retry the SAME ordinary pointer action in the SAME session; apply once.
  If required-source loading is introduced/changed, exercise that actual source
  refusal, byte-exact same-path restoration and ordinary retry; no unrelated matrix.
- Retain actual before/click/after/edge/movement/continuation images and delivered
  input boundaries, independent coordinate/state comparisons, finite consumed code/
  resource/configuration pins and attributable normal exit/cleanup. One exercised
  supported scale for the joined fault drive and ordinary accessibility at the
  other; no mandated test/session count. Update user-facing docs with limits.
  Parent runs relevant checks after owner work; unit/fixture passes alone do not
  close intended-consumer acceptance.

## Boundaries, review and continuation

One scene-local PORT_ONLY camera-navigation surface. No native minimap/fog-of-war,
world discovery, extra movement domain, actor visibility/pose, combat, equipment,
door, loot/trade, travel, save/checkpoint schema or natural-admission work.
No reopening C023/C029/C038/C040/C044/C049/C052/C056/C058/C060/C062/C063/
C077–C080/C082–C084 acceptance under a map/renderer/identity prerequisite.
No general atlas, new viewer/terminal, renderer/depth rewrite or global native
camera contract. Existing checkpoint behavior remains unchanged; do not claim a
new persistence guarantee for this view-only control.

Review early only for achieved outcome, material route/scope invalidation,
necessary protected-file change or repeated equivalent failures with no useful
in-plan alternative. Mandatory review by1395/N3; every revision preserves all
starts and unchanged acceptance, and cycle max10 requires honest closure/reselection.
Optimization UNMEASURED; do not assert speed/cost benefit from unlike probes.

Resolve paths with automation.host_paths; guard project writes outside immutable
roots. Runtime mutation only runtime/disposable/work, outputs under runs/. Live
STOP/mode/one-primary/unattended/foreground/cleanup gates remain; only operator
clears STOP. No user-only prerequisite/new approval gate or role/driver change.
UA-C023-ATTACH optional/dormant; UA-OMO-VERSION fulfilled. LOOP unchanged.

Latest review: reviews/review-RE-C084-r3.md; close_partial,
cycle_closed:true, acceptance_met:false/project_complete:false.
Verbatim final C084 plan/all ten reports/closure: reviews/archive/RE-C084/.
Recovery: reviews/transitions/RE-C084-to-RE-C085.pre-transition.json.
Ready genuine-cycle receipt LAST: reviews/transitions/RE-C084-to-RE-C085.json.
Closed-C084 reporter inputs: reviews/archive/RE-C084/reporter-inputs.json.

Default verifies actual specialist bridge and verify-transition, preserves factual
Iteration1392/all lessons/high-water and C084 starts1383–1392, aligns ONE NEXT to
C085r1/G2/N3 baseline/review1392,zero starts,first1393/by1395, then activates.
Dispatch ONE existing re-results-reporter @task for CLOSED C084, verify/acknowledge
before1393; no reporter for prior superseded revisions. Re-read live shared gates
and continue under the existing authorized native driver; no second primary.
Reviewer does not edit STATE/status/RESULTS_RU/code/evidence, run game/RE/tests/
builds/agents, apply activation, stage or commit.
