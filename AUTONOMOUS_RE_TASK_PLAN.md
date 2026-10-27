<!-- re-plan {"cycle_id":"RE-C071","revision":1,"status":"active","type":"Foreground-free retained RL_5 camera navigation and current-camera walking","global_milestone":"G2","baseline_iteration":1291,"review_baseline":1291,"N":3,"latest_review":"reviews/review-RE-C070-r1.md"} -->

# RE-C071 — Navigate the viewport and continue the same companion session

## Coherent outcome and accounting

Add ordinary manual pan and opt-in camera follow to the EXISTING foreground-free
Zemfira terminal. One actual stdin/stdout session must pan without moving the hero,
walk using the changed camera, enable follow and walk to settled arrival with
camera tracking, then continue dialogue/party/order state without rebuilding the
mover. This is a new player-controlled navigation capability, not a new terminal,
planner, renderer, route quadrant or native camera/proximity claim.

C071r1/G2/N3,baseline/review1291,zero starts/reports;first1292,reviewby1294.
N budgets one interval,not a quota;normally3–5 dependent starts,hard max10 unique
starts including failed/interrupted work. Necessary source/caller checks and
actual input producers→supported implementation→actual consumer are ONE outcome;
do not allocate a cycle/start per query,fixture or missing acceptance edge.

C070 CLOSED COMPLETED finalr1/G2:ONE completed start/report1291,none unfinished;
1/4 interval,1/10 cycle,three interval/nine ceiling starts unused. Same-terminal
order/568 close→walk(57,69)→re-entry→remove/add-back→walk(59,70)→re-entry accepted,
with same mover/code1 and both recovery gates. All36 finite pre/post/current pins
agree. Calculated PORT_ONLY only;all prior PARTIAL/native/GUI verdicts unchanged.

## Necessary producers and reuse

- Reuse `replay/zemfira_terminal.py` admission,staged dialogue/effect publication,
  persistent GroundMovement,read-only snapshot,walk,stored policy and party loop.
  Preserve its documented CLI and offered/unoffered source choices.
- Reuse `replay/ground_movement.py` `pan_camera`,`set_camera_follow`,
  `update_camera_follow`,`screen_to_world`,`command_screen`,`advance`.
  Follow/pan change camera/follow state,not hero position/route/clock.
  Inspect the real APIs before choosing syntax and update ordering.
- Reuse `replay/input_play.py` caller conventions: manual pan disables follow;
  follow updates after advance and uses the630px unobscured ground band.
  Do not copy camera math,planner or mover. A bounded synchronous walk suffices.
- Inspect and pin actual scenario scene/viewport bounds,timing and selected
  occupancy through existing loaders:
  `evidence/scenarios/slot1-rl5-movement.json`,
  `slot1-rl5-terrain-routing.json`,`slot1-rl5-terrain-detours.json`.
  Keep default `movement759-distinct-detour-command`;no synthetic route-world.
- Movement remains selected HERO projection ID1,not Zemfira/the speaker. Named
  dialogue roster and mover slot mapping stay distinct. Fixed occupancy remains
  captured,not a dynamic world. PORT_ONLY camera policy is not native behavior.

## Dependent work and observable acceptance

1. Add documented ordinary pan and explicit follow on/off commands to the SAME
   command loop,with named units (unscaled viewport/world pixels for camera
   deltas). Use the existing shared APIs and their scene clamping. Restrict camera
   commands to a closed dialogue boundary as explicit PORT_ONLY terminal policy;
   malformed/active-page requests refuse without partial publication.
   Preserve current walk coordinate space and EOF/quit/no-save semantics.
   Extend read-only inspect only as needed for live camera/follow status.
2. Integrate follow with the existing walk: advance the retained mover and update
   camera from its actual intermediate/settled position in shared caller order.
   No direct hero-position assignment,reset on re-entry,background scheduler or
   generic transaction/configuration framework. Camera commands do not advance
   simulation;diagnostics are separate from gameplay-state invariants.
3. On actual configured stdin/stdout child,inspect admitted movement and initially
   unknown order. Run ordinary4391→4394→4443→9741/568 and retain code1.
   Pan at the closed boundary: immediate snapshots may change ONLY camera/follow
   fields. Demonstrate manual pan disables follow and scene limits clamp via the
   shared API without moving the hero. Malformed/active camera requests preserve
   FULL supported snapshots immediately before/after each refusal.
