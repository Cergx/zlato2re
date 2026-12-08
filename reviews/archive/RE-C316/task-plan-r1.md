<!-- re-plan {"cycle_id":"RE-C316","revision":1,"status":"active","type":"Calculated Journey ground-retarget initial timer recovery","global_milestone":"G2","baseline_iteration":2185,"review_baseline":2185,"N":3,"latest_review":"reviews/review-RE-C315-r1-close.md"} -->

# RE-C316 r1 — Keep the active ground marker when a replacement click refuses

## Outcome and accounting

In one ordinary calculated panel, a second ground click that cannot register
its first timer must not paint the rejected goal while the original route
keeps moving. The same second click must remain usable. `journey_publish_motion`
currently installs a candidate ground goal in both slots, redraws, then calls
`window.after(1200, journey_motion_tick)`; the registration exception restores
`before_motion` but neither goal nor the installed image
(`replay/input_play.py:6822–6894`). This is source-inspected; reproduce the
split with actual controls before changing product. It is initial ground
retarget publication, not C309 re-arm, C303 exit selector or C315 Take recovery.

Baseline/review baseline 2185; N3, first 2186, review by 2188 before 2189.
Hard maximum 10 unique starts including failed/interrupted ones. Early review
only when achieved, materially invalidated, protected writes become necessary
or equivalent failures leave no useful in-plan alternative. N is not a quota.

## Intended consumer acceptance

1. Use one held calculated journey with checked earned progress (prefer the
   existing `l1_2` schema16 Priest fixture if its ground cells are usable).
   Deliver two real label clicks on different exposed footprint-valid cells
   A and B, off actor/exit marker hit boxes and with distinguishable painted
   patches. A must have advanced and still have a live Tcl registration when
   B is attempted. Restore-before-raise a one-shot failure of B's initial
   `after` registration, not A's re-arm. Acquire the pre-fix motion/marker
   split: same A token/ID, but B goal and B's visible marker in the source
   frame. Sample both patches at the same coordinates even when a slot is
   missing; a null goal is not a pixel comparison.
2. Under the same reached fault after the bounded change, the frame and
   rendered A marker are retained, no B marker is published, and live A
   token/scene/Player, source XY/index, both goal projections and pending
   Tcl ID agree at the immediate refusal boundary before any event pump.
   Retain raw values and no callback escape. Then let the old callback
   advance A on its own schedule. If the fix registers a candidate before
   photo preparation, verify that a reached preparation refusal leaves
   no candidate timer live and A remains usable; keep it in the same
   focused scenario or a narrow contract check. No generic rollback layer.
3. Retry that same B click in the same panel with no Stop, Restart or Load.
   B starts from the current presented A position, replaces A's marker and
   advances to its actual cell/endpoint once. Check that A's former
   registration is gone and its callback/step stream does not advance
   either route at the former due boundary; compare against its live
   registration, not a guessed due time from a post-click sleep.
   From B's endpoint use the ordinary actor marker and consume an actual
   offered reply (Priest 5224→568 on the held route), retaining the checked
   owner, committed overrides, ordered requests, diary/rows and bracelet.
   Preserve existing zero-step handling and travel semantics.

## Dependent work and boundaries

Reuse the current ground lattice/marker producer, C291 live timer observation
and the held actor continuation. First bind click geometry and the reached
pre-fix split; then stage only the affected ground scheduling/publication
boundary and exercise the same held consumer. No new planner, native movement
claim, C315 Step/pixel proof rerun, blanket test suite or protected-input change.

PORT_ONLY. For real Tk, check owner/STOP/control and operator idle before root
creation/focus. Immediately after focus and before each delivery/capture,
verify exact Win32 foreground window/PID and unchanged last-input tick;
fail closed on mismatch/new input. Use the existing input-gate primitives,
without the unconditional focus in `_choose_exit`/`_choose_actor` or a shared
harness rewrite. Gated generated Tk is not physical input. When attended,
restrict work to background-safe source/contract checks; a skip is not
consumer acceptance.

No user prerequisite. UA-C023-ATTACH optional/deferred; UA-OMO-VERSION
fulfilled. Default verifies specialist execution and the ready transition,
aligns STATE, activates C316, then dispatches and acknowledges the one C315
reporter before durable begin 2186. STOP/mode/owner/roles/LOOP unchanged.
