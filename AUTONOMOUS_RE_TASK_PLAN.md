<!-- re-plan {"cycle_id":"RE-C044","revision":3,"status":"active","type":"bounded native-backed RL_5 four-slice-crossing indirect movement and viewer continuation","global_milestone":"G2","baseline_iteration":1126,"review_baseline":1133,"N":3,"latest_review":"reviews/review-RE-C044-r2.md"} -->

# RE-C044 — One native-backed route outside the four quadrant slices

## Coherent outcome and accounting

Make ONE currently refused RL_5 indirect command executable through ordinary
world input: its compressed route does not fit ANY single start-relative
NW/NE/SW/SE quadrant currently accepted by NativeRouteWorld.plan_bounded.
Produce a NEW matched native command-time terrain/occupancy/actor frame,raw route
and settled traversal;recover necessary decisions,integrate only the supported
structural subset,then continue through the ordinary viewer at scales1/2.
This is new route-domain behavior,not another completed C043 acceptance pass.

C044r3/G2,N3,original baseline1126,review1133,new0/3,cycle7/10.
Preserve1127–1133:seven canonical PARTIAL reports,no unfinished IDs.
First unused1134;review by1136 or standing early criteria. These are the FINAL
three available cycle starts:hard maximum10,no r4 extension at the ceiling.
Every unique failed/research-only/interrupted start counts. No begin until
the verified r2→r3 revision is applied;no cycle close or reporter is created.

C043 CLOSED COMPLETED finalr4/G2,acceptance_met:true,1123–1126=4/10.
Four completed reports,no unfinished IDs;r2=2/4,r3=1/3,r4=1/3.
One native SE route/integration and the final pinned scale1/2 actual-input
recovery,visible refusal,restored same-click arrival/follow/continuation and
normal clean Quit are accepted. Scale1 Quit pointer accessibility is unproven.
Captured/admitted world and PORT_ONLY presentation/follow remain explicit.
C042 remains CLOSED PARTIAL1113–1122,including1122 interrupted;C032,C038–C041
and other historical closures are unchanged. No renamed acceptance repair.

## Necessary source and producer reuse

- replay/ground_routes.py:NativeRouteWorld.plan,visible,plan_bounded,terrain and
  occupancy admission. The CURRENT gate tests all compressed waypoints against
  start-relative quadrant inequalities. A route with several bends can still
  pass;consecutive direction reversal alone does NOT prove a new refused class.
  Require all four current quadrant predicates false and the actual current
  plan_bounded refusal for the selected captured candidate. Direct route null.
- replay/ground_movement.py:command_screen,segment selection/advance,current cell,
  float position,heading,clock and occupied-cell recovery. Trace full source/
  caller dependencies before edits;do not assume the existing integrator can
  execute the new route merely because the unbounded planner can calculate it.
- replay/input_play.py and replay/README.md:ordinary RL_5 snapshot launch,world
  binding,render/follow/current-camera input,refusal status and normal Quit.
  Reuse existing tests/test_ground_movement.py behavioral patterns.
- evidence/scenarios/slot1-rl5-terrain-routing.json and
  slot1-rl5-terrain-detours.json:established terrain/snapshot identities. Existing
  C043 snapshot is reference/control,NOT native evidence for the new route.
- evidence/product-iteration-1123.json and runs/iteration1123-se-indirect/
  observe_se.py:recent matched native sender/frame/arrival/cleanup recipe.
  It was derived from the1046 observer;check inherited iteration/phase metadata.
  Reuse stable identity,screenshot/final-pre-down gates and read-only sampling;
  adapt selection to the exact currently refused route,not a quadrant reflection.
  Never reuse unsafe1061 join bypass or hardcode stale PID/actor/camera/frame.
- runs/iteration1126-scale1-visible-refusal/:working actual-file refusal,
  byte-exact restoration,pre/post pins and paired actual desktop captures.
  Prefer its focused executed flow,not copying unrelated dead inherited phases.
  Read applicable native/capture/Tk skills before launch/attach/UI experiments.

## r2 checkpoint and revised consumer method

Review:reviews/review-RE-C044-r2.md;decision:revise_approach,acceptance_met:false.
1131 DID produce the native case:ordinary input from[67,80] to[70,68],
exact frame ed5971fcf215f1edeba53385b924014f238cb6571bf1349e7b352bd02f6308a2,
raw route [[65,79],[65,73],[70,68],[70,68]],traversal and settled arrival.
Reuse runs/iteration1131-four-slice-stage-attempt16/{commands,samples,
world-frames,arrivals}.json and its pre-down/arrival images. Native existence
is no longer unknown. No equivalent target hunt or approval-timeout campaign.
1132 admitted that exact occupancy snapshot and fixed its controlled-cell
binding,not gameplay. Unbounded calculation matches the native raw route;
production plan_bounded and ordinary command_screen still refuse.
1133's DIAGNOSTIC-ONLY in-memory admission enters captured-occupied[66,79]
after clear[66,80],repeats the unchanged route and stops at unsupported second
recovery. This is NOT native collision semantics or accepted product behavior.

