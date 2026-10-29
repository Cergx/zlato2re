<!-- re-plan {"cycle_id":"RE-C085","revision":4,"status":"active","type":"PORT_ONLY resource-backed scene overview camera navigation in the existing RL_5 viewer","global_milestone":"G2","baseline_iteration":1392,"review_baseline":1401,"N":1,"latest_review":"reviews/review-RE-C085-r3.md"} -->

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

C085r4/G2/N1, original baseline1392, review1401, cycle9/10;
starts1393–1401 all PARTIAL, none unfinished/failed/interrupted. New interval0/1,
first1402, mandatory review after1402 at hard max10. This is the final available
start, not an eleventh-start authorization or another three-part producer drive.
Local repair and dependency following need no review. No attendance-only starts.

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

Review confirms the retained PhotoImage/label/state publication is now present,
and1399 caches fitted static backing with overlays drawn on a copy. These are
source-observed repairs, not proven actual window/input consumption.1400's17/17
record again stops at arrival/projection;1401's6/6 directly verifies the separate
order producer. Neither proves order consumption in the progressed viewer.
Current click callback does not validate event.widget against the current label;
context flags alone do not establish original stale/foreign-widget/scene refusal.
Backing derives dimensions from decoded lightmap while click uses scene dimensions;
the original same-source geometry join still needs an explicit comparison.

1. In ONE coherent final milestone, repair only gaps exposed at the EXISTING
   intended consumer, then drive that consumer immediately. Reuse current scene/
   widget lifecycle, source dimensions, ImageTk publication, generated entry/choice/
   close and shared camera action. Establish current label/widget/scene identity
   and the original dimension contract; no new renderer, resolver or framework.
2. Open the ordinary overview, select two views/edge, use pan/follow, settle a
   supported movement command, target Zemfira under the current camera, consume
   source-generated4391→4443→offered policy readback→568 close in the SAME viewer,
   inspect retained party/policy, then navigate again without reset. Producer
   construction, direct model calls, terminal tests and projection are not viewer
   continuation. Arrival means idle at the requested destination.
3. Exercise original context refusals/no fallthrough and one genuine failure at
   the shared camera-application edge. Compare full supported state, restore the
   exact callable and retry the SAME ordinary action in the SAME session once.
   A check name is not failure evidence; retain observed failure and recovery.
4. If live safety/attendance gates permit, retain original actual pixels/input/
   finite consumed pins and attributable cleanup at one joined fault-drive scale,
   plus ordinary other-scale access. Never override attended-session restrictions.
   Background-safe actual-consumer work may proceed only without visible windows,
   foreground changes or desktop input; a safe harness must use existing routes,
   not extracted/reimplemented callbacks. Classify it separately from GUI proof.
   If this cannot safely execute, finish reachable source/consumer work and report
   the exact unexercised boundary; do not substitute another model acceptance.

Idle-at-destination remains the accepted arrival assertion; destination need not
be None.1395's adjacent-cell arrival does not prove1394's old long route finished.
Preserve historical reports and their qualified attribution; no general mover fix.
Do not poll attendance or spend a start waiting. After the final milestone,
mandatory review must honestly close COMPLETED only if ALL unchanged acceptance
is established, otherwise PARTIAL/blocked as justified and select a genuinely
different useful outcome. No r5 extension, renamed overview/pixel/guard campaign
or reopening parked native-action cycles to evade the ceiling.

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
in-plan alternative. Mandatory review after1402/N1 at10/10; preserve1393–1401,
all canonical bodies and unchanged acceptance. No further same-cycle extension.
Optimization UNMEASURED; do not assert speed/cost benefit from unlike probes.

Resolve paths with automation.host_paths; guard project writes outside immutable
roots. Runtime mutation only runtime/disposable/work, outputs under runs/. Live
STOP/mode/one-primary/unattended/foreground/cleanup gates remain; only operator
clears STOP. No user-only prerequisite/new approval gate or role/driver change.
UA-C023-ATTACH optional/dormant; UA-OMO-VERSION fulfilled. LOOP unchanged.

Latest review: reviews/review-RE-C085-r3.md; decision revise_approach,
cycle_closed:false, acceptance_met:false/project_complete:false.
Verbatim superseded r3 plan/pre-r4 reports/revision disposition:
reviews/archive/RE-C085/. Recovery:
reviews/transitions/RE-C085-r3-to-r4.pre-revision.json.
Ready revision receipt LAST: reviews/transitions/RE-C085-r3-to-r4.json.
No cycle closure, REPORTS reset, reporter input or closed-cycle activation.

Default verifies actual specialist bridge and verify-revision, preserves factual
Iteration1401/all lessons/high-water and all nine canonical starts/reports,
aligns ONE NEXT to C085r4/G2/N1 baseline1392/review1401,cycle9/10,interval0/1,
first1402/review after1402, then applies revise. Remove stale C084/C085r1–r3
Current NEXT narrative. Qualify publication as repaired in current source;
model/producer successes do not establish joined viewer/refusal/fault/GUI proof.
Do not rewrite canonical reports. Re-read shared safety/accounting gates and
continue the existing authorized driver. Reviewer does not edit STATE/status/
RESULTS_RU/code/evidence, run game/RE/tests/builds/agents, apply revision, stage or
commit. LOOP and role routes unchanged.