4. In the SAME child,ordinary walk after a NONZERO pan must settle on a supported
   target using CURRENT camera. Record viewport coordinate,current-camera world/
   target and the distinct stale-camera result;the actual mover must reach the
   current-camera target,not a hardcoded expected point. Observe genuine moving
   intermediate and settled arrival. Enable follow:camera-only change must leave
   float/cell/route/clock/session unchanged. Perform another supported walk from
   actual arrival;follow must update camera during/after movement and respect the
   scene clamp. Choose targets from the pinned existing domain;no new native
   capture,all-quadrant requirement,coordinate reset or unsupported edge.
5. Still in that child,re-enter and use existing6645→899→900 removal/session4,
   re-enter15090/15088 add-back,dismiss explicitly PORT_ONLY,inspect retained
   camera/follow/mover/policy/one-member roster;then disable follow or manually
   pan and demonstrate a further current-camera command/settled arrival.
   Record which fields legitimately change at each boundary. Position/camera
   continuity is not natural NPC/proximity or native dialogue admission.
6. On ONE final finite pre/post-pinned product/observer/input revision,disconnect
   ONLY the real shared camera-command edge BEFORE publication (pan_camera or
   set_camera_follow,whichever the ordinary accepted command invokes). SAME
   command must refuse with FULL supported snapshot equality,no camera/motion/
   session/roster/policy mutation or false success. Restore EXACT callable,retry
   SAME ordinary command in SAME process,and finish the linked route above.
   Separately corrupt/remove one actual already-configurable required input only
   in GUARDED PROJECT COPIES through the real loader. Refuse before admission,
   restore exact bytes at SAME path,and run a FRESH complete-route child.
   Existing save/name input override suffices;no private cache/resolver replacement.

Retain actual argv/stdin/stdout/stderr/exits,source reply keys,camera transforms,
intermediate/settled states,live policy/roster reads and immediate FULL equality
at refused boundaries. Pin finite product/observer/configuration/name/save/PAK
and all consumed movement/terrain/occupancy sources before FIRST and after LAST
consumer. Tests/helpers alone are intermediate,not acceptance. Add only useful
uncertain-boundary regressions,update affected contracts and replay/README.md;
parent runs checks after owner work. No benchmark or import-census framework.

## Scope, reviews and safety

Distinct new foreground-free camera-navigation capability on completed C070.
No reopened C062 L1_3/native/GUI acceptance,C038 downstream AI,C034 identity,
C042 checkpoint,C045 lifecycle,C063 save GUI,trade/travel/equipment/VM/audio.
No Tk/desktop/attendance probe,native game/debugger,capture,checkpoint/schema,
new terminal,role/driver/security change or user approval requirement.
Native camera-follow/actor/proximity/formation,world/save parity unsupported;
manual re-entry remains admitted PORT_ONLY. Whole project incomplete.

Review early only on achieved outcome,materially invalidated route/scope,
necessary protected-file change or repeated equivalent failures without useful
in-plan alternative;mandatory before N/hard ceiling exceeded. Default may repair
local harness/query issues and follow dependencies within target without
review-per-obstacle. Optimization UNMEASURED,no benchmark objective.

Resolve paths through automation.host_paths;guard every intentional destination
inside project_root,outside authoritative/legacy roots. Input interventions only
guarded project copies;no runtime changes. STOP/pause/mode/single-primary/
ownership/accounting/reporting stand;only operator clears STOP.
UA-C023-ATTACH optional/dormant,UA-OMO-VERSION fulfilled;no user prerequisite.

Latest review:`reviews/review-RE-C070-r1.md` (`close_completed`).
Verbatim C070r1 plan/ALL starts/reports and closure:`reviews/archive/RE-C070/`.
Ready receipt:`reviews/transitions/RE-C070-to-RE-C071.json`. Default verifies
actual strategist bridge and verify-transition,aligns sole factual NEXT at1291,
activates,then completes ONE verified closed-C070 @task result from
`reviews/archive/RE-C070/reporter-inputs.json` and acknowledges BEFORE begin1292.
Reviewer does not edit STATE/status/RESULTS_RU/code/evidence,activate,dispatch,
start RE,run tests/builds/game or stage/commit. LOOP intentionally unchanged.
