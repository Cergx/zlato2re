<!-- re-plan {"cycle_id":"RE-C282","revision":1,"status":"active","type":"selected-actor motion replacement","global_milestone":"G2","baseline_iteration":2110,"review_baseline":2110,"N":3,"latest_review":"reviews/review-RE-C281-r2-close.md"} -->

# RE-C282 r1 — Selected-actor movement replacement

## Outcome and accounting

Make an ordinary graphical journey's Go to selected actor safely replace an
already moving supported route and lead to the newly selected actor's actual
offered dialogue. Baseline/review baseline 2110; next 2111; N3; review by 2113
before 2114. This is a new consumer behavior, not promotion of C277's PARTIAL
verdict or a native movement claim.

## Dependencies and work

Reuse the existing journey Player, actor selector, planner, scheduled motion
and offered-dialogue consumer. `journey_actor_approach` computes a moving
`previous_motion` but currently omits it from `journey_publish_motion`; ground
retarget passes it. The old callback's possible survival is source-inspected,
not an observed double step. Bind the actual callback/token lifecycle before
the smallest supported fix; avoid replacing movement or fabricating admission.

Use a real held journey panel and supported reachable actors. Start real motion,
select a different actor and invoke Go while moving. Observe the installed and
retired token/callback, actual walker steps and selected dialogue; wait long
enough to detect a stale callback or unwanted old-actor page. Exercise the real
actor replacement failure boundary after meaningful preparation, restore the
actual callable, verify preservation, then immediately retry the identical Go.
Follow necessary local caller/producer dependencies and preserve existing
ground/actor Stop and ordinary offered play; no new proof-only finalizer.

## Consumer acceptance

1. A moving route is replaced through actual selected-actor Go. Old scheduled
   work is retired and cannot step/open its old target; the current Player
   reaches the new actor and displays genuinely offered dialogue once. Record
   enough timing, identity and state to distinguish the callbacks.
2. A reachable fault on actor replacement preserves the prior moving receiver,
   its pending work and relevant choice/presentation; restore before raising
   and immediately retry the same action successfully. Name the exact fault
   stage and do not claim broader publication atomicity than observed.
3. Stop, supported held progress and Restart/fresh offered play remain usable
   in the same ordinary consumer. No native timing, occupancy, pathing or
   whole-game parity; label this finite behavior PORT_ONLY.

## Boundaries and review

Review upon achieved outcome, material invalidation, necessary protected change,
repeated equivalent failures with no useful in-plan alternative, or after N3.
Local harness repair and required producers are in scope. Desktop use only under
existing operator-away, foreground/idle and abort gates; immutable inputs and
disposable/work boundaries remain unchanged. No new user prerequisite;
UA-C023-ATTACH optional/deferred, UA-OMO-VERSION fulfilled. Optimization
UNMEASURED; project_complete:false.
