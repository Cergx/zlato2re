<!-- re-plan {"cycle_id":"RE-C313","revision":1,"status":"active","type":"Calculated Journey left-click live-row refusal recovery","global_milestone":"G2","baseline_iteration":2181,"review_baseline":2181,"N":3,"latest_review":"reviews/review-RE-C312-r1-close.md"} -->

# RE-C313 r1 — Keep left-click map interaction usable after a live row refusal

## Outcome and accounting

A left-click on a valid actor or exit marker in the installed Journey map
must refuse visibly when the initial live lookup fails, without making the
user reload, move, or change the selection. The same click must still drive
the authored approach and offered dialogue after that read recovers.

Baseline and review baseline 2181; N3, first 2182, review by 2184 before
2185. Hard maximum 10 unique starts. N is not a quota. Latest review:
`reviews/review-RE-C312-r1-close.md`.

## Intended consumer acceptance

1. In the held earned `l1_2` panel reached by ordinary Take, use the actual
   rendered priest marker. Bind a one-shot refusal to the **first** real
   `speaker_rows()` read reached directly from the left-click handler,
   not a later planner or refresh. Show what the old handler does at that
   boundary. On repair the handler returns with a named refusal and no Tk
   callback error, keeps the installed frame, hits, actor selection and
   backing choice, Player/XY, view, motion and earned progress. Restore the
   exact callable before raising; repeat the same hit without reselection
   or travel and play offered 5224/568. Check the carried owner, overrides,
   ordered requests, diary and rows before refusal and after played close.
2. Continue from the same `l1_2` panel. Trigger the equivalent initial
   `exit_rows()` refusal from a **left-click** on the rendered
   `tg_exit_L1_1.scr` marker. The refusal retains the exit selection and
   backing choice as well as the frame, hits, Player/XY, view, motion and
   earned progress. Retry the identical click with no Stop/Take/reselection;
   observe positive motion, one `l1_1` handoff via `L1_1_e_L1_2`, then
   offered guardian 2237/2238. Before guardian play the earned progress
   must match the source; after its reply the bracelet and diary stay
   installed and the authored guardian override changes.
3. Keep right-click exit select-only, existing stale/ambiguous marker
   refusal and live planner/arrival validation intact. Inspect those
   boundaries in the diff; the two successful real left-click retries are
   the progress controls. No broad regression replay.

## Dependent work

1. Bind `journey_marker_click` to the image hit and its initial
   `exit_rows` / `speaker_rows` call sites, and distinguish them from
   `journey_exit_plan`, `journey_actor_plan`, and `journey_finish_exit`.
   Reuse the C312 earned route, C303 scheduled `l1_2` exit and C311 guardian
   conversation. Retain the smallest old-path evidence distinguishing
   callback escape from a planner refusal or unreached fault.
2. Contain only those initial row refusals before publishing a choice,
   moving or redrawing. Keep actor/exit identity and eligibility checks,
   selector meaning and planning/arrival contracts. Do not use cached rows
   as authority on refusal or change geometry, actor radius or movement.
3. Drive the two same-click recovery routes through offered replies in
   the ordinary panel; retain pre/post refusal and destination play
   observations rather than inferred booleans or a substitute button.

## Boundaries and review

PORT_ONLY. No native event/landing, physical/captured admission, new area
or planner, general Tk exception containment, or C303/C310/C311/C312 proof
replay. Optimization UNMEASURED; no protected-input changes.

Before desktop work, pass live control/idle checks before root/child
creation and focus; verify operator activity and exact OS foreground
immediately after focus and immediately before each delivery/capture.
Do not reuse the older focus/selector helpers unchanged. Abort on new
input or wrong foreground; attended work remains background-only. A
skipped UI run is not consumer acceptance.

Review on achieved outcome, a material route/scope change or the interval
limit. No user prerequisite: UA-C023-ATTACH optional/deferred,
UA-OMO-VERSION fulfilled. Before substantive 2182, default verifies
specialist execution and `reviews/transitions/RE-C312-to-RE-C313.json`,
aligns STATE, activates and acknowledges the one verified C312 result.
Pass live STOP/owner/workflow gates and durably record `begin --iteration
2182` before substantive work.
