<!-- re-plan {"cycle_id":"RE-C043","revision":4,"status":"active","type":"bounded native-backed RL_5 southeast indirect movement and viewer continuation","global_milestone":"G2","baseline_iteration":1122,"review_baseline":1125,"N":3,"latest_review":"reviews/review-RE-C043-r3.md"} -->

# RE-C043 — One native-backed southeast indirect movement contract

## Outcome and finite accounting

Make one currently unsupported **southeast indirect RL_5 command** executable
through ordinary port world input, backed by a NEW matched native command-time
terrain/occupancy/actor frame, route and settled arrival. Integrate the supported
route/movement domain, then continue through the ordinary viewer's current-camera
input at realized scales1/2. Captured/admitted world inputs and PORT_ONLY
presentation/camera stay explicit; no general navigation or NPC simulation.

RE-C043 r4/G2,N3,original baseline1122,review baseline1125.
Preserve completed1123/1124/1125=3/10;reviewed r2 used2/4,r3 used1/3.
New interval0/3;first unused1126;review by1128 or standing early criteria.
N is a maximum,not a quota;finish the remaining gate in one start if feasible.
Every failed/research-only/interrupted start counts;hard ceiling10.

RE-C042 CLOSED PARTIAL finalr3/G5,acceptance_met:false,1113–1122=10/10.
Eight completed milestones,1118 partial,1122 interrupted;no unfinished IDs.
Original unconfigured/nonempty-state/refused-save/frozen-matrix acceptance
remains unmet. Do NOT repair it in C043 or rename it to gain budget.
C032 southwest acceptance remains partial;C020 L1_3 terrain remains parked.
C038/C039/C040/C041 and earlier closures remain unchanged.

## One-primary continuation BEFORE execution

The operator authorizes either existing native environment. An explicit continue
instruction selects its receiving environment as the ONE primary for that run;
no renewed RE permission, OpenCode-only hold or OMP prohibition. This bounded
policy review itself launches neither driver and begins no iteration.

- OMP guidance: use its existing native `/loop` only when OMP receives the
  explicit continue instruction; use that version's verified native stop/cancel.
- OpenCode guidance: in isolated OpenCode1.19.3 use official OmO4.14.1 native
  `/ralph-loop`; stop with session-native `/cancel-ralph`, interrupt a busy
  request as needed and verify inactive native/request/child state.

For a normal live handoff, require verified session-specific native stop/cancel
and inactive-state evidence. After a crash with no native cancellation receipt,
use ONLY the strategist-approved bounded recovery procedure in
AUTONOMOUS_RE_LOOP.md, "Crash-exit owner recovery", and
docs/AUTONOMOUS_RE_CYCLE_WORKFLOW.md, "Emergency/crash exit without native
cancellation receipt": bind owner/session/process identity; inspect native
history and state unknowns explicitly; inventory current executors, requests,
server processes, children and specialists; recheck live STOP/pause, STATE, plan,
status and all review/reporting/accounting gates before release/claim.
Process absence alone is not proof. Live, unmapped or ambiguous ownership blocks
a second primary. A stale PID/status alone neither permits takeover nor blocks
forever. Never resume the old session to manufacture closure or claim historical
cancellation from current non-executability.
Resume any interrupted iteration from its existing begin and retained artifacts/
status, never another begin. Switching environments consumes no start, cycle
close, report or reporter. A pause does not switch environments; a new explicit
continue request selects its environment but does not clear STOP. Only the
operator clears the shared runs/opencode-control/STOP; it applies to BOTH.

Default verifies the completed bridge role/identity/success/usage/result receipt,
then verify-revision, aligns factual STATE/sole NEXT and applies revise/status.
No closed-cycle activate or new reporter: C043 remains open; C042 activation and
acknowledged reporting stay historical. Before any begin, re-read
live mode/STOP/STATE/plan/status and reconcile sole-primary ownership plus every
review/reporting/accounting gate. Specialists remain re-strategist via OMP @slow
and re-results-reporter via OMP @task through the existing bridge regardless of
primary. Model routes are user-owned; no provider/model/thinking-level gate,
configuration change, custom driver, loop, scheduler, watcher or adapter.

## Why this is a different useful outcome

Before1123/1124,plan_bounded admitted only NW/NE/SW indirect paths.1123 captured
one matched native SE route/arrival;1124 adds the SE quadrant admission and
ordinary scale1/2 traversal/follow/continuation. Arbitrary SE parity is unproven.
The new outcome adds a native-backed spatial command domain,not persistence,
old southwest teardown cleanup,4502 acceptance,attributes,carried weight,voice,
appearance,travel or natural startup. A direct SE ray is already a different
case and cannot substitute for the required indirect native observation.

The existing route queue/compression and bounded actor integrator supply actual
consumers. A fresh command-time frame,ordinary input and settled traversal are
required producers;an offline predicted route or reflected SW path is NOT proof.
No full world/AI subsystem is necessary for this bounded subset.

