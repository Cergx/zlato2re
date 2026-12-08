<!-- re-plan {"cycle_id":"RE-C283","revision":1,"status":"active","type":"moving-actor position snapshot","global_milestone":"G5","baseline_iteration":2112,"review_baseline":2112,"N":3,"latest_review":"reviews/review-RE-C282-r2-close.md"} -->

# RE-C283 r1 — Moving-actor journey snapshot

## Outcome and accounting

Allow an ordinary graphical journey to save a supported earned position while
an actor approach is MOVING, then Load that position after motion stops and
continue actual offered play. Baseline/review baseline 2112; next 2113; N3;
review by 2115 before 2116. This is new user-visible Save behavior, not a
proof-only finalizer or promotion of C282/C277.

## Dependencies and work

Reuse the C278 moving-ground snapshot and existing earned journey checkpoint
profiles, Player, actor approach, Save/Load and dialogue consumer. The current
`journey_save` expressly rejects non-ground MOVING tokens. Bind checkpoint
profile and live receiver/source semantics before the smallest safe change:
snapshot the current valid position and carried progress, never the callback,
target route or a promise to resume it. Retain refusal for unsupported profiles,
open pages and moving exit routes unless independently justified by evidence.
Preserve ground Save and Load's existing moving-route restriction.

In one held supported journey, earn the actual required progress, approach a
reachable actor and Save during observed actor motion. Bind the exact saved
position to the document, verify the same live token continues to its real
offered page, then Stop a separate approach, Load the saved document and
verify the restored position/progress without automatic motion or stale page.
Approach an actor from the restored position and consume an offered reply.
Retain supported held progression, Stop and Restart/fresh play.

At a reachable actual snapshot-writer publication failure, restore the real
callable before raising. Compare old target bytes and live token/callback,
receiver and position around the fault without forbidding legitimate scheduled
progress; immediately retry the same Save and complete the route. Exercise the
unsupported or open-page refusal without replacing the real consumer.

## Consumer acceptance

1. During an actual moving actor approach, supported Save publishes a document
   whose position and progress join to the live snapshot; the same route
   continues to genuinely offered dialogue. No serialized motion is claimed.
2. A stopped Load of that exact document restores position/progress without
   stale or automatic motion/page; actual actor approach and offered reply work
   afterward, with supported ground Save, Stop and Restart/fresh retained.
3. A real writer publication fault preserves prior target bytes and the
   relevant live receiver and pending route, with exact callable restoration
   and immediate identical Save retry; unsupported/open-page refusal remains
   honest. Name the exact fault boundary and do not infer broader atomicity.

## Boundaries and review

Review upon achieved outcome, material invalidation, necessary protected change,
repeated equivalent failures with no useful in-plan alternative, or after N3.
Local harness repair and required producers remain in scope. Desktop use only
under existing operator-away, foreground/idle and abort gates; immutable inputs
and disposable/work boundaries remain unchanged. PORT_ONLY; no native movement,
admission, world-save or whole-game parity. Optimization UNMEASURED;
project_complete:false. UA-C023-ATTACH optional/deferred, UA-OMO-VERSION fulfilled.
