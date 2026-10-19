<!-- re-plan {"cycle_id":"RE-C026","revision":2,"status":"active","type":"native-backed bounded movement integration","global_milestone":"G2","baseline_iteration":1003,"review_baseline":1003,"N":5,"latest_review":"reviews/review-RE-C026-r1.md"} -->

# RE-C026 — Execute one native-backed non-southwest RL_5 indirect detour

## Coherent outcome, baseline and budget

Deliver one independently native-supported **non-southwest indirect detour**
through the existing calculated RL_5 playable mover: actual known terrain and
occupancy produce a route outside the currently recovered directional slice,
the mover traverses it to the expected arrival, and the actual viewer remains
commandable afterward. A route fixture, static branch description or removed
direction guard without the real movement/render/input consumer is not completion.

**G2; baseline/review baseline1003; total N=5 unique substantive starts,
4 consumed (1004/1005/1006/1007), one remaining**, including failed/interrupted/
research-only work. R1 N4 is exhausted; review authorizes exactly one further
start for its unmet actual-consumer acceptance, not a new research campaign.
R2 keeps the same outcome/cycle/baseline and every canonical start/report.
No REPORTS reset, closed-cycle activation, successor or reporter. Default verifies
the ready revision receipt and aligns STATE before resolving pending review.

RE-C025 r1 genuinely completed early in **Iteration1003,1/3**, adding opt-in
PORT_ONLY follow through the real viewer. Final plan/full reports/closure:
`reviews/archive/RE-C025/`; review: `reviews/review-RE-C025.md`. Native follow,
natural world admission and wider terrain were not established.

## Supported baseline and necessary reuse

- `replay/ground_routes.py:NativeRouteWorld` consumes existing bounded terrain,
  fixed native occupancy/footprints, selected ignored entity and ordered route
  search/compression. `direct_route`, `visible`, `plan` and `plan_bounded` are
  the current contracts.1007 replaced `plan_southwest` with bounded north/west
  and north/east compressed-route admission; southward/out-of-slice indirect
  routes remain rejected. The selected new indirect detour is integrated.
- `replay/ground_movement.py:GroundMovement.command_screen` selects the route;
  segment selection/advance calculate turns, velocity, tick phase, occupancy and
  arrivals.1007 proved route/arrival through this consumer; do not reimplement it
  or reopen directional semantics merely to finish the camera acceptance.
- Reuse `evidence/scenarios/slot1-rl5-movement.json`,
  `slot1-rl5-terrain-routing.json`, `slot1-rl5-terrain-detours.json` and
  `slot1-rl5-route-comparison.json`, their linked raw runs and existing native
  capture procedures selectively. The original iteration758 reconstructed
  occupancy remains inference; it cannot supply a new native observation.
- The normally admitted viewer occupancy is the retained movement759 distinct
  snapshot. Fresh native observations may have different NPC positions: retain
  raw command-time occupancy/terrain/identity and exact snapshot association,
  never copy only a route over unrelated world inputs. Reuse captured scenario
  admission with explicit labels; no natural fresh-world loader is required.
- `replay/input_play.py` actual scaled ground callback, tick/compositor and
  follow/manual camera must consume the supported mover coherently.
  `tests/test_ground_movement.py`, existing routing controls and README supply
  independent expectations, fail-closed limits and intended launch surface.

## R1 review correction and remaining acceptance

Review: `reviews/review-RE-C026-r1.md`.1004 was research-only,1005 interrupted
by operator STOP,1006 partial/native settled observation,1007 completed/delivered
integration. Four final reports remain verbatim; no unfinished iteration.
R1 final plan, pre-revision reports/global/user actions and revision closure are
under `reviews/archive/RE-C026/`; this is revision supersession, not cycle closure.

The detour `(73,81)->(76,77)` now calculates the independent native route and
settled float/heading through the actual Tk viewer at scales1/2, with reject/
restore ablation and a later neighbour arrival. However **both1007 sessions
kept follow disabled and camera (176,294) throughout**. They do not satisfy the
existing step4 requirement for a subsequent world-correct command after camera
movement. The iteration's completed milestone is retained; full cycle acceptance
remains unverified. Older C025 follow checks do not verify this new combination.

Use the one remaining start to finish that original acceptance:

- Correct stale SW-only normal-mode explanation/overlay/docstring in
  `replay/input_play.py`, keeping the separate SW-only synthetic control accurate.
- Fresh actual Tk sessions at scales1/2 with
  `--native-snapshot iteration1006-northeast-detour-command`: enable follow via
  its real control, issue the indirect command via the real ground bind, observe
  calculated route/arrival and follow flag/current-camera/frame evolution.
- After observable nonzero camera movement, issue a supported subsequent command
  from the displayed/current camera and compare against an independently expected
  world target/arrival. Reuse a clear supported direct extension if the short NE
  detour is clamped; do not invent world state or widen routing.
- Observe an ablation of the relevant follow/current-camera connection and
  fail-before/pass-after restore. Retain1007's route ablation/manual baseline and
  native oracle rather than recapturing them. Preserve default/manual behavior,
  blocked/occupied/out-of-domain and HUD/modal input exclusions.
- Close owned Tk/instrumentation and update affected launch/coverage documentation,
  factual evidence/STATE/report. No native rerun, broad scan or full-suite
  repetition is required to prove this acceptance gap.

