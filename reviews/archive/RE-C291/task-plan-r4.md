<!-- re-plan {"cycle_id":"RE-C291","revision":4,"status":"active","type":"scheduled actor replacement safety","global_milestone":"G2","baseline_iteration":2127,"review_baseline":2130,"N":3,"latest_review":"reviews/review-RE-C291-r3.md"} -->

# RE-C291 r4 — Scheduled actor replacement safety

## Outcome and accounting

Prevent a demonstrable stale scheduled callback from advancing the wrong actor
route in the actual calculated journey viewer, if reproduced. Preserve all three
completed starts and reports (2128–2130) and the r1–r3 archives. Original
baseline 2127; review baseline 2130; next 2131; N3; review by 2133 before
2134. Cycle 3/10; hard maximum ten unique substantive starts, including
failed/interrupted.

Current source passes `previous_motion` into actor publication, correcting
the C277 source-level omission. The held PORT_ONLY viewer joined the actual
old `after#78` registration to its cancel call after the due bound; the old
wrapper did not run and the retired token stayed STOPPED with three events.
The first replacement callback entered near its own due bound, and the retained
stage contains one contiguous 53-step chunk. But the Go timestamp still precedes
an event-pumping gate inside `act()`. Helper return is not publication return;
the deadline and first-step fields are later polls. Criterion 1 remains partial;
no stale/double advance observed, no product change.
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

1. Reuse the shortest supported held-viewer path that exercises original 1–3
   with its actual l1_2/l1_3 controls, route producer and actor dialogue. Time
   real Tk registration for the live old after identity on the same monotonic
   clock as Go. Keep required foreground/idle/abort gates; separate their event
   pumps from the actual invocation/command entry and return. Do not bypass a
   gate or delay, substitute or manually dispatch a scheduled callback.
2. Observe actual Go invocation/handler bounds, replacement publication with
   token/index, and old cancel and callback fate. Explicitly compare invocation
   with the old registration-derived due bound; if the handler spans it, record
   any intervening pumps. Join each replacement callback across that bound to
   its scheduled identity, entry/return token/index and actual ordered step
   changes, beginning with the first step; a later index poll is not the first
   step. Distinguish a missed before-due window from successful retirement.
3. Retain one offered actor arrival/reply, Stop, a reached failed replacement
   with retry and fresh Restart in the actual consumer. Repair production only
   if stale/double advance is demonstrated, with the original observing
   regression requirement. Do not repeat a full inherited scenario if a shorter
   existing acquisition covers the same acceptance; no new timer framework,
   physical-input claim or fabricated timing.

## Boundaries and review

Review at N3, on achieved outcome, material invalidation, necessary protected
change, or repeated equivalent failures with no useful in-plan alternative.
Dynamic desktop work requires operator-away foreground/idle/abort gates;
only disposable/work is executable, authoritative and legacy inputs immutable.
C290 native fresh admission and automatic surface remain unresolved. No native
movement, timer, input or parity claim from a calculated viewer. PORT_ONLY;
optimization UNMEASURED; project_complete:false. UA-C023-ATTACH optional;
UA-OMO-VERSION fulfilled.
