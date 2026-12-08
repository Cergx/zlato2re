<!-- re-plan {"cycle_id":"RE-C287","revision":1,"status":"active","type":"moving exit to ground redirect","global_milestone":"G4","baseline_iteration":2118,"review_baseline":2118,"N":3,"latest_review":"reviews/review-RE-C286-r2-close.md"} -->

# RE-C287 r1 — Redirect a moving exit approach to ground

## Outcome and accounting

Let a user redirect an already MOVING selected-exit approach to a reachable
ground destination without Stop, preventing the retired exit from handing off
and continuing actual play in the original level. Baseline/review baseline
2118; next 2119; N3, review by 2121 before 2122. This is the reverse-direction
user interaction, not a C286 callback/refusal proof finalizer.

## Dependencies and work

Inspect the actual panel ground click caller, `journey_ground_move`, planner,
`journey_publish_motion`, callback retirement and exit handoff. Source currently
passes the active moving token to publication; establish whether the real
consumer already supports the desired behavior and repair only a demonstrated
gap. Reuse the earned l1_2 journey, selected C279 exit and actual Player.
Acquire actual required inputs; never substitute fixtures, fake a handoff or
invent native movement, landing or trigger behavior.

## Observable consumer acceptance

1. In one held graphical earned journey, start selected-exit approach, observe
   a presented MOVING position, then click a reachable different ground
   destination without Stop. The ground route starts from the live position,
   retires the old exit token, reaches its target and stays on the source level
   with no exit handoff through the old callback's due interval. Continue to
   an actually offered actor dialogue and consume an offered reply.
2. At a reached real ground planning or publication failure during moving exit
   approach, restore the exact callable before raising; compare live token,
   callback and relevant receiver, accounting for genuine scheduled progress.
   Immediately retry the same ground action and establish the actual consumer
   outcome. Do not assert general atomicity.
3. Preserve Stop, direct exit handoff and offered destination play, Restart/
   fresh play, and C285 moving-exit Save/Load at their exercised scopes.
   Exercise relevant reachable refusal without cancelling the active exit;
   describe any bounded intervention and do not claim unobserved combinations.

## Boundaries and review

Review on achieved outcome, material invalidation, necessary protected change,
repeated equivalent failures with no useful in-plan alternative, or after N3.
Local harness repair and necessary source/producer/reader work remain in scope.
Desktop only under operator-away, foreground/idle and abort gates; immutable
inputs and disposable/work boundaries unchanged. PORT_ONLY; no native route,
trigger, landing or timing parity; optimization UNMEASURED;
project_complete:false. UA-C023-ATTACH optional/deferred;
UA-OMO-VERSION fulfilled.
