<!-- re-plan {"cycle_id":"RE-C309","revision":1,"status":"active","type":"Calculated journey mid-route timer recovery","global_milestone":"G2","baseline_iteration":2176,"review_baseline":2176,"N":3,"latest_review":"reviews/review-RE-C308-r1-close.md"} -->

# RE-C309 r1 — Keep interrupted scheduled travel playable

## Outcome and accounting

When registration of the next movement tick refuses after a nonfinal
chunk has been presented, the calculated Journey must show a stopped
route at that position, not a MOVING token without a callback. The same
selected actor Go must recover from the visible position and reach a
playable offer without Restart, Load, Stop or reselection.

Cycle and review baseline 2176; N3, first 2177, review by 2179 before 2180.
Latest review: `reviews/review-RE-C308-r1-close.md`.

## Consumer acceptance

1. Use the earned C294 calculated `l1_2` route and actual Go widget with
   the current packaged priest row (`L0.P741_priest1`). The first timer
   must really fire and publish a nonfinal positive movement chunk.
   Refuse only the next real movement callback registration, after that
   presentation, with the exact `after` callable restored before raising.
   Where practical capture the old stalled token, expired ID and consumer
   symptom; if not reproduced, distinguish the inspected source risk
   from the observed refusal. Do not fault the initial timer or arrival
   compose.
2. At the repaired refusal, join the presented chunk's position/index
   and image to the stopped receiver on the same scene/Player. Require
   visible refusal, no pending callback for that route (real Tcl identity,
   not just a nullable field), no `actor_opened`/view/reply controls, and
   unchanged earned owner/overrides/requests/diary. Observe that the stopped
   route does not advance through its next normal tick interval.
3. Same Go on the held panel replans from that presented position without
   Restart, Load, Stop or reselection. One arrival publishes the actual
   priest page5224 and its controls; consume offered568, show the close and
   retained earned progress. No stale advance from the refused token.

## Dependent work

1. Bind the C294 held route, actual callback identity and first chunk
   publication to the nonfinal re-arm in `journey_motion_tick`. Use the
   existing project input/safety gates at the actual desktop edges; do
   not reuse C308's coarse guard path.
2. Keep the completed chunk and use the existing stopped motion state
   and status for next-registration refusal. Leave initial scheduling,
   path geometry, final handoffs and page preparation semantics unchanged.
3. Verify the actual fault, no-advance boundary, same-Go retry and offered
   play in one focused observing scenario. Do not run an unrelated suite.

## Boundaries and review

PORT_ONLY; one exercised positive-step actor route on the shared tick path,
not dynamic coverage of every actor/ground/exit route, native timer parity
or captured admission. No general scheduler, planner changes, new save
schema, protected-input changes, proof-only replay or earlier verdict
promotion. Optimization UNMEASURED. No user prerequisite; optional
UA-C023-ATTACH deferred, UA-OMO-VERSION fulfilled.

Use unattended away/foreground/idle gates; check before any window or
child creation, focus, selection, action and capture, recheck after focus
and before delivery, and stop on new operator input. Attended work stays
background-only. After verified activation, C308 reporter acknowledgement
and live STOP/owner/workflow preflight, `begin --iteration 2177` before
substantive work. Review on achieved outcome, material route invalidation,
or by 2179 before another start.