## Required reuse and dependency chain

- replay/ground_routes.py:NativeRouteWorld terrain/occupancy loaders,visible,
  plan and plan_bounded;read the complete source/caller path before edits.
  Keep exact source/snapshot admission and unsupported boundaries. Do not just
  delete the SE guard because the generic search can calculate a candidate.
- replay/ground_movement.py:command,segment selection,advance,occupied-cell
  recovery,current cell/float/heading/clock and follow/current-camera mapping.
  Preserve existing NW/NE/SW behavior;no second planner or per-target hardcode.
- replay/input_play.py:ordinary RL_5 launch,snapshot selection,world mouse input,
  follow/render controls and normal Quit;actual intended consumer,not a separate
  route diagnostic. Read replay/README.md and current movement tests first.
- evidence/scenarios/slot1-rl5-terrain-routing.json and
  slot1-rl5-terrain-detours.json:read-only established terrain/snapshot contracts.
  Keep raw prior runs immutable;new command/actor frame must identify actual
  selected entity,snapshot,viewport/cursor cell and input edge.
- evidence/product-iteration-1046.json and its linked observe_south.py/raw
  command/world-frame/arrival outputs locate an existing bounded native sender.
  Inspect/reuse its stable-target identity/screenshot/final-pre-down gate and
  cleanup,adapt only to the new SE target. Its successful correction branch was
  NOT native-observed. Do not reuse unsafe1061 join bypass or assume stale PID,
  camera,actor coordinates or snapshot. Read applicable native runtime/capture
  skills before any live launch or attach. Prefer a non-INT3 run if sufficient.

## Reviewed progress and remaining executable work

1123 supplies the required native command-time frame,route and settled arrival.
1124 integrates the exact snapshot and proves SE-only ablation/restoration/same
click,arrival and current-camera continuation in real Tk at scales1/2.
1125 closes the r2 actual-loader and before-use pinning gaps:both missing-copy
launches refuse before Tk/completed movement;the SAME paths are restored to
canonical bytes and both real-Tk retries pass with stable pre/post identities.
Those results are supported,not full original visible-consumer acceptance:
scale1's02-se-ablation-rejected.png clips the refusal diagnostic below the
desktop/taskbar. cget text/winfo_exists proves configuration,not visibility.
Scale2 shows the full refusal.1125's canonical report/evidence stay immutable;
the independent review qualifies its full-acceptance and scale1-visible claims.

Keep the SAME outcome and original Completed means below. Remaining work:
1. Correct only the bounded real-window presentation/capture path so the actual
   scale1 refusal/status controls are readable on the desktop. Existing window
   positioning/layout or paired actual scene/control images are sufficient;
   keep the realized1024x768 and512x384 scene sizes. No synthetic diagnostic
   panel,cget-only proof,black offscreen root crop or smaller-scale substitute.
   No general UI redesign/new reload UI is required. Change production layout
   only if a bounded harness arrangement cannot expose existing controls without
   changing semantics. Record actual scene dimensions/control/desktop bounds.
2. On ONE final production+harness revision,run actual-file missing-snapshot
   startup refusal,byte-exact same-path restoration and ordinary viewer retry
   at scales1/2;then SE-only ablation with READABLE refusal/no mover mutation,
   method restoration/same-click,exact native route/settled arrival,real follow,
   current-camera command and normal callback-clean Quit. Retain production
   loader/file seam,real scheduled Tk actions and original source boundaries.
   No whole-resolver exception stub or private-cache reset. Separate actual
   scene/control captures may jointly cover a phase;inspect them before closure.
3. Preserve pre/post pins for relevant production,harness,scenario and actual
   configured inputs per arm;refused input differs only as declared,restored
   bytes equal canonical bytes. Distinct outputs;no overwriting1123–1125 runs.
   No fresh native capture unless a concrete contradiction invalidates1123.

Producer/integration/loader recovery are delivered;do not redo them as quota.
Re-running the final matrix after a harness/layout change is attribution proof,
not permission to broaden the outcome or repair closed partial cycles.

## Dependent work — one coherent contract,not four query tasks

1. **Produce one real matched native SE indirect command and arrival.**
   Within the established terrain domain,identify a clear destination southeast
   of the actual controlled actor with a blocked direct ray. Pin the selected
   actor,terrain/occupancy frame,viewport and final cursor target BEFORE input.
   Use ordinary gated mouse input,not memory-written position/route. Capture
   route buffer and sampled traversal through settled arrival,including terminal
   cell,float position,heading,idle/velocity/path state and bounded timing.
   Record actual failed gates/no-input/refusals and cleanup. An offline candidate,
   direct ray,unmatched post-command frame or route without arrival is intermediate.
