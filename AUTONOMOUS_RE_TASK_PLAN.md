<!-- re-plan {"cycle_id":"RE-C085","revision":3,"status":"active","type":"PORT_ONLY resource-backed scene overview camera navigation in the existing RL_5 viewer","global_milestone":"G2","baseline_iteration":1392,"review_baseline":1398,"N":3,"latest_review":"reviews/review-RE-C085-r2.md"} -->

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

C085r3/G2/N3, original baseline1392, review1398, cycle6/10;
starts1393–1398 all PARTIAL, none unfinished/failed/interrupted. New interval0/3,
first1399, mandatory review no later than1401; at most nine total starts then.
N3 is a maximum, not required fragments. All starts count; hard cycle max10.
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

Review found an unconnected intended consumer, not just missing screenshots:
refresh_scene_overview renders a local image but never publishes ImageTk.PhotoImage,
the label image or state['scene_overview_image']. The ordinary click callback
requires that state image. The1397 producer/model checks do not exercise this path.
The shared pan_camera call is present; context gates cover presentation/competing
windows but do not establish original current-widget/current-scene refusal.
overview_backing caches decoded lightmap only; render_overview still resizes it
each refresh. Keep the SAME acceptance; do not mistake a named check for delivery.

1. Finish the EXISTING viewer's render→retained photo/label/state→ordinary callback
   connection as one milestone, including displayed image geometry and stale/
   foreign-widget/current-scene context. Reuse existing ImageTk ownership/refresh
   and scene lifecycle patterns, shared pan_camera and supported context state.
   Cache static fitted backing per scene/size and draw live overlays on a separate
   image. Compare decoded scene/scenario/display dimensions. No new renderer,
   observer framework or guessed transform. No performance claim without a measure.
2. Immediately exercise THAT configured consumer route: overview opening, two
   views/edge, ordinary pan/follow, supported settled movement, current-camera
   source-generated Zemfira entry/order/close, party/policy readback and subsequent
   overview navigation in ONE progressed session. A marker or terminal suite is
   not viewer dialogue consumption. Use existing safe Tk conventions; do not stop
   a substantive milestone at another projection-only acceptance file.
3. Join the original context refusals and a genuine connection-only failure at the
   real shared camera-application edge. Compare full supported state, restore the
   exact callable and retry the SAME ordinary click in the SAME session once.
   Retain original actual pixels/input boundaries, finite consumed pins and normal
   exit/cleanup at one fault-drive scale, plus ordinary other-scale accessibility.
   No new matrix/floor or separate start per scale, callback, image or test count.

Idle-at-destination is the accepted arrival assertion; destination need not become
None. Iter1395 reached (74,81), but its different adjacent-cell case does not prove
the old Iter1394 long route finished. Preserve the old report; qualify its product-
defect attribution and do not expand this cycle into a general mover repair.
Reuse established supported routes and source-generated Zemfira choices.

Attended desktop blocks real pointer/pixel acceptance, not background-safe repair
of the missing consumer connection. Do useful safe work without foreground/input
effects; never poll attendance or count attendance-only starts. After useful safe
connection/continuation work is exhausted, request early review for honest PARTIAL
closure/reselection, not more mapping checks or weakened original GUI acceptance.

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
in-plan alternative. Mandatory review by1401/N3; preserve starts1393–1398 and
unchanged acceptance. Hard cycle max10 requires honest closure/reselection.
Optimization UNMEASURED; do not assert speed/cost benefit from unlike probes.

Resolve paths with automation.host_paths; guard project writes outside immutable
roots. Runtime mutation only runtime/disposable/work, outputs under runs/. Live
STOP/mode/one-primary/unattended/foreground/cleanup gates remain; only operator
clears STOP. No user-only prerequisite/new approval gate or role/driver change.
UA-C023-ATTACH optional/dormant; UA-OMO-VERSION fulfilled. LOOP unchanged.

Latest review: reviews/review-RE-C085-r2.md; decision revise_approach,
cycle_closed:false, acceptance_met:false/project_complete:false.
Verbatim superseded r2 plan/pre-r3 reports/revision disposition:
reviews/archive/RE-C085/. Recovery:
reviews/transitions/RE-C085-r2-to-r3.pre-revision.json.
Ready revision receipt LAST: reviews/transitions/RE-C085-r2-to-r3.json.
No cycle closure, REPORTS reset, reporter input or closed-cycle activation.

Default verifies actual specialist bridge and verify-revision, preserves factual
Iteration1398/all lessons/high-water and every canonical start/report1393–1398,
aligns ONE NEXT to C085r3/G2/N3 baseline1392/review1398,cycle6/10,interval0/3,
first1399/by1401, then applies revise. Remove the stale C084/C085r1-first NEXT
narrative; qualify render publication/context/cache/fault overclaims explicitly,
without rewriting canonical reports. Re-read shared safety/accounting gates and
continue the existing authorized driver. Reviewer does not edit STATE/status/
RESULTS_RU/code/evidence, run game/RE/tests/builds/agents, apply revision, stage or
commit. LOOP and role routes unchanged.
