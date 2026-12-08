<!-- re-plan {"cycle_id":"RE-C288","revision":1,"status":"active","type":"zero-distance ground interruption","global_milestone":"G2","baseline_iteration":2120,"review_baseline":2120,"N":3,"latest_review":"reviews/review-RE-C287-r2-close.md"} -->

# RE-C288 r1 — Current-position ground interruption and subsequent play

## Outcome and accounting

Make a real current-position ground click during an active route safely
interrupt it, when that click is supported and reachable by the actual panel.
Follow it with another ordinary route and offered play without a stale timer
driving or prematurely completing the new route. This is distinct user-visible
zero-distance interruption, not a C287 proof finalizer. Baseline/review
baseline 2120; next 2121; N3, review by 2123 before 2124; hard maximum 10.

## Dependencies and work

Inspect actual image coordinates, marker hit testing, ground planner,
`journey_publish_motion`, token retirement and shared callback. Acquire an
unmarked in-bounds current-cell click in a held graphical journey with the
real Player and active motion. The source-inspected empty-step ground branch
does not retire `previous_motion`; `journey_motion_tick` reads the current
token. Neither a reachable click nor a resulting stale-timer defect is yet
observed. Reproduce through the intended consumer; repair a demonstrated
defect, not a hypothetical native rule. If the actual click is intercepted
or unsupported, investigate a supported unmarked current cell or record the
precise reachability limit rather than substituting a direct internal call.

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
