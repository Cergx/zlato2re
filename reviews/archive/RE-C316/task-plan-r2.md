<!-- re-plan {"cycle_id":"RE-C316","revision":2,"status":"active","type":"Calculated Journey ground-retarget initial timer recovery","global_milestone":"G2","baseline_iteration":2185,"review_baseline":2186,"N":2,"latest_review":"reviews/review-RE-C316-r1.md"} -->

# RE-C316 r2 — Keep the installed ground marker when replacement cannot arm

## Outcome and accounting

In one ordinary calculated panel, a second ground click B that cannot register
its first timer must leave A's visible goal and scheduled route intact; the
same B click remains usable. Iteration 2186 fixed the single-fault symptom by
restoring both goals and redrawing A. It still publishes B before registering
the timer; a failure of the recovery redraw can leave B painted while A
continues. Change the publication order so the scheduling refusal does not
need a redraw. This is the original C316 outcome, not C309 re-arm, C303 exit
selector, C315 Take recovery, or a new motion framework.

Cycle baseline 2185; review baseline 2186; N2, first 2187, review by 2188
before 2189. The completed 2186 start/report is preserved (cycle 1/10);
all failed/interrupted starts count. Early review only when achieved,
materially invalidated, protected writes become necessary, or equivalent
failures leave no useful in-plan alternative. N is not a quota.

## Intended consumer acceptance

1. Reuse the matched pre-fix prefix `acba1139…` for the original visible
   A/B split. On the held `l1_2` schema16 Priest route, use exposed,
   footprint-valid A/B label points outside actor/exit hits, with A advanced
   and live. Target a restored-before-raise refusal of B's initial Tcl
   registration, never A re-arm. On the r1 repair, make its reached recovery
   preparation fail once before the photo is installed; observe its A
   receiver/B image split and prove both fault sites fired in order.
2. Under the same initial registration refusal on the new build, neither
   publish B nor invoke a recovery prepare to repaint A. Before any event
   pump retain and compare installed photo/full RGBA hash, A and B patches
   at fixed positions, A token/scene/Player, XY/index, both ground-goal
   projections, and live Tcl registration identity/info. Observe one named
   refusal, no candidate timer and no escaped callback; A's own callback
   advances normally. If B registers before photo preparation, separately
   force B's reached candidate photo construction to refuse and show before
   pumping that only B's registration is gone, A is unchanged, and neither
   route advances on a candidate callback. Keep it in the same scenario or
   a narrow contract check.
3. Retry the same B click in the same panel without Stop, Restart or Load.
   B starts from presented A XY and replaces its marker; reach B's exact
   cell and endpoint once with contiguous steps. Sample A's pending Tcl
   registration at the actual retry boundary after the last gating pump;
   check retirement before pumping. Retain a token-bound callback/step trace
   through the former due bound derived from the actual registration and
   delay, not a guessed sleep, with live timer execution as positive
   control. From B use the ordinary Priest marker and offered 5224→568,
   preserving owner, committed overrides, ordered requests, diary/rows and
   bracelet 1019×1. Keep zero-step, actor/exit scheduling and travel semantics.

## Dependent work and boundaries

Reuse the existing ground planner, held route, and C291 registration/entry
observation. First bind the r1 recovery-render counterexample; then change
only positive-step ground scheduling/publication. Prefer arming before
touching the installed receiver if the synchronous path cannot pump Tk;
cancel the candidate on preparation refusal and bind its entry to its
intended token if re-entry is possible. Alternatively prepare detached
before registration without publishing it. Retire A only on committed B.
Verify the changed boundary and playable continuation in one focused check.
No new planner, native movement claim, C315 proof replay, blanket suite or
protected-input change.

PORT_ONLY. For real Tk, check owner/STOP/control and operator idle before root
creation/focus. Immediately after focus and before each delivery/capture,
verify exact Win32 foreground window/PID and unchanged last-input tick;
fail closed on mismatch/new input. Use the existing input-gate primitives,
without the unconditional focus in `_choose_exit`/`_choose_actor` or a shared
harness rewrite. Gated generated Tk is not physical input. When attended,
restrict work to background-safe source/contract checks; a skip is not
consumer acceptance.

No user prerequisite. UA-C023-ATTACH optional/deferred; UA-OMO-VERSION
fulfilled. Default independently verifies specialist execution and the ready
revision, aligns factual STATE and applies `verify-revision`/`revise` before
durable begin 2187. No activation, report reset or reporter. STOP/mode/owner/
roles/LOOP unchanged.