1. **Compare equal states before changing semantics.** Read the retained native
   final-pre-down and first segment transitions against GroundMovement's actual
   initialization,command timing,segment target/stop,velocity,prefetch/publication,
   cell transition and occupancy/retry state. The retained pre-down accumulator
   is [810.6200561523438,724.0514526367188],integer position[810,724],heading2;
   tests/test_ground_movement.py's boundary case instead initializes the exact
   cell centre[810,724]. This is a concrete comparison gap,NOT a diagnosed cause.
   Preserve the native fractional start and clock/route state in the diagnostic
   comparison;do not infer equal movement from equal grid cells or raw waypoints.
   Distinguish movement.current_cell,route.current_cell and next/published float.
   The captured post-up state already proceeds beyond the first waypoint;compare
   existing samples first,not another broad native launch.
2. **Recover only the first material dependency.** If matched initialization
   still diverges,follow that concrete consumer/caller branch with existing
   targeted static evidence and retained samples. Determine which native state
   or occupancy-time input is actually missing before a new bounded capture.
   A command-time frozen snapshot does not prove unchanged native occupancy at
   every later tick. Do not guess collision bypass,clear entity2,change footprint,
   snap to waypoints or swallow the second-recovery refusal. Restore any
   diagnostic admission injection;it never establishes shipped support.
   Applicable PE/native/runtime skills and existing frame/visual/ownership/
   cleanup gates precede any genuinely necessary fresh observation. The primary
   services fresh screenshot approval internally;no user permission gate,
   stale file release,unsafe1061 join or new driver/observer framework.
3. **Integrate and consume,not another standalone reconstruction.** Only after
   the intended mover safely reproduces the captured route transitions/arrival,
   justify a finite structural class independent of this target. North-monotone
   travel with a horizontal reversal is a candidate for analysis,not an admitted
   general rule. Preserve unsupported boundaries and prior directions;do not
   delete the four-slice guard wholesale or hardcode this route. Exercise the
   real movement path in observing regressions and an executable smoke;the
   present visibility/occupied-cell assertions and ordinary refusal do NOT prove
   that hypothetical admission traverses safely. Then complete the unchanged
   frozen both-scale ordinary-viewer/recovery/continuation matrix below.

These are dependent work within the remaining interval,not one mandatory start
each. A useful implementation can proceed directly to acceptance in the same
iteration. Repeated offline confirmation of the same route or the same diagnostic
collision is not new progress. Review early only under standing criteria;at10
unique starts honestly close/reselect even if consumer acceptance remains unmet.

## Dependent work and checkpoints

1. **Required native case PRODUCED in1131;retain its actual inputs.** Reuse
   attempt16's exact command-time world/occupancy,selected Client entity1/slot0,
   viewport/cursor,raw route,traversal and settled arrival. Destination clear,
   direct blocked,all four quadrant predicates false and bounded refusal are
   calculated on that captured frame;the matched route/arrival are native.
   Do not spend another start re-finding this case. If the concrete differential
   reveals a missing native input,make only that necessary bounded observation,
   with fresh exact final-pre-down identity/frame/visual gates and owned cleanup.
   No invented occupancy/terrain,blind input or position/route memory writes.
   A raw route without matched state transitions is not consumer acceptance.
2. **Recover and integrate the bounded native contract.** Compare actual native
   search/compression/segment transitions to the existing producer and consumer.
   Follow divergences to concrete required decisions before changing them.
   Introduce only an independently justified finite structural route class,
   preserving other refusals and previously supported directions. Do not simply
   delete the four-slice guard,hardcode target/waypoints,replace ordered search
   with generic A*,snap to arrival or fabricate missing world state. If no useful
   class is justified,record that limit and revise honestly at the checkpoint.
   Add observing regressions only for consumer-visible route/state boundaries;
   keep required-input guard behavior and native/calculated labels explicit.
3. **Accept the intended consumer,not only a fixture.** On ONE final production/
   harness revision,at realized1024×768 and512×384 scene sizes,issue the newly
   supported command through the ordinary ground binding. Observe matched route,
   settled cell/world/float/heading,rendered displacement,real PORT_ONLY follow or
   deliberate current-camera change,and another ordinary command discriminating
   current versus stale camera mapping. Label any second non-native oracle
   PORT_ONLY calculated. Real Tk mainloop,separate scheduled actions,semantic
   desktop scene/control images,normal button-command Quit,callback-clean exit.