Do not manufacture another fixture-only milestone, new quadrant or camera-parity
claim. Review at completed acceptance or total N5; no automatic further extension.


## Dependent work and observable acceptance

1. **Resolve a bounded missing directional contract and its inputs.**
   Trace the actual route callers, direction-dependent visibility/compression
   and segment consumers, and identify one north/east indirect target/family
   inside the known terrain/occupancy domain. Establish why a direct path is
   blocked and the existing port rejects it. Use targeted native/static evidence
   with positive controls; do not assume mirrored southwest arithmetic or a
   generic A* is native behavior. Follow the exact required footprint/occupancy
   producer only as far as this route needs. If existing interfaces suffice,
   implement within the same start rather than stop at a fixture.
2. **Retain an independent native command-to-arrival observation.**
   Reuse existing ownership-checked disposable slot-load/capture procedures and
   settled screenshot gates under standing authorization. Capture controlled
   entity/current position, command/current camera, exact required terrain and
   occupancy/footprints, route buffer/intermediate legs and settled arrival.
   Choose a supported in-domain start/target; ordinary native movement may
   reach the start, not fabricated native state. If NPC positions differ from
   older snapshots, retain the actual matched inputs. Native route/arrival
   outputs are comparison oracles, never port route/position producers.
   A bounded subset suffices; do not demand every quadrant or a full planner.
3. **Integrate the supported directional subset end to end.**
   Implement only established route/segment behavior through existing production
   interfaces, all affected callers/tests and launch/coverage documentation.
   Admit the captured world-input scenario coherently through the real viewer
   when necessary, explicitly labelling it captured/admitted. Keep unknown
   directions/cases rejected; do not hardcode a captured waypoint list, target
   exception, route-output lookup, generic fallback or swallowed unsupported
   error. Preserve direct and southwest/axis behavior, tick/turn semantics,
   fixed occupancy and separate frozen synthetic control.
4. **Exercise the actual intended consumer and observing controls.**
   In fresh actual Tk RL_5 sessions at scales1 and2, send the newly supported
   indirect command through the real callback, observe calculated route legs
   and independently expected arrival with no captured-position injection.
   Exercise the completed follow policy and a subsequent supported world-correct
   command/arrival after camera movement; preserve manual/default behavior.
   Compare the same exact world inputs and commands against independent native
   route/arrival observations and existing direct/SW controls. Keep blocked/
   occupied/out-of-domain and still-unknown cases rejected, plus HUD/modal
   input exclusion. Deliberately ablate the new directional producer/consumer
   connection in observing checks: acceptance must fail, then pass on restore.
   Keep ablations out of production and close owned runtime/Tk/instrumentation.

**Completed means** the previously rejected bounded indirect movement is usable
through the actual viewer from supported captured inputs, with independently
native-backed route/arrival and post-route command continuity. Tests or a fixture
alone, direct north/east movement, synthetic occupancy alone, arbitrary state
copying, or source-only notes do not satisfy consumer acceptance.

One supported directional family is enough, with its actual limits documented.
Do not expand to all quadrants, whole-world terrain, dynamic NPCs or native camera
parity merely because adjacent branches exist. No performance/speedup claim is
selected; any genuine extra algorithmic cost must be measured, not guessed.

## Review, stops and boundaries

Default may repair local queries/harnesses, follow required producers and change
methods within this outcome without per-iteration review. Review on achieved
outcome/N, materially invalidated route/scope, necessary protected-file change,
or repeated equivalent failures with no useful in-plan alternative. N hard max10
and immediate safety stops remain; this plan budgets4, not an automatic extension.
Do not rename each missing directional edge into another cycle.

C017 admission, C020 L1_3 terrain, C023 travel continuity, C024 voice/transport,
P382 equipment, Ivlis invocation, checkpoint polish and repeated farewell/item
tooltip conformance stay paused. This is not a L1_3 terrain reopening or a
C025 camera-polish cycle. No generic VM, unrestricted planner, new actor
simulation/save format, telemetry/cache framework or user approval gate.

Resolve host roots through existing configuration; immutable inputs stay
read-only and intentional outputs stay under project_root. Native work must
apply its relevant launch/capture/probe ownership, screenshot and cleanup skills;
prefer existing noninstrumented capture when sufficient. No protected writes,
privilege bypass, policy/model-map changes, invented native state or `/loop`.
Optional dormant `UA-C023-ATTACH` does not block this autonomous route.

## Strategic handoff

The missing native inputs and bounded route integration were established in
1006/1007. Remaining work is the named actual-consumer acceptance above, not
another source/producer campaign. Original dependent steps remain the outcome
contract; reuse completed steps1–3 and finish step4.

Default verifies `reviews/transitions/RE-C026-r2-review.json` and immutable
revision archives/hashes directly; do not use closed-cycle `activate` or reset
REPORTS. Preserve STATE high-water1007/history/lessons, record the fixed-camera
qualification, align active C026 r2 totalN5/4 consumed and its sole NEXT, then
resolve pending review under default ownership. No reporter: RE-C026 stays open.
End this invocation without Iteration1008. Parent verifies actual OMP routing;
standing authorization, protected-input and operator STOP boundaries are unchanged.