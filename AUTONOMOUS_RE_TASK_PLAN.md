<!-- re-plan {"cycle_id":"RE-C026","revision":1,"status":"active","type":"native-backed bounded movement integration","global_milestone":"G2","baseline_iteration":1003,"review_baseline":1003,"N":4,"latest_review":"reviews/review-RE-C025.md"} -->

# RE-C026 — Execute one native-backed non-southwest RL_5 indirect detour

## Coherent outcome, baseline and budget

Deliver one independently native-supported **non-southwest indirect detour**
through the existing calculated RL_5 playable mover: actual known terrain and
occupancy produce a route outside the currently recovered directional slice,
the mover traverses it to the expected arrival, and the actual viewer remains
commandable afterward. A route fixture, static branch description or removed
direction guard without the real movement/render/input consumer is not completion.

**G2; baseline/review baseline1003; N=4 unique substantive starts**, initially0,
including failed/interrupted/research-only work. N is a maximum, not a quota.
Activation awaits default's independent verification/activation of
`reviews/transitions/RE-C025.json`; no new RE work in the C025 transition invocation.
No prior C025 start is transferred or erased.

RE-C025 r1 genuinely completed early in **Iteration1003,1/3**, adding opt-in
PORT_ONLY follow through the real viewer. Final plan/full reports/closure:
`reviews/archive/RE-C025/`; review: `reviews/review-RE-C025.md`. Native follow,
natural world admission and wider terrain were not established.

## Supported baseline and necessary reuse

- `replay/ground_routes.py:NativeRouteWorld` consumes existing bounded terrain,
  fixed native occupancy/footprints, selected ignored entity and ordered route
  search/compression. `direct_route`, `visible`, `plan` and `plan_southwest` are
  the existing contracts. Current indirect rejection includes north/east targets
  and routes/compressed visibility outside the southwest/axis slice. A direct
  north/east move is not the selected missing behavior.
- `replay/ground_movement.py:GroundMovement.command_screen` selects the route;
  segment selection/advance calculate turns, velocity, tick phase, occupancy and
  arrivals. Read both route and segment consumers: lifting only the planning
  guard cannot establish a traversable newly supported leg.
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

The real limitation is now a named rejected movement path with working required-
input formats, planner and intended consumer, not an unidentified voice/travel
service. Missing native directional semantics and matched new input observations
remain work to establish; no successor result is claimed by this plan.

Default independently verifies/activates the ready C025 transition, preserves
STATE high-water1003/history/lessons without compaction and aligns its sole NEXT.
Dispatch exactly one closed-C025 task-role reporter from its final-r1 archives,
review and completed closure. End this invocation without Iteration1004.
Parent verifies actual OMP routing metadata; standing authorization is unchanged.