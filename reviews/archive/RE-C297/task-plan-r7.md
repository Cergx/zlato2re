<!-- re-plan {"cycle_id":"RE-C297","revision":7,"status":"active","type":"load during an active selected exit approach","global_milestone":"G5","baseline_iteration":2148,"review_baseline":2154,"N":1,"latest_review":"reviews/review-RE-C297-r6.md"} -->

# RE-C297 r7 — Load a checkpoint while approaching an exit

## Outcome and accounting

In the existing calculated Tk journey, replace an in-flight selected
l1_2 → l1_1 exit approach with the saved forward l1_2 position/progress
using ordinary Load journey, without manually stopping first. A refused
Load must leave the active route available to continue. Successful Load
stops that route and leaves a playable, page-free l1_2 session.

Baseline2148; review baseline2154. Six COMPLETED starts (2149–2154)
retained, cycle6/10. First/review by2155, before2156. R6 confirms
pre-pump install and removes the misplaced `C294_NORMAL` block.
The added C296 control is UI Restart/Load, not the original direct
one-read/Restart/direct returned-reader path. The fault still invokes
`act()`, which pumps on both sides; the real callback-entry/due join and
separate held-file test were not acquired. Acceptance is unchanged.

## Consumer acceptance

1. Start from an earned closed schema16 forward l1_2 file through the
   existing panel. Select the current `tg_exit_L1_1.scr` and begin actual
   scheduled Approach. Observe a positive step, XY different from the
   saved position, and a live pending exit callback; show the old Load
   control's moving-route refusal on this valid input. No invented motion,
   replacement scene, manual Stop or direct model Load as acceptance.
2. On the changed build fail one reached Load preparation edge on the
   same valid file while the exit is MOVING. Restore the exact real
   callable before raising. The refused Load preserves file bytes,
   installed frame/progress, position, exit selection, and the same live
   token and pending callback at the refusal boundary. Observe that token
   legitimately advance on its next callback, then retry Load on the
   identical path while still MOVING, with no Stop/reselection/handoff.
3. The retry installs the saved `L1_2_e_L1_3` entry, Player coordinates
   and complete owner/overrides/ordered requests/diary and rows; no open
   page. Retire the old token once, clear its pending callback, and let
   Tk pass the observed old callback deadline: no further old step or
   l1_1 handoff. Select actual `L0.P741_priest1`, consume its offered
   page5224 reply and keep earned progress. Keep stopped Load, open-page
   refusal, Restart and other checkpoint profile contracts unchanged.

## Dependent work

1. Before any launch, split the C297 arm out of
   `test_zzzzzzzzzzzz_c293_reply_preparation` into its own uniquely
   invocable Tk case. Require the file and operator gate before root,
   with an explicit skip/fail reason on refusal; a skip is not evidence.
   Inspect the actual command/method selection and source boundaries
   before acquisition. The C297 test must contain no C293/C296 route
   producer or optional fallthrough to it. In the shared case, restore
   the direct schema16 one-read and subsequent Restart from `ad1df676f^`,
   then its direct returned-document reader and `c296-returned.json`;
   preserve `C294_NORMAL`'s early return. Do not substitute two-read UI
   Load or run the shared case. Reuse prior open-page/profile evidence.
2. Load the required held C285 file through the actual panel while stopped:
   `runs/c255-acq-20261117T211611Z-17660-201400/exit-marker-shots/c285-moving-exit.journey`
   (`af8bf549abf2e796af74f029b3a0bda1253ad73c7e5359717c098d417b10cd8d`,
   `L1_2_e_L1_3`, Player3846,583). Detach and require all five progress
   keys: `current_owner`, `committed_overrides`, `quest_requests`,
   `calculated_diary`, `calculated_diary_rows`. No old-build or producer rerun.
3. Before Approach, use the scoped C291-style delegating timer observer
   for real registration ID/delay, monotonic registration bounds,
   cancellation and callback entry before the product guard. After the
   positive step, finish the gate, then sample the MOVING token, its Tcl
   membership and index/XY, model and visible exit choices, inspect/RGBA
   and file bytes. Invoke the actual Load button directly with the reached
   compose fault, not `act()`. Restore the callable before raising and
   compare the same pending ID/state without an intervening pump. Only
   then pump and link entry of that exact ID to a positive same-token
   advance; require the next pending ID distinct from the fault ID.
4. Gate before sampling the retry boundary. Require the same MOVING
   token and a distinct live retry ID. Invoke the actual Load button
   without a pump on the unchanged path. Require one delegated cancellation
   of that ID, immediate Tcl removal, one `loaded` stop, saved entry/XY,
   no page, and equality to the stopped five-field baseline. Pump at or
   beyond that registration's actual due upper bound; fail on entry of
   the retired ID even if no step changed, and on any additional old
   event/step or handoff. Consume the offered priest5224 reply and compare
   the five fields again. Retain both boundary pairs, file hash, timer
   registration/entry/cancel records, and post-deadline sample.
5. One gated acquisition of the new isolated case only, test-only unless
   it exposes a reached product defect. No fallback replay of the shared
   case, fixed sleep as the due-time assertion, or further patch/rerun of
   the shared proof. If this isolated attempt leaves acceptance open,
   report the exact limit for honest closure review.

## Boundaries and review

Review by2155 or early on achieved outcome, material invalidation,
necessary protected-file change or repeated equivalent failures without
a useful alternative. Local repairs stay in scope. Existing operator-away,
idle, foreground and activity gates apply. No native movement/world-save
parity, native/captured admission, broad moving-load support or promotion
of any earlier partial verdict. PORT_ONLY; project_complete:false.
No user prerequisite; UA-C023-ATTACH optional/deferred, UA-OMO-VERSION
fulfilled. Preserve STOP, owner, mode, roles and OMP driver.
Latest review: `reviews/review-RE-C297-r6.md`. After verified `revise` and
normal gates, durably begin2155 before substantive work. No activation,
REPORTS reset or closed-cycle reporter for this revision.
