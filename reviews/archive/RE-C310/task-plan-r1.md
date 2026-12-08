<!-- re-plan {"cycle_id":"RE-C310","revision":1,"status":"active","type":"Calculated Journey map-to-exit selection","global_milestone":"G4","baseline_iteration":2177,"review_baseline":2177,"N":3,"latest_review":"reviews/review-RE-C309-r1-close.md"} -->

# RE-C310 r1 — Select a current travel exit directly from the Journey map

## Outcome and accounting

Add a discoverable **select-only** action for a rendered current exit marker.
It selects and displays the exact row used by the existing **Take selected exit**
control without starting movement or changing scenes. On the earned `l1_3`
Kotar route this lets the player continue to `l1_2` without separately searching
the exit list or relying on the unsupported scheduled approach to that marker.

Cycle/review baseline 2177; N3, first 2178, review by 2180 before 2181.
Latest review: `reviews/review-RE-C309-r1-close.md`.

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

## Dependent work

1. Reuse `prepare_journey_panel` marker geometry, `journey_marker_click`'s
   current-hit checks, C303's `l1_3` marker and C264's live selector/explicit
   Take and priest continuation. Bind the rendered marker back to the full
   current row before publishing a selection; reject stale/ambiguous matches.
2. Wire the distinct action (e.g. a described secondary-click gesture) in
   the existing Tk Journey. Keep the Combobox's existing visible/live choice
   coherent, without invoking Take, the planner or a refresh that replaces
   the scene. Keep ordinary approach, its rollback, and the dropdown path.
3. Verify the single port scenario and the narrow control above. Fix the
   acquisition route **before** opening a window; use existing control/idle
   and foreground gates immediately around root and child creation, focus,
   selector events, actions and captures. Recheck activity and foreground
   after focus before delivery; stop on operator input. Do not copy C309's
   coarse focus/selection path. Attended work remains background-only.

## Boundaries and review

PORT_ONLY; no new travel destinations, automatic Take, path or landing
adjustments, native trigger or captured admission. Do not reopen C303's
walk-to-`[28,2935]` target or use seeded state as a substitute for earned
play. No generic input layer, protected-input changes or broad suite.
Optimization UNMEASURED; no user prerequisite. Optional UA-C023-ATTACH stays
deferred; UA-OMO-VERSION fulfilled.

After verified activation, the C309 reporter acknowledgement and live
STOP/owner/workflow gates, `begin --iteration 2178` before substantive work.
Review on achieved outcome, material invalidation or by 2180 before 2181.
