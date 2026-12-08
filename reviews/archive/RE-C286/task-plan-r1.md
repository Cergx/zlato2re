<!-- re-plan {"cycle_id":"RE-C286","revision":1,"status":"active","type":"moving route to selected exit retarget","global_milestone":"G4","baseline_iteration":2116,"review_baseline":2116,"N":3,"latest_review":"reviews/review-RE-C285-r1-close.md"} -->

# RE-C286 r1 — Moving route to selected exit retarget

## Outcome and accounting

Allow a supported selected exit to replace an already MOVING ground route
without requiring a separate Stop, continuing from the actual live position to
the selected handoff and offered destination play. Baseline/review baseline
2116; next 2117; N3, review by 2119 before 2120. This is new user-visible
exit-directed retargeting, not a C277/C282 proof finalizer.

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

## Boundaries and review

Review on achieved outcome, material invalidation, necessary protected change,
repeated equivalent failures with no useful in-plan alternative, or after N3.
Local harness repair and necessary source/producer/reader work remain in scope.
Desktop only under operator-away, foreground/idle and abort gates; immutable
inputs and disposable/work boundaries unchanged. PORT_ONLY; no native route,
trigger, landing or timing parity; optimization UNMEASURED;
project_complete:false. UA-C023-ATTACH optional/deferred;
UA-OMO-VERSION fulfilled.
