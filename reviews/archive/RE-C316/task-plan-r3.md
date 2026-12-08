<!-- re-plan {"cycle_id":"RE-C316","revision":3,"status":"active","type":"Calculated Journey ground-retarget initial timer recovery","global_milestone":"G2","baseline_iteration":2185,"review_baseline":2187,"N":2,"latest_review":"reviews/review-RE-C316-r2.md"} -->

# RE-C316 r3 — Commit the ground replacement only after its timer registers

## Outcome and accounting

In one ordinary calculated panel, a second ground click B that cannot register
its first timer must leave A's visible goal and scheduled route intact; the
same B click remains usable. R2 restored A's cached photo without recovery
compose, but `journey_publish_motion` still installs B's receiver, image and
panel controls before `after` and uses another live label write to restore A.
Move commit after successful registration, not a stronger rollback. This is
the original C316 outcome, not C309 re-arm, C303 exit publication, C315 Take
recovery or a new motion framework.

Cycle baseline 2185; review baseline 2187; N2, first 2188, review by 2189
before 2190. Both completed starts/reports, 2186 and 2187, are retained
(cycle 2/10); all failed/interrupted starts count.
Early review only when achieved,
materially invalidated, protected writes become necessary, or equivalent
failures leave no useful in-plan alternative. N is not a quota.

## Intended consumer acceptance

1. Keep `acba1139…` as the matched pre-r1 A/B split. On the held `l1_2`
   schema16 Priest route, use exposed, footprint-valid ground points A/B
   outside actor/exit hits, with A advanced and live. Use one matched
   old-build control with an observer at B's initial registration to show B
   already installed there. On r1, arm a one-shot failure of its reached
   recovery preparation only after the registration refuses; retain the
   ordered fault hits and resulting A receiver/B image split. Do not count
   the fixed build's zero compose calls as a reached r1 fault.
2. Under the same restored-before-raise B registration refusal, observe the
   active receiver and installed Tk photo *inside* the reached registration
   hook and before the handler returns to an event pump. Assert no B
   publication at either boundary and no recovery compose or photo swap.
   Compare the installed photo and full RGBA hash, fixed A/B pixel patches,
   motion token, scene/Player, XY/index, both goal projections and live Tcl
   registration identity/info. One named refusal, no candidate timer or
   escaped callback; A subsequently advances on its own registration. If B
   is armed before candidate photo construction, separately fail the
   reached construction and show before pumping that only B's new
   registration is gone, A is unchanged, and no candidate callback moves
   either route.
3. Retry the identical B click in the same panel without Stop, Restart or
   Load. Sample A's live Tcl registration after the final gating pump; invoke
   B and check A's retirement before pumping. B starts from presented A XY,
   replaces the marker and reaches exact cell `[319,64]` / `[3834,583]` in
   one route with contiguous steps. Retain a token-bound callback/step trace
   through the former due bound derived from A's actual registration and
   delay, with live timer execution as the positive control, not guessed
   sleep. From B use the ordinary Priest marker and offered 5224→568;
   retain checked owner, overrides, ordered requests, diary/rows and
   bracelet 1019×1. Keep zero-step, actor/exit scheduling and travel semantics.

## Dependent work and boundaries

Reuse the existing ground planner, held route and C291 registration/entry
observation. Make one narrow positive-step ground change and prove it in
the same consumer scenario. Keep A's token, label image and goals installed
at the registration call. Prefer detached preparation without publication
if it fits the existing renderer, or arm B before touching A and cancel B
on reached preparation refusal. If any code between arm and commit can pump
Tk, the staged callback must never act on A or run B before commit; do not
rely on `journey_motion_tick` looking up whichever token is current. Retire
A only at successful B commit. No generalized rollback, planner rewrite,
new native movement claim, C315 proof replay, full suite or protected writes.

PORT_ONLY. For real Tk, check owner/STOP/control and operator idle before root
creation/focus. Immediately after focus and before each delivery/capture,
verify exact Win32 foreground window/PID and unchanged last-input tick;
fail closed on mismatch/new input. Use the existing input-gate primitives,
without the unconditional focus in `_choose_exit`/`_choose_actor` or a shared
harness rewrite. Gated generated Tk is not physical input. When attended,
restrict work to background-safe source/contract checks; a skip is not
consumer acceptance.

No user prerequisite. UA-C023-ATTACH optional/deferred; UA-OMO-VERSION
fulfilled. Default independently verifies specialist
execution and the ready revision, aligns factual STATE and applies
`verify-revision`/`revise` before durable begin 2188. No activation,
report reset or reporter. STOP/mode/owner/roles/LOOP unchanged.
