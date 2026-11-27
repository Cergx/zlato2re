<!-- re-plan {"cycle_id":"RE-C368","revision":1,"status":"active","type":"Walk the earned palace-origin cave return through both live exits to the Commander","global_milestone":"G4","baseline_iteration":2281,"review_baseline":2281,"N":3,"latest_review":"reviews/review-RE-C367.md"} -->
# RE-C368 r1 — Walk from the palace-origin cave to the capital Commander

## Outcome and accounting

Leave the earned palace-origin `l21_2` visit on foot, walk the road
`l10_5` to its live capital exit, and play the Commander in `l10_1`.
The existing return uses a supplied mask point on the road. The generic
`exit-go` path gates on the stored source cell, not an active mask read.
The new outcome is a continuous walking return without either supplied
exit point or a direct travel command between cave arrival and Commander.

Cycle/review baseline 2281; N3. First 2282, review by 2284 before 2285.
Default verifies and activates the C367 close, acknowledges its reporter,
aligns STATE and passes live STOP/owner/workflow gates before
`python tools/re_workflow.py begin --iteration 2282`.

## Dependent route

1. Reuse the C367 paid2/P251 producer in `tests/test_palace_walk.py` and
   its live palace exit. Continue from the actual `L21_2_e_L10_2_1`
   arrival. Reuse C353's existing `exit-go tg_exit_L10_5.scr` on the
   cave-to-road leg; its retained path and Commander reply are controls,
   not substitutions for the uninterrupted ordinary run. From the
   resulting road walker bind the exact packaged `tg_exit_L10_1.scr` row,
   active domain, stored-cell baseline and clear `L10_1_e_L10_5` entry
   (14,142). C332/C336 and C353's `exit-select` are positive edge controls,
   not proof that the road walker reaches an active lattice point.
2. If the joined route supports it, reuse the existing bounded
   active-anchor planner, arrival read and staged handoff for just the
   road-to-capital edge. Do not modify admission, footprint, collision
   or search limits to make the point reachable. If the stored cell is
   already active it still needs a live `hit` before committing travel.
   At a reached inactive or unreadable arrival, verify ordinary
   refusal/no handoff at the real stopped position; restore the real
   read and retry the identical road command without walking again.
3. Drive the ordinary `--walk` line consumer from the paid2/P251
   producer through both return `exit-go` commands and from the staged
   capital landing to the Commander. Use focused edge and caller checks.
   Merging diagnosis, implementation and consumer acceptance in one
   start is fine when all prerequisites are satisfied.

## Observable acceptance

- On each return leg actual player movement reaches a live active
  mask pixel checked at the same XY, with one handoff each. Cave lands
  at `L10_5_e_L21_2`; road lands at `L10_1_e_L10_5` `(14,142)`
  and clear Player `(174,1282)`. No `exit-select`, direct `travel`,
  staged cave checkpoint, coordinate setup or injected progress on the
  return leg.
- The road's reached arrival refusal names the retained XY and has no
  handoff output or level/entry/page/progress change beyond the preceding
  walk. Sample the same receiver immediately; restore the read and retry
  from that receiver with zero extra steps and one handoff. Distinguish
  an early planning error from an arrival refusal.
- In capital, reach the offered Commander 7649/7651 and consume 7651.
  Compare against the earned pre-return state: only authored Colonel
  2→1 changes; P551 and `L06=41`, owner `532×1 + 812×995`, P543 MON5,
  the exact ordered P251 request pair and paid2 bytes remain unchanged.

## Boundaries and review

Calculated PORT_ONLY terminal action. No native/captured parity, desktop
input, new checkpoint/schema, generalized exit-policy change, journal
install, commerce or Vega. Keep C367, C353 and C348 closure limits as
historical facts. Optimization unmeasured; no broad suite or benchmark.
No new user prerequisite; live STOP, ownership and protected-root rules
apply. If bounded planning/read fails without an in-plan alternative,
record the first missing join and retain the explicit point-selected
return rather than proving a route by staging the destination.
Review at N or earlier under normal workflow rules.

Latest review: `reviews/review-RE-C367.md`.
