<!-- re-plan {"cycle_id":"RE-C291","revision":3,"status":"active","type":"scheduled actor replacement safety","global_milestone":"G2","baseline_iteration":2127,"review_baseline":2129,"N":3,"latest_review":"reviews/review-RE-C291-r2.md"} -->

# RE-C291 r3 — Scheduled actor replacement safety

## Outcome and accounting

Prevent a demonstrable stale scheduled callback from advancing the wrong actor
route in the actual calculated journey viewer, if reproduced. Preserve both
completed starts and reports (2128–2129) and the r1/r2 archives. Original
baseline 2127; review baseline 2129; next 2130; N3; review by 2132 before
2133. Cycle 2/10; hard maximum ten unique substantive starts, including
failed/interrupted.

Current source passes `previous_motion` into actor publication, correcting
the C277 source-level omission. The held PORT_ONLY viewer recorded old
`after#78`, retirement to `STOPPED`/`retargeted` with `after_id=None`, and
three unchanged old-token events after retirement. The 2129 trace used a
synthetic deadline and sampled around helpers that pump Tk; it does not
establish actual Go-before-due ordering, uninterrupted blocking through
the old due bound or the first replacement step and exact progression.
Criterion 1 remains open. No stale/double advance was observed, but this
trace does not exclude it. No product change.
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

1. Reuse the held actual-viewer route. Passively observe scheduling where
   Tk registers the old callback: monotonic registration bounds, its live
   token, after identity and actual scheduled delay/due bound. Record
   callback entry/return and Go's exact button invocation, handler and
   replacement publication boundaries on the same clock. Keep event-loop
   pumping outside any claimed uninterrupted span; do not substitute helper
   timestamps or drive a scheduled callback by hand.
2. Join each scheduled replacement callback to its token/index and each step
   change across the old due bound, including initial publication and first
   actual step. Account for the old callback's observed fate. Infer synchronous
   blocking only from the observed entry/return ordering; if the actual useful
   window is unavailable, report it rather than substituting a later poll.
   Repair product code only on a demonstrated consumer-visible defect.
3. Retain the same actor arrival and offered dialogue/reply, Stop, failed
   replacement and fresh Restart within scope. Identify instrumentation;
   programmatic controls are not physical input. Reuse existing journey
   planning/dialogue. Local harness repairs and required producers remain
   in scope; no generic timer framework or invented timing.

## Boundaries and review

Review at N3, on achieved outcome, material invalidation, necessary protected
change, or repeated equivalent failures with no useful in-plan alternative.
Dynamic desktop work requires operator-away foreground/idle/abort gates;
only disposable/work is executable, authoritative and legacy inputs immutable.
C290 native fresh admission and automatic surface remain unresolved. No native
movement, timer, input or parity claim from a calculated viewer. PORT_ONLY;
optimization UNMEASURED; project_complete:false. UA-C023-ATTACH optional;
UA-OMO-VERSION fulfilled.