2. **Recover only required native decisions and integrate supported behavior.**
   Compare the actual native route/segment transitions to the existing producer.
   Follow differences to concrete consumers before changing directional admission,
   compression,turning or occupied-cell recovery. Implement only independently
   supported finite behavior;do not snap to destination,substitute generic A*,
   hardcode the sample or synthesize missing occupancy. Unsupported new paths
   remain explicit refusals. Add observing regressions only for real route/state
   boundary bugs;fixture parsing and source wiring are not acceptance.
3. **Accept the real viewer and continuation on one final revision.**
   Through ordinary RL_5 controls and exact new snapshot,command the supported
   SE route and observe settled cell/float/heading/route state plus rendered
   displacement. Use enabled PORT_ONLY follow or a deliberate current-camera
   shift,then a subsequent world command whose mapping proves continuation uses
   the current position/camera. Real Tk event loop,separate scheduled actions,
   realized1024x768/512x384 dimensions or equivalent measured scales1/2,semantic
   scene/control images,normal Quit and callback-clean owned cleanup.
   In throwaway execution ablate ONLY the newly admitted SE connection;observe
   explicit refusal/no movement,restore and retry the same ordinary command.
   Exercise a real missing/wrong required new snapshot/source then restore and
   retry through the actual loader guard,not an always-raising resolver. Pin
   production,harness,actual inputs before use and outputs per arm/scale;do not
   overwrite scales or claim final proof across changed revisions.

These checkpoints can share starts. Local gate/query/harness repair and following
required producers are in-plan;no new review after every obstacle. Repeated
equivalent failed gates with no useful in-plan alternative justify early review,
not repeated blind clicks,new safety bypass or a fabricated supported route.
If capture fails,record a failed/research-only start honestly. Do not silently
replace the outcome with a fixture,direct ray,SW rerun or source inventory.

## Completed means

A reproducible ordinary native SE indirect command has matched input identity,
command-time world/occupancy,route and settled traversal. The bounded port
producer/consumer reproduces that independently supported route and movement,
then ordinary current-camera world input continues. One frozen scale1/2 viewer
matrix demonstrates positive,connection-only ablation/restoration/same-command
retry and real required-input refusal/restoration/retry with semantic visible
proof,clean Quit and cleanup. Existing supported directions/fail-closed limits
are preserved. Labels distinguish native measurement,calculated movement,
captured/admitted occupancy and PORT_ONLY presentation/follow.

Not required:checkpoint acceptance,native save/world restore,dynamic NPCs,
formation,combat,native camera policy,sprite association,whole native planner,
natural admission or any closed-cycle acceptance repair. Do not require those
subsystems to implement an independently supported finite route.

## Review,optimization and boundaries

Review after3 NEW starts above1125 (by1128),or early on achieved outcome,
materially invalidated route/scope,necessary protected-file change or repeated
equivalent failures without useful in-plan alternatives. Preserve r2=2/4 and
r3=1/3,not refunded;cycle stays3/10 until another real begin. Hard ceiling10.
Review decides extend/revise/close-and-reselect;no user approval/project-done gate.

Measured C043 proxy:three starts for native input,integration,and actual-input
recovery/pinning.1125 matrix17.54s is one workload,not comparative speedup.
No measured CPU/token/cost optimization. Oversized inherited harness surfaces
and text-configuration-vs-visibility confusion are the observed remaining cost.
Keep fixes local;no cache,observer,telemetry/provenance framework,loop or driver.

Resolve local roots with automation.host_paths and verify EACH mutation target.
Project artifacts under project_root,runtime changes only disposable/work;
authoritative/legacy/base immutable. Before runtime recheck live mode/STOP,
selected-primary identity,ownership,foreground permission and cleanup strategy.
No guessed process termination,unsafe join bypass,UAC/security bypass,model
fallback or persistent global side effect. Only operator clears STOP.
UA-C023-ATTACH remains optional/dormant,UA-OMO-VERSION fulfilled.
Whole project incomplete;no genuine user-only blocker identified for planning.

## Revision provenance

Latest review:reviews/review-RE-C043-r3.md;decision revise_approach.
Original scoped acceptance NOT met;cycle remains OPEN,whole project incomplete.
Verbatim r3 plan/reports/global/actions archived BEFORE replacement under
reviews/archive/RE-C043/:task-plan-r3.md,iteration-reports-before-r4.md,
global-plan-before-r4.md,user-actions-before-r4.md.
revision3-closure.json preserves1123–1125,r2=2/4,r3=1/3,cycle3/10,cycle_closed:false.
Recovery:reviews/transitions/RE-C043-r3-to-r4.pre-revision.json.
Ready revision receipt LAST:reviews/transitions/RE-C043-r3-to-r4.json.
Original Completed means and substantive limits unchanged;no report reset,
closed-cycle activation or reporter. C042 history/reporting not reopened.
Default verifies/applies revision and aligns STATE;reviewer does not change
STATE/status/results/implementation/evidence or run RE/tests/runtime/commit.
