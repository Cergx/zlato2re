<!-- re-plan {"cycle_id":"RE-C279","revision":1,"status":"active","type":"approach a supported exit before travel","global_milestone":"G4","baseline_iteration":2103,"review_baseline":2103,"N":4,"latest_review":"reviews/review-RE-C278-r2-close.md"} -->

# RE-C279 r1 — Walk to an exit before handoff

## Outcome and accounting

Add an explicit PORT_ONLY journey-panel action to approach a current-scene,
supported exit and execute its existing travel handoff only after the live
Player reaches an actually supported approach endpoint. Current exit marker
and Take execute immediate handoff; the new action must be visibly distinct,
not silently change those established actions. This is new interaction behavior,
not a C277 actor-retarget or C278 persistence finalizer.

Baseline and review baseline 2103; next 2104; N4, review by 2107 before
2108; hard maximum 10 unique starts. C278 CLOSED COMPLETED at finite
PORT_ONLY scope; C277 remains PARTIAL.

## Producers and dependent work

Inspect existing packaged exit row/point producer, grounded Player planner,
motion scheduler and actual `walk_exit_select` consumer first. Establish
whether a specific current-scene exit point has a reachable endpoint under
the existing port footprint and travel contract; do not assume marker box,
destination entry or arbitrary nearby point is a valid trigger. If the
producer cannot support the approach/handoff, retain the concrete refusal
and investigate a supported source-backed exit; do not invent a landing,
radius, coordinate or native trigger. Reuse existing scene/Player/earned
state and travel machinery; keep route identity and callback ownership
explicit. No general retarget redesign is required: safely refuse concurrent
motion if needed. Stop/Restart/scene changes must retire any pending handoff.

## Consumer acceptance

1. In an ordinary held panel with earned progress, choose an actual supported
   exit and invoke the new explicit approach action. Observe at least one
   presented intermediate position on the same Player; before arrival remain
   in the source scene with no travel. Observe the real endpoint and exactly
   one existing exit handoff to its actual destination scene; use a genuinely
   offered destination dialogue reply with earned progress preserved.
2. Stop before arrival and verify no deferred handoff after the scheduled
   callback would have fired. Exercise stale, unsupported or unreachable exit
   refusal without mutation. At a real fallible planning or destination
   preparation boundary restore the exact callable before raising, compare
   relevant Player/scene, progress and callback state, then retry the same
   action at an honestly supported boundary; no partial travel or duplicate
   handoff. If arrival failure occurs, report its actual retry semantics.
3. Preserve the existing direct exit action and held Kotar, Inventory/Journal,
   Restart/fresh offered play. Record source/destination identity and ordered
   motion/handoff observations; do not substitute a fixture or fabricated
   arrival for the intended consumer.

## Boundaries and review

Run the changed consumer scenario and affected narrow checks only. Use the
operator-away/idle/foreground gates for each desktop effect; background skips
before spawning. Inputs are immutable; runtime only disposable/work and
project writes only under project_root. No native travel trigger, occupancy,
timing, movement or world parity claim. Optimization UNMEASURED without a
fixed baseline. Local query/harness repairs and producer dependencies remain
in scope. Review at N, achieved outcome, material invalidation, necessary
protected change, or repeated equivalent failures without a useful in-plan
alternative. No user prerequisite; UA-C023-ATTACH optional/deferred,
UA-OMO-VERSION fulfilled. STOP/mode/owner/roles unchanged;
project_complete:false.
