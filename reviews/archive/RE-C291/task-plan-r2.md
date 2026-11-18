<!-- re-plan {"cycle_id":"RE-C291","revision":2,"status":"active","type":"scheduled actor replacement safety","global_milestone":"G2","baseline_iteration":2127,"review_baseline":2128,"N":3,"latest_review":"reviews/review-RE-C291-r1.md"} -->

# RE-C291 r2 — Scheduled actor replacement safety

## Outcome and accounting

Prevent a demonstrable stale scheduled callback from advancing the wrong actor
route in the actual calculated journey viewer, if reproduced. Preserve the
completed 2128 start/report and r1 archive. Original baseline 2127; review
baseline 2128; next 2129; N3; review by 2131 before 2132. Cycle 1/10;
hard maximum ten unique substantive starts, including failed/interrupted.

Current source passes `previous_motion` into actor publication, correcting
the C277 source-level omission. Iteration2128 observed old ground and actor
tokens retired and unchanged old-event counts; no product change. Its scenario
did not capture the old pending callback, due time or Go invocation ordering,
or assert replacement progression against that due time. Original acceptance
therefore remains open; do not claim the reported before-due ordering as proven.
This is not a C277 proof finalizer or retrospective acceptance.

## Original acceptance and dependent work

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

## Revised approach

Use the retained actual-viewer route and narrowly observe the old token's
pending callback identity and schedule/due bound before replacement, then
record the actor Go invocation and publication ordering relative to that
deadline. Compare the new token's index, steps and events before and across
the old due boundary, not only the retired token's events; continue to offered
actor play and preserve the relevant Stop, failed replacement and Restart.
If the window cannot be established, report it rather than inferring timing
from a later sleep. Observe real scheduled behavior; identify instrumentation
and do not present programmatic controls as physical input. Reuse existing
journey planning and dialogue; local harness repairs and required producers
are in scope. No generic timer framework or invented timing.

## Boundaries and review

Review at N3, on achieved outcome, material invalidation, necessary protected
change, or repeated equivalent failures with no useful in-plan alternative.
Dynamic desktop work requires operator-away foreground/idle/abort gates;
only disposable/work is executable, authoritative and legacy inputs immutable.
C290 native fresh admission and automatic surface remain unresolved. No native
movement, timer, input or parity claim from a calculated viewer. PORT_ONLY;
optimization UNMEASURED; project_complete:false. UA-C023-ATTACH optional;
UA-OMO-VERSION fulfilled.
