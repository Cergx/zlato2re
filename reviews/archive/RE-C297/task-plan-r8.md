<!-- re-plan {"cycle_id":"RE-C297","revision":8,"status":"active","type":"load during an active selected exit approach","global_milestone":"G5","baseline_iteration":2148,"review_baseline":2155,"N":1,"latest_review":"reviews/review-RE-C297-r7.md"} -->

# RE-C297 r8 — Load a checkpoint while approaching an exit

## Outcome and accounting

In the existing calculated Tk journey, replace an in-flight selected
l1_2 → l1_1 exit approach with the saved forward l1_2 position/progress
using ordinary Load journey, without manually stopping first. A refused
Load must leave the active route available to continue. Successful Load
stops that route and leaves a playable, page-free l1_2 session.

Baseline2148; review baseline2155. Seven COMPLETED starts (2149–2155)
retained, cycle7/10. First/review by2156, before2157. R7 captured
post-install Player3846,583 inside the fault and restored the moving
receiver at3954,847. Retry Tcl removal before the pump is supported.
The fault still brackets `act()` across pumps; the real callback entry
and due-time joins are missing. R7 adds a direct schema16 one-read
control but bypasses the original C296 sequence. No isolated run yet.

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

1. **Pre-launch gate.** Extract the C297 arm to
   `TestTkJourneyPanel.test_c297_load_during_selected_exit` in
   `tests/test_tk_journey_panel.py`. Gate on the file and operator before
   Tk root creation, with explicit refusal/skip. In the shared C293/C296
   case, remove the C297 arm and restore `ad1df676f^`'s direct schema16
   one-read → Restart → direct returned-document reader and
   `c296-returned.json`; preserve `C294_NORMAL`'s early return.
   Before any desktop run, retain source/diff anchors for both paths
   and the planned argv `python tests/test_tk_journey_panel.py TestTkJourneyPanel.test_c297_load_during_selected_exit`.
   Confirm the isolated case cannot enter a C293/C296 producer or the
   shared fallback. If preflight fails, fix it before launching or
   report the exact limit. Do not execute the shared case.
2. In the isolated case, load the held C285 file through the actual
   stopped panel:
   `runs/c255-acq-20261117T211611Z-17660-201400/exit-marker-shots/c285-moving-exit.journey`
   (`af8bf549abf2e796af74f029b3a0bda1253ad73c7e5359717c098d417b10cd8d`,
   `L1_2_e_L1_3`, Player3846,583). Require and detach all five fields:
   `current_owner`, `committed_overrides`, `quest_requests`,
   `calculated_diary`, `calculated_diary_rows`. Reuse the prior old-build
   and open-page/profile results, not their producer runs.
3. Reuse the C291 scoped delegating Tk `after`/`after_cancel` pattern
   before Approach. Key observations by real returned Tcl ID; record
   delay and monotonic times bracketing registration, cancellation and
   callback entry before the product guard, with token identity and
   before/after index. After a positive step, finish gating/pumping,
   then sample the MOVING token, live Tcl ID/index/XY, model and visible
   exit choices, inspect/RGBA and file bytes. Invoke the actual Load
   button directly with the one-shot reached compose fault, not `act()`.
   Restore the callable before raising; compare immediate refusal with
   no intervening pump. Then pump and join one entry of that exact ID
   to positive same-token progress and a distinct pending retry ID.
4. Finish retry gating before sampling; require the same MOVING token
   and the distinct live ID. Invoke the same actual Load button on the
   unchanged path with no pump. Require one delegated cancel of that ID,
   immediate Tcl removal, one `loaded` stop, saved entry/XY, no page and
   equality to stopped-load progress. Pump at or beyond the retry
   registration's upper time bound + recorded delay. Fail on a callback
   entry even if the STOPPED guard produces no step; compare the stopped
   index and event stream and assert no handoff. Consume the actual
   priest5224 offer and compare all five fields again. Retain the
   fault/retry boundary pairs, bytes hash, timer records and post-due
   sample. Restore wrapped Tk callables on exit.
5. One operator-gated acquisition of the isolated case only, test-only
   unless it exposes a reached product defect. No shared fallback,
   second desktop attempt or fixed sleep substituted for the due check.
   Return the retained observations, or the exact reason they could not
   be obtained. A skip is not an acceptance result.

## Boundaries and review

Review by2156 or early on achieved outcome, material invalidation,
necessary protected-file change or repeated equivalent failures without
a useful alternative. Local repairs stay in scope. Existing operator-away,
idle, foreground and activity gates apply. No native movement/world-save
parity, native/captured admission, broad moving-load support or promotion
of any earlier partial verdict. PORT_ONLY; project_complete:false.
At the next review close on the original criteria: completed if met,
otherwise partial. Do not allocate another shared-proof iteration.
No user prerequisite; UA-C023-ATTACH optional/deferred, UA-OMO-VERSION
fulfilled. Preserve STOP, owner, mode, roles and OMP driver.
Latest review: `reviews/review-RE-C297-r7.md`. After verified `revise` and
normal gates, durably begin2156 before substantive work. No activation,
REPORTS reset or closed-cycle reporter for this revision.
