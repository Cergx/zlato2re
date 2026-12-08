<!-- re-plan {"cycle_id":"RE-C295","revision":1,"status":"active","type":"bounded scheduled exit handoff recovery","global_milestone":"G4","baseline_iteration":2137,"review_baseline":2137,"N":3,"latest_review":"reviews/review-RE-C294-r2-close.md"} -->

# RE-C295 r1 — Preserve the reached exit when the destination frame cannot be prepared

## Outcome and accounting

On the supported l1_2→l1_1 journey, scheduled Approach to the selected
authored exit must produce a coherent destination the player can continue
from. If first destination compose fails, retain the presented source
endpoint and offer the same Approach again without rewalking.
Baseline/review baseline 2137; first 2138; review by 2140 before 2141; N3.
Cycle 0/10; failed, research-only and interrupted starts count.

## Acceptance

1. Hold the calculated Tk session and use the authored `tg_exit_L1_1.scr`
   row/mask point/entry, positive-step Approach, final presented source
   chunk and real `walk_exit_select`. Join the installed l1_1 scene, Player
   and entry to the first destination `compose`. Fail that call once, not
   initial/movement compose or a planning/source-loader call. Before
   editing product, distinguish a destination model behind stale source
   controls, premature `exit_handoff` or escaped callback from a clean
   refusal. If the defect does not reproduce, do not add a speculative fix.
2. If reproduced, restore the callable before raising. Refuse visibly at
   the actual source endpoint with its Player/level, same selected exit,
   coherent source image/markers/controls and earned progress intact; no
   pending route callback or successful handoff for the refusal. Use the
   same selected Approach in the same panel with no intervening move,
   direct exit, Load or Restart. Require one published handoff, a coherent
   l1_1 entry/render and actual offered guardian 2237/2238 play.
3. Preserve the unfaulted positive-step scheduled handoff on the changed
   path. Compare the earned owner, Kotar/MainQuest, ordered road requests
   and diary/rows across the refusal and destination; distinguish the
   guardian's authored effect from any duplicated source reward. No native
   claim and no assertion of general render atomicity.

## Dependent work

1. Reuse C279's held exit/guardian route and earned Kotar progression.
   Bind `journey_motion_tick` → `journey_finish_exit` → `walk_exit_select` /
   `walk_travel` → `prepare_journey_panel`. Observe the exact destination
   mutation and visible split, if reached, using the actual selected-exit
   Approach rather than calling the finish helper directly.
2. Change only the reached scheduled handoff boundary. Keep the existing
   authored edge, exact entry, motion rules and normal direct exit path.
   Reuse the existing same-Approach zero-step finish if reached; no new
   route, destination fixture, retry button or generalized transaction.
3. Verify ordinary fault/retry and no-fault scheduled continuation with
   compact retained observations in the same milestone where practical.
   Reuse C279/C294 as controls; do not rerun their proof suites.

## Boundaries and review

Review at N3, or earlier only for achieved outcome, material scope/route
invalidation, necessary protected-file change or repeated equivalent
failures without a useful in-plan alternative. Keep immediate safety stops.
Only the operator may clear STOP. Mode/owner/roles and protected roots
unchanged. If desktop gates refuse, leave the desktop untouched; source
review is not consumer acceptance. No native trigger, landing, occupancy,
physical input, captured admission, timer/planner rewrite, checkpoint
scope, or earlier-cycle promotion. PORT_ONLY; project_complete:false.
No user-only prerequisite; UA-C023-ATTACH optional, UA-OMO-VERSION fulfilled.
Latest review: `reviews/review-RE-C294-r2-close.md`.
