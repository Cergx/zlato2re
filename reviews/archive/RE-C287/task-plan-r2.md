<!-- re-plan {"cycle_id":"RE-C287","revision":2,"status":"active","type":"moving exit to ground redirect","global_milestone":"G4","baseline_iteration":2118,"review_baseline":2119,"N":2,"latest_review":"reviews/review-RE-C287-r1.md"} -->

# RE-C287 r2 — Redirect a moving exit approach to ground

## Outcome and accounting

Keep the original r1 outcome and all three acceptance criteria: redirect a
MOVING selected-exit approach to a reachable different ground destination
without Stop, prevent the retired exit handoff and continue actual play on the
source level. Baseline 2118; one COMPLETED start 2119 retained; review baseline
2119, next 2120, N2, review by 2121 before 2122; cycle hard maximum 10.

## Dependencies and work

Reuse the existing held graphical journey, actual Player and
`journey_ground_move`/planner/publication path; repair only a demonstrated
consumer gap. The 2119 route already reached ground [3918,847] on l1_2 after
retiring the exit and consumed an offered priest reply. Its real compose
publication fault retained the token and compared selected receiver fields,
but did not compare a pre-fault callback value with the post-fault one.
Open-page and unsupported Approach refusals were exercised while stopped.
Preserve the original reports and evidence; the review narrows those claims.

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
   Record the pre/post callback values or the actual rescheduling and receiver
   observations; immediately retry the same ground action and establish the
   actual consumer outcome. Do not assert general atomicity.
3. Preserve Stop, direct exit handoff and offered destination play, Restart/
   fresh play, and C285 moving-exit Save/Load at their exercised scopes.
   Exercise an independent relevant ordinary reachable refusal while the exit
   is MOVING without cancelling it; describe any bounded intervention and do
   not claim unobserved combinations. The injected fault in criterion 2 alone
   is not this ordinary refusal.

## Boundaries and review

Acquire actual required inputs; no fixture or invented native behavior. The
zero-step ground publication branch has a source-inspected token/callback
retirement risk, not an observed handoff; investigate it only if the real
current-position click is relevant, without replacing the different-ground
outcome. Review on achieved outcome, material invalidation, necessary protected
change, repeated equivalent failures with no useful in-plan alternative, or
after N2. Local harness repair and necessary source/producer/reader work remain
in scope. Desktop only under operator-away, foreground/idle and abort gates;
immutable inputs and disposable/work boundaries unchanged. PORT_ONLY; no
native route, trigger, landing or timing parity; optimization UNMEASURED;
project_complete:false. UA-C023-ATTACH optional/deferred;
UA-OMO-VERSION fulfilled.
