<!-- re-plan {"cycle_id":"RE-C286","revision":2,"status":"active","type":"moving route to selected exit retarget","global_milestone":"G4","baseline_iteration":2116,"review_baseline":2117,"N":2,"latest_review":"reviews/review-RE-C286-r1.md"} -->

# RE-C286 r2 — Moving route to selected exit retarget

## Outcome and accounting

Allow a supported selected exit to replace an already MOVING ground route
without requiring a separate Stop, continuing from the actual live position to
the selected handoff and offered destination play. Baseline 2116; one completed
start 2117; review baseline 2117; next 2118; N2, review by 2119 before 2120.
This is new user-visible exit-directed retargeting, not a C277/C282 proof finalizer.

## Dependencies and work

`journey_exit_approach` currently refuses any MOVING token, while
`journey_ground_move` plans against the live session and publishes with the
previous token. Inspect the exit caller, selected row, planner, publication,
callback retirement and actual handoff before choosing the smallest supported
implementation. Reuse the earned l1_2 journey, Player and C279 selected exit;
follow actual required producers and consumers. Do not serialize motion, infer
native navigation, invent entries or replace acceptance with a fixture.

## Observable consumer acceptance

1. In one held graphical earned journey, start a real ground route, wait for a
   presented MOVING position, then invoke Approach selected exit without Stop.
   The new route starts from the actual live position, retires the old token,
   reaches the selected destination exactly once and offers actual play. Observe
   across the old callback's due interval so it cannot later move or hand off.
2. At a reached real exit planning or publication failure during a moving ground
   route, restore the callable before raising; compare the relevant live receiver
   and old token/callback, then immediately retry the identical exit action to
   the actual handoff. If timing changes a position, distinguish legitimate
   scheduled progress from preservation; do not assert blanket atomicity.
3. Preserve unsupported-exit and open-page refusals without unintended route
   cancellation, direct stopped exit approach, Stop/Restart/fresh play and
   C285 moving-exit Save/Load behavior at their exercised scope.

The r1 review found that the fault's pre-call receiver and callback ID were
not captured, and the old-token event baseline was taken only after arrival.
In the same held consumer, compare the relevant live receiver and exact callback
around the reached fault, distinguishing real scheduled progress; immediately
retry. Capture the retired token's event baseline at replacement and observe it
through its due interval while the new route remains active, then actual handoff
and offered play. Exercise the named open-page Approach refusal and unsupported
Approach while a ground route is moving, preserving applicable tokens. If a
combination is unreachable naturally, use and label a bounded consumer-level
intervention rather than claiming a different command covers it.

## Boundaries and review

Review on achieved outcome, material invalidation, necessary protected change,
repeated equivalent failures with no useful in-plan alternative, or after N2.
Local harness repair and necessary source/producer/reader work remain in scope.
Desktop only under operator-away, foreground/idle and abort gates; immutable
inputs and disposable/work boundaries unchanged. PORT_ONLY; no native route,
trigger, landing or timing parity; optimization UNMEASURED;
project_complete:false. UA-C023-ATTACH optional/deferred;
UA-OMO-VERSION fulfilled.
