<!-- re-plan {"cycle_id":"RE-C303","revision":1,"status":"active","type":"Scene exit-marker approach and travel","global_milestone":"G4","baseline_iteration":2167,"review_baseline":2167,"N":3,"latest_review":"reviews/review-RE-C302-r2-close.md"} -->

# RE-C303 r1 — Walk to a clicked exit before traveling

## Outcome and accounting

The calculated journey's scene exit marker currently invokes immediate Take,
even when the Player is far away. Its explicit Approach button already walks,
can be stopped, and hands off at a supported endpoint. Make the scene click
use that same scheduled approach; the explicit direct Take command remains
distinct. Outcome: follow a scene marker on foot to the next area and play
the destination interaction without also operating the exit selector.

Baseline and review baseline 2167; N3, first 2168, review by 2170 before
2171. Hard ceiling 10 unique starts. Latest review: `reviews/review-RE-C302-r2-close.md`.
C302 closed PARTIAL; no trade-window or earlier travel proof finalizer.

## Consumer acceptance

1. In the ordinary calculated Tk journey, use the held C279/C295 earned
   `l1_2` route and its actual rendered `tg_exit_L1_1.scr` marker. Send a
   Label click at its current rendered hit box from the distant source
   position. Observe positive same-level movement of the same Player before
   any level change. Stop mid-approach; the source remains playable and
   does not hand off. Click the same current marker again, complete exactly
   one packaged handoff to `l1_1`, and play the offered guardian reply2238
   from page2237. Hero bracelet and earned quest/diary state reach the
   destination intact; the guardian reply retains its existing result.
2. The clicked exact row remains authoritative by script/point/target/entry.
   A reached marker approach refusal (e.g. the real exit-row preparation
   call restored before a controlled failure) must not silently take the
   exit, change the current source/selection or publish motion. Restore the
   input and retry the same visible marker. Retain the existing open-page,
   ambiguous-hit and active-route refusal semantics for scene clicks; do not
   change the explicit Approach button's existing ground-retarget policy.
3. Preserve the existing `l1_3 → l1_2` graphical route through the marker
   with the new scheduled behavior and its existing named priest handoff.
   Keep explicit Take and terminal `exit-select` available with their own
   current semantics; do not silently convert a refused click to direct
   travel. Preserve Restart/fresh play on the held route. Verify only
   affected consumers, reusing the existing live Tk route and narrow checks.

## Dependent work

1. Join `journey_marker_click` and the render hit record to current
   `exit_rows` (`exit-select`). Check the existing `journey_exit_plan` /
   scheduler can use that exact row from both held starts; reuse C274
   rendered markers, C279's source approach and C295's destination handoff.
   An unreachable supported row is a named prerequisite failure, not a
   reason to clamp, substitute a marker or quietly keep instant click travel.
2. Route the marker through the shared scheduled admission and publication
   path, not a second planner. Candidate before live selection/motion;
   preserve the prior selector on refusal and retire source state only on
   accepted handoff. Keep existing explicit Approach/Take entry points and
   reuse the existing arrival rollback. Update affected consumers/docs.
3. Exercise the real gated marker clicks at a positive approach distance:
   stop/retry and offered guardian play; retain one direct scope check for
   the changed `l1_3 → l1_2` click/arrival. Migrate existing immediate-click
   assertions to the new consumer contract; checks specifically for direct
   Take should use the actual Take control. No unrelated timing matrix.

## Boundaries and review

PORT_ONLY; the current footprint/lattice approach is not a native trigger or
landing predicate. No new encounter, reachability/occupancy/landing algorithm,
map geometry, checkpoint format, audio, native/captured parity or optimization
claim. No new driver or role changes. Keep existing foreground/idle/ownership
gates, use no real audio, and preserve STOP. UA-C023-ATTACH optional/deferred;
UA-OMO-VERSION fulfilled. No user-only prerequisite.

After verified C302 activation/reporting and live preflight, record
`begin --iteration 2168` before substantive work. Review at N or a standard
early gate; N is not a quota.
