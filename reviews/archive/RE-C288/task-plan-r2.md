<!-- re-plan {"cycle_id":"RE-C288","revision":2,"status":"active","type":"zero-distance ground interruption","global_milestone":"G2","baseline_iteration":2120,"review_baseline":2121,"N":3,"latest_review":"reviews/review-RE-C288-r1.md"} -->

# RE-C288 r2 — Current-position ground interruption and subsequent play

## Outcome and accounting

Make a real current-position ground click during an active route safely
interrupt it, when that click is supported and reachable by the actual panel.
Follow it with another ordinary route and offered play without a stale timer
driving or prematurely completing the new route. This is distinct user-visible
zero-distance interruption, not a C287 proof finalizer. Baseline 2120; one
completed start 2121; review baseline 2121, next 2122; N3, review by 2124
before 2125; hard maximum 10 unique cycle starts.

## Dependencies and work

The actual Tk current-cell click reached the zero-step branch in iteration
2121; the fixed branch retires the old ground token and the test observes
unchanged position through 1.4s. It then processes that old due interval
before starting a new route, so it does not exercise the original required
overlap. Retain the existing fix and real widget event. Capture the old
pending callback and its due interval; interrupt without Stop and start the
ordinary new route before that interval, then observe the old deadline while
the new token is MOVING and distinguish its own scheduled progress. Do not
substitute direct internal publication. If practical use a bounded observing
red/green control for omitted retirement, restoring the callable/code exactly;
do not claim a pre-fix observed double step without such observation.

## Observable consumer acceptance

1. Observe an active presented route and its live position/token/callback,
   deliver the actual current-cell ground click without Stop, and establish
   the resulting zero-step decision and old-token/callback lifetime. Observe
   the relevant due interval and source level; compare actual live state and
   visible status. Do not assume a click reaches the branch.
2. In the same held journey, repeat the interruption as necessary and start an
   ordinary new route before any surviving old callback could matter. Measure
   actual scheduling and movement rather than infer absence from a stopped
   token. Reach the intended endpoint once and continue to an actual offered
   actor reply, with no unexpected old handoff or extra progression. If a
   defect is reached, provide a consumer-observing regression and fix.
3. Retain a different-ground redirect, ordinary Stop and direct selected-exit
   handoff/destination play at exercised scopes; test a reached preparation
   refusal and identical retry only where necessary to the new interruption.
   Compare exact callback and relevant receiver with legitimate scheduled
   progress accounted for; never claim general atomicity.

## Boundaries and review

Use actual required inputs; no fixture-only acceptance or invented native
behavior. Review early on achieved outcome, material invalidation, necessary
protected change, repeated equivalent failures with no useful in-plan
alternative, or at N3. Local harness and producer repairs are in scope.
Desktop only under operator-away, foreground/idle and abort gates; immutable
inputs and disposable/work boundaries unchanged. PORT_ONLY; no native route,
trigger, landing or timing parity; optimization UNMEASURED;
project_complete:false. UA-C023-ATTACH optional/deferred;
UA-OMO-VERSION fulfilled.
