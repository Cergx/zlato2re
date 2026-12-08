<!-- re-plan {"cycle_id":"RE-C314","revision":2,"status":"active","type":"Calculated Journey bounded exit-approach planning","global_milestone":"G4","baseline_iteration":2182,"review_baseline":2183,"N":2,"latest_review":"reviews/review-RE-C314-r1.md"} -->

# RE-C314 r2 — Stop a bounded exit search at the best eligible endpoint

## Outcome and accounting

Approach and rendered exit left-click share `journey_exit_plan`. R1 replaced
per-candidate searches with one bounded traversal. The real `l1_3` refusal
cost fell from 1,534 search calls and 17.396/17.562 s cold/warm to one call
and 0.01198/0.01198 s. The real `l1_2` positive endpoint and runs stayed the
same, but the traversal continued to 65,536 discoveries after reaching
the first eligible candidate: 0.0950 s legacy vs 0.2739 s r1, timed inside
the planning loop on this host. Better raw ranks rejected by `Player.blocked`
cannot win. Finish the same bounded planner without this avoidable work.

Cycle baseline 2182; 2183 completed and preserved (1/10). Review baseline
2183; N2, first 2184, review by 2185 before 2186. Hard maximum 10 unique
starts. N is not a quota. Latest review: `reviews/review-RE-C314-r1.md`.

## Intended consumer acceptance

1. Bind the ordinary panel's `l1_3` `tg_exit_L1_2.scr` at `[28,2935]` and
   earned `l1_2` `tg_exit_L1_1.scr` to their starts, Player lattice,
   exact live rows and legacy/r1 outcomes. Retain actual calls or discovered
   anchors plus comparable cold/warm invoke-to-return times with identical
   measurement boundaries. Keep one traversal and the measured work reduction
   on the real `l1_3` refusal. `l1_2` must stop at its first eligible winner
   without hitting the cap. Report timing spread and any remaining elapsed
   regression as measured; no generic speedup claim or cap-as-no-route.
2. Preserve the bounded candidate region, same footprint, ranking
   `(Manhattan distance to authored point, x, y)`, 65,536-anchor budget
   and N/E/S/W cardinal tie order. Demonstrate that blocked better raw
   ranks do not keep searching after the best eligible goal is reached,
   while a better eligible goal farther by path still wins when reached.
   If no eligible better endpoint has been reached, stop only when its
   impossibility is known or the budget is exhausted; return the best reached
   eligible candidate at the cap, and distinguish no-route, limit without
   candidate and actual source failure. Check work/stop, not just endpoint,
   in the new regression. Keep explicit Take and arrival authority separate.
3. Use the real rendered `l1_2` left-click with normal motion delivery;
   join actual motion source, endpoint and cardinal runs to the legacy
   plan and record positive movement, one `l1_1` handoff via
   `L1_1_e_L1_2`, and offered guardian 2237/2238 play. Compare earned owner,
   overrides, ordered requests and diary/rows before guardian play; keep
   bracelet 1019×1/root 482 and authored guardian override after play.
   Use the shared Approach button on matched `l1_3`: checked no-route with
   unchanged choice, XY and motion and no travel. Reuse earned fixtures;
   no unrelated regression replay or timer substitution.

## Dependent work

1. Reuse C314 r1's pinned host samples, source and earned C311/C313
   consumer. At the planner, establish which better candidates can compete
   using the same footprint predicate, with no second BFS or new geometry.
   Preserve the deterministic path for any selected anchor. Keep no-route,
   cap and geometry/read behavior explicit; do not swallow failures.
2. Verify with a narrow distinguishing planner check and one matched real
   consumer scenario. Capture exact compared inputs/outputs, not just
   equality flags or a claimed benchmark. Use a compliant input/acquisition
   path; the r1 helper checks before focus but lacks immediate post-focus
   foreground/activity and per-delivery checks. No new harness framework.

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

Review on achieved outcome, material route/scope change or interval limit.
No user prerequisite: UA-C023-ATTACH optional/deferred; UA-OMO-VERSION
fulfilled. Default verifies specialist execution, then `verify-revision`
and `revise` on `reviews/transitions/RE-C314-r1-to-r2.json`, and aligns the
sole STATE NEXT. No new cycle, REPORTS reset or reporter. Pass live gates
and durably record `begin --iteration 2184` before substantive work.