4. **Causal recovery on that same matrix.** Ablate ONLY the new route-domain
   admission connection;ordinary command visibly refuses with no mover mutation.
   Restore in-session and retry the SAME click,then complete arrival/continuation.
   Separately exercise actual-file missing/wrong required NEW snapshot/source
   through the production loader,restore the SAME path byte-exact and ordinarily
   retry. Pre-Tk loader diagnostic is allowed;no fake resolver exception,
   private-cache reset or invented reload UI. Pin relevant modules,harness,
   scenario and configured inputs before/after each arm. Distinct outputs per
   arm/scale;do not overwrite prior raw captures. Paired real scene/control
   captures may jointly prove a phase without scene shrinking. Inspect images;
   cget/winfo_exists alone is not visibility. Report any offscreen Quit limit
   separately from invocation/cleanup;physical pointer accessibility is not this
   route contract. No full UI redesign or transitive provenance framework.

These checkpoints may share starts. Producer/integration/acceptance are one
outcome,not one-query tasks. Default may repair local queries/harnesses and follow
required dependencies within this target without review after each obstacle.
The native case is retained;do not replace the consumer dependency with another
candidate search or monotonic SE rerun. Review early only if route/scope is
materially invalidated or equivalent failures leave no useful in-plan alternative.

## Completed means

A genuinely currently four-slice-refused indirect command has a matched ordinary
native input/world/occupancy/actor frame,raw route,intermediate traversal and
settled arrival. Existing port producers/callers execute the independently
supported structural route domain without weakening unsupported boundaries.
One frozen both-scale ordinary viewer matrix shows positive movement,only-new-
connection ablation/no-mutation/restored SAME command,actual required-file
refusal/byte-exact restoration/ordinary retry,rendered arrival and current-camera
continuation,visible semantic scene/control proof and callback-clean normal Quit.
Relevant before/after identities match,prior directions remain supported,and
native measurement/calculated movement/captured admission/PORT_ONLY remain distinct.

Not required:general navigation,all nonmonotonic routes,new map/terrain subsystem,
dynamic NPC/formation/combat,native camera/sprite association,natural startup,
checkpoint acceptance or any historical partial-cycle repair.

## Review,safety and operational constraints

Review after3 new starts above1133 (by1136),or early on achieved outcome,
materially invalidated route/scope,necessary protected-file change,or repeated
equivalent failures with no useful in-plan alternative. Preserve all7 prior
starts;hard ceiling10 requires honest closure/reselection,not another extension
or new name for this unfinished edge. No new user-approval gate;project incomplete.

Resolve roots via automation.host_paths;verify EACH mutation target inside
project_root,outside authoritative/legacy roots. Runtime changes only disposable/
work;authoritative,legacy and disposable/base immutable. Before runtime re-read
live mode/STOP/selected-primary identity,foreground permission,ownership and
cleanup strategy. Only operator clears STOP. No unsafe join,UAC/security bypass,
guessed process termination,persistent global change or model-role substitution.
No comparative optimization claimed:seven PARTIAL starts have produced a matched
native route and snapshot-loader correction,but no new executable route behavior.
1130's3 pre-input launches were a demonstrated harness bottleneck;1132/1133 now
locate a concrete consumer gap. These are workload/progress proxies,not measured
CPU/token/cost speedup. Prefer the retained exact-state differential and focused
consumer flow;no new cache,telemetry framework,driver,scheduler or watcher.

## Lifecycle and continuation

Latest interval review:reviews/review-RE-C044-r2.md;revise_approach.
Verbatim r2 plan and pre-r3 reports/global/actions are under reviews/archive/RE-C044/.
revision2-closure.json supersedes the REVISION with cycle_closed:false.
Recovery:reviews/transitions/RE-C044-r2-to-r3.pre-revision.json.
Ready revision receipt LAST:reviews/transitions/RE-C044-r2-to-r3.json.
Default verifies completed bridge role/identity/success/usage/result;then
verify-revision,aligns factual STATE/sole NEXT,and revise/status. NO activate,
report reset,new reporter or cycle ID. Prior revision receipts and C043's
completed transition/reporting remain historical. Reviewer performs no
activation,start,runtime,tests,staging or commit.

Explicit continuation selects its receiving existing native environment as the
ONE primary:OMP /loop or isolated OpenCode1.19.3/OmO4.14.1 /ralph-loop.
No new driver or renewed RE permission. For handoff verify former native stop/
exit,request/child/specialist inactivity and owner/session/process identity;
process absence or stale PID alone is insufficient. Crash recovery uses only the
bounded procedure in LOOP/workflow,never invented historical cancellation.
Resume unfinished existing begin/artifacts,never duplicate. STOP/pause blocks
both;continue does not clear it. Before every begin re-read live STATE/plan/status,
mode/STOP/ownership and accounting/review/reporting gates. Specialists remain OMP
@slow/@task via existing bridge;model routes are operator-owned.
UA-C023-ATTACH remains optional/dormant;UA-OMO-VERSION fulfilled.
