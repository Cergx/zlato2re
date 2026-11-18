<!-- re-plan {"cycle_id":"RE-C291","revision":1,"status":"active","type":"scheduled actor replacement safety","global_milestone":"G2","baseline_iteration":2127,"review_baseline":2127,"N":3,"latest_review":"reviews/review-RE-C290-r3-close.md"} -->

# RE-C291 r1 — Scheduled actor replacement safety

## Outcome and accounting

Prevent a demonstrable stale scheduled callback from advancing the wrong
actor route in the actual calculated journey viewer, if reproduced. Baseline
and review baseline 2127; next 2128; N3; review by 2130 before 2131. Hard
maximum ten unique substantive starts, including failed and interrupted.

C277 identified a source-level risk, not an observed double advance:
`journey_actor_approach` computes the previous motion but its publication did
not pass that token, while the callback reads the currently installed motion.
Use `reviews/review-RE-C277-r2-close.md`, current source and retained viewer
scenarios to check whether this remains true. This is a distinct product defect
investigation, not a C277 proof finalizer or retrospective acceptance.

## Acceptance and dependent work

1. From an actual l1_2 or l1_3 journey viewer, start a multi-step ground
   route, capture its live token, pending callback and due ordering, then use
   the real actor Go control before its due time. Observe the old callback's
   actual fate and the new route's step sequence. Establish a consumer-visible
   failure before asserting that double progression occurs; distinguish an
   unavailable timing window from a successful retirement.
2. If the current implementation demonstrably permits a stale callback to
   advance the replacement, repair that production path with the smallest
   supported change. Prove the observing regression fails on the old defect
   and passes after repair. If refuted, preserve the evidence and do not
   change product behavior to match the hypothesis.
3. Exercise the same actual consumer through one actor arrival and offered
   dialogue/reply, and retain Stop, a failed replacement and fresh Restart
   within the relevant changed scope. Compare actual motion/token/callback and
   visible state at the relevant boundaries; do not equate test-only injected
   timer actions with physical input or native timing.

Reuse existing journey planning, callback and dialogue consumers. Local
harness repairs and required input producers are in scope. Do not weaken
acceptance or create a generic timer framework. C290's native fresh admission
and automatic surface remain unresolved and are not this target.

## Boundaries and review

Review at N3, on achieved outcome, material invalidation, necessary protected
change, or repeated equivalent failures with no useful in-plan alternative.
Dynamic desktop work requires the operator-away foreground/idle/abort gates;
only disposable/work is executable, authoritative and legacy inputs immutable.
No native movement, timer, input or parity claim from a calculated viewer.
PORT_ONLY; optimization UNMEASURED; project_complete:false.
UA-C023-ATTACH optional; UA-OMO-VERSION fulfilled.
