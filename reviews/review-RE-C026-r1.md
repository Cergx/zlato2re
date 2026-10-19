# RE-C026 r1 review after Iteration1007

## Verdict — keep the same outcome open, r2, total N=5

The north/east indirect detour is genuinely integrated. Do **not** close RE-C026
as fully accepted: r1 step4 explicitly requires follow plus a subsequent command
after camera movement. Neither successful1007 Tk run exercises that condition.
This is one bounded acceptance gap, not a missing native producer or a reason to
repeat the native capture. Revise the same cycle to r2 with **total N=5,4 consumed,
one remaining**; baseline/review baseline stays1003. No successor cycle, REPORTS
reset, closed-cycle activation or reporter. The superseded revision is archived,
not the cycle closed. Review itself starts no RE iteration.

## Actual delivered behavior and independent checks

- `plan_bounded` calculates rather than looks up the route. It retains the ordered
  planner, two bounded north/west and north/east compressed-route slices, and
  southward/out-of-slice rejection. The conservative-ray path still explicitly
  rejects unrecovered directions; this is not unrestricted pathfinding.
- The occupancy loader selects a structurally checked capture by id. Its input
  is raw-derived occupancy, not the stored native route or arrival. The default
  stays `movement759-distinct-detour-command`;1007's explicit admission is
  `iteration1006-northeast-detour-command`. Its controlled start remains the
  existing measured (73,81), not arbitrary saved-world admission.
- The1006 native observation supplies an independent command-time world frame,
  route buffer and settled cell/float/heading.1007's actual Tk Label event drives
  the real command, tick and renderer consumers, calculates
  `[[74,78],[75,77],[76,77],[76,77]]`, settles at (76,77), and accepts/settles a
  second neighbour command. Both scale1/2 results have `clean_exit:true` and no
  recorded errors. The reject/restore ablation observes the newly enabled route.
- Reviewed `viewer_verify.py`, both `viewer-result.json` files and both
  `04-arrival.png` surfaces. They show terrain, HUD preview, route-domain overlay,
  controls and explicit captured/PORT_ONLY limitations. No blank/menu substitution.
  No similarity percentage or colour count is needed to establish this result.
- No native game/DXWnd process ran in1007. Native support comes from1006 and the
  retained older directional slice, not from the Tk screenshot. Stationary frozen
  occupancy, one scene/frame/target family, proxy art and PORT_ONLY follow remain
  limits. Exact per-leg native velocity/turn parity is not established.

## Why acceptance is still incomplete

`viewer_verify.py` never invokes the Enable camera follow control. Its recorded
state omits the follow-enabled flag. Independently parsed **every event** in both
successful results: the set of camera origins is exactly `{(176,294)}` at each
scale. Both reviewed arrival frames show **Enable camera follow**, and the scale2
status explicitly says follow disabled. Therefore the post-route neighbour command
proves continuity with a fixed camera, **not** r1 lines86–87's world-correct command
after camera movement. C025's older follow checks do not exercise the new admitted
snapshot/detour combination. Existing producer wiring makes the missing check
reachable; no new native camera parity is needed or claimed.

The static explanation at `replay/input_play.py:606` still says southwest/axis,
and the overlay at1688 still says bounded SW. The new `GroundMovement.status()`
correctly names both slices, so the same actual surface contradicts itself.
Update those affected labels/docstring, not the separate SW-only synthetic control.
This is an affected-callsite correction, not a separate UI-polish outcome.

The original1007 report/product remain immutable historical assertions. Its
`completed` iteration outcome records a delivered integration milestone; it does
not establish that all cycle acceptance clauses were observed. Its claim that the
cycle outcome is achieved is qualified by this review and r2. The archived REPORTS
prose header still says0/4; canonical markers establish four starts and four final
reports. Do not rewrite any canonical body or failed/interrupted history.

The parent-reported full-suite NameError `_calculated_retained_kotar_repeat` in
`tests/test_cscript_dialogue_subset.py` is pre-existing/unrelated. It was not rerun
here and does not invalidate the observed detour. Do not fold that repair into this
acceptance task. Reported362-test/1344-evidence checks are parent results, not new
reviewer verification.

## Remaining coherent work and controls

Use one remaining counted start for the original acceptance, not more research:
correct the stale production labels, then fresh actual scale1/2 Tk sessions using
this admitted1006 snapshot. Enable follow through its real control; drive the NE
indirect command through its real ground bind; retain route/arrival, follow flag,
camera evolution and actual composed frames. After a nonzero camera change, issue
a supported subsequent command using the displayed/current camera and independently
expected world target, then observe arrival. A suitable existing supported direct
extension may make motion-driven camera change observable if the short detour
alone is clamped; do not choose an unsupported route just to force follow.

Reuse the verified1007 route ablation/manual baseline and old native oracle.
Require an observing current-camera/follow ablation in the added check: a frozen
or disconnected view producer must break the expected view/command assertion,
then restored production must pass. Preserve default/manual behavior and existing
blocked/occupied/out-of-domain, terrain-only and HUD/modal exclusions; exercise
the affected actual callback guards rather than infer them from a unit test.
No waypoint/position injection or replacement of the real viewer with mocks.
Stop owned Tk windows and restore all temporary instrumentation. Document the
bounded launch/coverage and report verification honestly. No full-suite repetition
is needed to prove camera acceptance; parent chooses focused relevant checks.

## Accounting, operational cost and stops

All starts remain:1004 research-only (in-flight observation/fixed staging failure),
1005 interrupted by explicit operator STOP (no runtime),1006 partial (native
settled observation),1007 completed (production/actual-viewer integration).
No unfinished iteration;4/5 consumed after revision. The abandoned staging cell,
normalization correction and stopped attempt remain in the original reports/runs.

The expensive fragmentation now has an actionable endpoint: do not re-stage native
movement, derive another fixture or scan another binary for this gap.1006→1007 did
connect source inputs to actual movement, unlike closed C023/C024. The remaining
failure is acceptance coverage, not absent source semantics. No speedup claim;
usage/time/performance benefit is unavailable/unmeasured. No optimization cycle.
At achieved full acceptance or total N5, review again; no automatic extension or
renamed successor. Immediate safety stops and the operator STOP contract remain.

Optional `UA-C023-ATTACH` stays dormant. No user assistance/authorization prerequisite
is demonstrated. C017/C020/C023/C024/P382/Ivlis/checkpoint work stays paused.

## Owner files and parent alignment

Verbatim r1 plan/reports/pre-edit global/user actions:
`reviews/archive/RE-C026/`. Revision closure:
`reviews/archive/RE-C026/revision1-closure.json` (`cycle_closed:false`). Recovery:
`reviews/transitions/RE-C026-r1-to-r2.pre-revision.json`. Ready **revision** receipt:
`reviews/transitions/RE-C026-r2-review.json`, written after hash/accounting checks.

Default must verify that receipt directly, not through closed-cycle
`verify-transition`/`activate`; preserve the C025 activation receipt and all starts.
Keep STATE high-water1007/history/lessons, record the delivered detour with the
fixed-camera acceptance qualification, align active C026 r2 baseline1003 totalN5,
4 consumed, and its sole NEXT to the bounded follow/current-camera acceptance above.
Only then resolve pending review under default ownership. No new RE in this review
invocation and no reporter until a genuine future cycle close/activation. STATE,
RESULTS_RU, workflow status, LOOP, implementation and evidence were not edited.
Parent verifies actual routing metadata; this review makes no model-route claim.
