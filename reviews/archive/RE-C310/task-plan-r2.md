<!-- re-plan {"cycle_id":"RE-C310","revision":2,"status":"active","type":"Calculated Journey map-to-exit selection","global_milestone":"G4","baseline_iteration":2177,"review_baseline":2178,"N":2,"latest_review":"reviews/review-RE-C310-r1.md"} -->

# RE-C310 r2 — Select and display a current travel exit from the Journey map

## Outcome and accounting

Add a discoverable **select-only** action for a rendered current exit marker.
It selects and displays the exact row used by the existing **Take selected exit**
control without starting movement or changing scenes. On the earned `l1_3`
Kotar route this lets the player continue to `l1_2` without separately searching
the exit list or relying on the unsupported scheduled approach to that marker.

Cycle baseline 2177; review baseline 2178; N2, first 2179, review by 2180
before 2181. Iteration2178 COMPLETED, one start preserved (cycle 1/10).
Latest review: `reviews/review-RE-C310-r1.md`.

## Consumer acceptance

1. Start with the ordinary calculated `l1_3` Journey, play Kotar to farewell
   and retain the earned state. Use the actual, visibly described select-only
   map gesture on the rendered `tg_exit_L1_2.scr` exit marker, at current label
   coordinates. Join it to the unique current executable `exit_rows` record
   (`exit-select [28,2935]`, target `L1_2`, entry `L1_2_e_L1_3`), and to the
   visible selector value/index and live choice. At selection there is no
   new route, callback, handoff or change to the position/progress.
2. Invoke **Take selected exit** separately, without a manual selector change
   or test-supplied row. Observe one actual `l1_2` handoff at the supported
   entry, the `5224` priest page and its offered `568` reply and close. Compare
   earned owner/overrides/ordered requests/diary/rows with arrival and after
   priest play. Selection alone must not Take, even on repeated selection.
3. An invalid hit (no unique current executable exit) must not select a
   different row, start motion or Take; an existing valid choice is retained.
   Keep the normal left-click behavior: exercise one reachable current exit
   marker's scheduled approach in `l1_2` (actual positive source movement
   before handoff or Stop), without requiring an unrelated travel replay.

On a reached exit-row reader refusal in the right-click callback, keep the
before-state backing choice, selector value/index/values and row cache
coherent, retain motion/level/XY/progress, show the refusal and let the same
gesture retry without selecting a dropdown row. No Tcl callback exception.

## Dependent work

1. Prepare the retained C310 driver **before** opening a window. Use
   existing control/idle and target foreground gates around root and child
   creation, focus, selector changes/events, invokes, clicks and captures
   that are used. Recheck activity and target foreground after focus and
   immediately before event delivery; abort on operator input or wrong
   target. Attended work remains background-only. Generated Tk events are
   not physical input.
2. Reach the defect on the actual earned `l1_3` marker: let the first
   `exit_rows` succeed and refuse the reader called from selector refresh.
   Record backing choice, selector presentation, row cache and callback
   outcome; source inspection alone is not an observed reproduction.
   Repair the ordering: resolve and validate one current row set and
   prepare selector data before publishing choice/cache/selector. A reader
   refusal must not partially publish. Do not add a retry or replace the
   scene. Keep dropdown selection, exact matching, left-click approach
   and explicit Take semantics.
3. On the repaired build, refuse the remaining candidate reader before
   publication; restore the exact callable and retry the same right-click
   on the held panel. Complete acceptance 1–3 on this route. Observe the
   mapped gesture hint and selector boundaries, no selection-initiated
   motion/after/Take, and one consumed explicit handoff at the entry, before
   priest play. For the left-click control require a positive live motion
   index **and** changed source XY before Stop at `l1_2`, not just MOVING.
   Prefer one focused repair/consumer iteration; the second start is for a
   concrete dependent obstacle, not a quota or proof-only replay.

## Boundaries and review

PORT_ONLY; no new travel destinations, automatic Take, path or landing
adjustments, native trigger or captured admission. Do not reopen C303's
walk-to-`[28,2935]` target or use seeded state as a substitute for earned
play. No generic input layer, protected-input changes or broad suite.
Optimization UNMEASURED; no user prerequisite. Optional UA-C023-ATTACH stays
deferred; UA-OMO-VERSION fulfilled.

After default verifies specialist execution, `verify-revision` and `revise`
on `reviews/transitions/RE-C310-r1-to-r2.json`, align STATE and pass live
STOP/owner/workflow gates. `begin --iteration 2179` before substantive work.
No REPORTS reset or reporter for r1. Review on achieved outcome, a valid
early-review condition or by 2180 before 2181.
