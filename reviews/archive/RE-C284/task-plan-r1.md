<!-- re-plan {"cycle_id":"RE-C284","revision":1,"status":"active","type":"post-dialogue journey snapshot","global_milestone":"G5","baseline_iteration":2113,"review_baseline":2113,"N":3,"latest_review":"reviews/review-RE-C283-r1-close.md"} -->

# RE-C284 r1 — Closed post-dialogue journey snapshot

## Outcome and accounting

Allow a supported earned l1_2 graphical journey to Save its actual position
and carried progress after an actor's offered dialogue closes and the session
target has become that speaker, then stopped Load the document and continue
actual offered play. Baseline/review baseline 2113; next 2114; N3; review by
2116 before 2117. This is new user-visible Save behavior, not a C283 proof
finalizer. Source guard `walk_save_journey_position` currently requires target
(309,51); C283 observed Load with speaker target (289,59).

## Dependencies and work

Reuse the existing packaged-edge identity reconstruction, adopted entry,
earned journey profile, checkpoint writer/loader, Player and ordinary panel.
First bind the actual closed post-dialogue target and carried state to the
Save caller and writer/profile guards. Permit only a validated adopted entry
and supported earned profile; keep page-open and unsupported contexts refused.
Use the packaged destination identity for checkpoint serialization rather than
silently treating the speaker as the entry. Preserve exact resource/geometry,
origin and progress checks; do not serialize a page or movement route.

In one held supported journey, earn the real progress, reach a priest, consume
an offered reply and close the page; observe the actual changed speaker target.
Save the live position and progress, then change position and Load that exact
document while stopped; prove restored position/progress and no automatic
motion or stale page. Approach and consume actual offered play after Load.
Retain the C283 actor-moving/ground snapshot and Stop/Restart/fresh behavior.

At a reachable actual writer publication failure, restore the callable before
raising, compare prior target bytes and relevant live session/receiver, and
immediately retry the same Save to complete the route. Exercise open-page and
unsupported-entry/profile refusals against the real consumer. Follow required
producer/reader dependencies; do not substitute fixture-only acceptance.

## Consumer acceptance

1. Closed post-dialogue Save at a speaker target publishes the supported
   document with position, carried progress and validated packaged entry joined
   to live state; an open page and unsupported context refuse honestly.
2. Stopped Load of that exact document after a changed position restores saved
   position/progress without automatic motion or stale page; actual actor
   approach and offered reply work afterward. Held actor-moving/ground Save,
   Stop and Restart/fresh behavior remain usable.
3. A reached real writer publication fault preserves prior target bytes and
   relevant live receiver; exact callable restoration and immediate identical
   Save retry succeed. Name the fault boundary, and do not infer broader
   atomicity or native save/world parity.

## Boundaries and review

Review on achieved outcome, material invalidation, necessary protected change,
repeated equivalent failures with no useful in-plan alternative, or after N3.
Local harness repair and required producers remain in scope. Desktop use only
under existing operator-away, foreground/idle and abort gates; immutable inputs
and disposable/work boundaries unchanged. PORT_ONLY; optimization UNMEASURED;
project_complete:false. UA-C023-ATTACH optional/deferred, UA-OMO-VERSION fulfilled.
