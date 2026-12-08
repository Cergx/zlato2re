<!-- re-plan {"cycle_id":"RE-C314","revision":1,"status":"active","type":"Calculated Journey bounded exit-approach planning","global_milestone":"G4","baseline_iteration":2182,"review_baseline":2182,"N":3,"latest_review":"reviews/review-RE-C313-r1-close.md"} -->

# RE-C314 r1 — Bound the work of planning a scheduled exit

## Outcome and accounting

The ordinary Approach control and rendered exit left-click share
`journey_exit_plan`. Today it can run `_walk_plan_goal` separately for
each unblocked endpoint candidate, restarting from the same Player and
folding route-limit and unexpected search exceptions into candidate misses.
Make the existing decision with at most one bounded traversal; keep valid
scheduled travel playable and distinguish checked no-route, search-limit,
and actual read/geometry failures. Source-inspected; latency UNMEASURED.

Baseline and review baseline 2182; N3, first 2183, review by 2185 before
2186. Hard maximum 10 unique starts. N is not a quota. Latest review:
`reviews/review-RE-C313-r1-close.md`.

## Intended consumer acceptance

1. From the ordinary calculated panel, bind the actual `l1_3`
   `tg_exit_L1_2.scr` row at `[28,2935]` and the executable `l1_2`
   `tg_exit_L1_1.scr` row. Retain exact starts, Player lattice, live exit
   row and old outcome, measured search invocations or expanded anchors,
   and invoke-to-return times on matched inputs. Compare before/after
   under the same scope and warm/cold conditions. Show reduced traversal
   work on a real repeat-search case, or report no demonstrated practical
   gain. A cap hit is not a measured unreachable case; no speedup claim
   without timing evidence beyond noise.
2. Keep the existing bounded candidate region, valid footprint, ranking
   `(Manhattan distance to authored point, x, y)`, 65,536-anchor budget
   and deterministic cardinal tie order. Keep the best ranked reachable
   candidate found within that budget, not the closest by path length or
   the first candidate visited. Show one distinguishing ranked-choice
   witness and one no-candidate/limit distinction; do not conflate an
   unexpected source read failure with either. No changed row type,
   arrival authority, or silent fallback. If `l1_3` still has no supported
   route under this contract, the actual control refuses with no travel
   or position/choice loss; explicit Take stays separate.
3. Through the real rendered `l1_2` exit click (no timer substitution),
   compare source, chosen endpoint and cardinal route against the
   baseline, observe positive movement and one actual `l1_1` handoff via
   `L1_1_e_L1_2`, then play offered guardian2237/2238. Compare earned
   owner, overrides, ordered requests and diary/rows before guardian play;
   keep bracelet1019×1/root482 and authored guardian override after play.
   Confirm the Approach button uses the same planner in source and
   use it for the matched `l1_3` case. No unrelated regression replay.

## Dependent work

1. Reuse C303 exact row, C311/C313 earned guardian route, the current
   `journey_exit_plan` row/footprint binding and `_walk_plan_goal`
   traversal contract. Identify the repeated-search case and failure
   provenance before changing code; collect the narrow matched baseline.
2. Search the current bounded frontier once, retaining only what route
   reconstruction needs. Preserve the existing path sequence for a
   chosen endpoint and early stop when no better endpoint can be chosen.
   Keep packaged source point/mask checks and destination revalidation
   in their existing consumers. Do not fork the motion player.
3. Verify only ranking, limits, measured workload and ordinary scheduled
   travel. If no practical repeat-search cost is established after the
   bounded acquisition, bring the exact measured result to review; do
   not enlarge search budgets or change geometry to make `l1_3` pass.

## Boundaries and review

PORT_ONLY. No native trigger, occupancy, placement, physical/captured
admission, new route geometry, or C303/C313 proof replay. No protected
input changes. Use background-safe source/work measurements before any
desktop run. For the real Tk case, pass live owner/STOP/control/idle
checks before root/child creation and focus, verify operator activity
and exact foreground immediately after focus and before each delivery
or capture. Do not reuse C313 focus/selector helpers unchanged. Abort
on new input/wrong foreground; an attended run remains background-only.
A skipped UI run is not acceptance.

Review on achieved outcome, material route/scope change or the interval
limit. No user prerequisite: UA-C023-ATTACH optional/deferred and
UA-OMO-VERSION fulfilled. Default verifies specialist execution and
`reviews/transitions/RE-C313-to-RE-C314.json`, aligns STATE, activates,
then acknowledges the single verified C313 result. Pass live gates and
durably record `begin --iteration 2183` before substantive work.
