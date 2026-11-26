<!-- re-plan {"cycle_id":"RE-C353","revision":3,"status":"active","type":"Ordinary walking cave exit integration","global_milestone":"G4","baseline_iteration":2241,"review_baseline":2243,"N":1,"latest_review":"reviews/review-RE-C353-r2.md"} -->

# RE-C353 r3 — Observe the ordinary walking cave-exit refusals before retry

## Outcome and accounting

On the exact packaged `l21_2` / `tg_exit_L10_5.scr` / `L10_5` edge,
make ordinary `exit-go` walk the controlled Player to a reachable active
mask pixel, revalidate that same live point, and hand off once to
`L10_5_e_L21_2`. Continue through the authored return and an offered
Commander action with the earned owner and progress. This is an explicit
calculated command, not automatic native trigger activation.

Cycle baseline 2241, review baseline 2243. Both completed starts 2242
and 2243 remain counted (cycle 2/10, interval 0/1). Next and review by
2244, before 2245, the original deadline. Check live gates and record
`python tools/re_workflow.py begin --iteration 2244` before substantive
work. No cycle rename, report reset or new reporter.

## Necessary reuse and dependent work

1. Reuse the C349 schema23 input and its SHA-256 from the `paid`
   record in `runs/iteration2243-c353/c353-r2-destination.json`.
   It starts at `(3906,2914)` with paid owner, P551 and P251 requests.
   Use existing placed-terminal startup with `--walk --resume-checkpoint`
   and the actual line loop in two foreground-free held pipe children.
   Keep raw command/input, stdout/stderr, PID and ordered state observations
   under unique iteration-2244 paths. Do not rerun tests that overwrite
   retained 2242/2243 artifacts or use their summary JSON as observations.
2. Reach the arrival mask lookup and destination preparation after the
   250 executed steps in separate runs. Scope one-shot `OSError` hooks
   inside `travel.native_trigger_point` and the `l10_5` destination
   preparation (`travel.load_destination_scene` or the existing
   destination `Player` constructor). Bind each hook to the exact target,
   retain the site actually reached, and restore the original callable
   for retry. Report an injected fault as such; do not call the constructor
   control a failed disk read. No failure injection at `walk_exit_go`,
   `walk_travel` or the publication layer.
3. Inspect before the fault, at the next prompt before the identical
   retry, immediately after retry, and around the genuine wrong-edge
   and played return boundaries. Use `inspect` for presented state and a
   passive scene/Player observation if needed for receiver identity and
   checkpoint path. Compare emitted observations, not constants or
   final-only state; count publications in each action's output. Reuse
   the existing paid2 positive route and r1 Tk result, with no Tk rerun.
   Change port code only if the direct observation exposes a same-edge
   defect. At 2244, bring the exact achieved/unmet results to review.

## Observable acceptance

- Retain the r1 paid2 road-side positive result: `(1182,3046)` → 12
  legal cardinal steps → live `(1122,3130)` `mask=hit`, different from
  representative `(1125,3128)`, then one `L10_5_e_L21_2` handoff to
  `(510,436)`. An ordinary schema23 retry/return must also reach
  `L10_1_e_L10_5` and Commander 7649 / offered 7651 with the Hero and
  P543 rows, P551 and the ordered P251 requests retained, changing
  only the authored `L12` consequence.
- For each reached fault, observe the named refusal at the real stopped
  cave XY `(1122,3130)` after 250 steps, no `state unchanged` suffix, no
  destination/page and no handoff line. The post-refusal observation
  before retry must retain the source entry, scene/Player, closed page,
  Hero rows, P543 ledger, committed values, ordered requests, adopted
  path and source checkpoint bytes; only XY reflects legal walking.
  Restore the callable and reissue the identical command in that child:
  zero steps from that stop, one handoff, Player `(510,436)`. One
  genuine wrong-current-edge refusal or real non-hit preserves state
  without a handoff; bind a before/after pair rather than a substring
  anywhere in the session.
- Existing unrelated stored-cell behavior/refusals and remote
  `exit-select` retain their own semantics. Keep source checkpoint
  bytes and protected inputs unchanged. No native occupancy, cursor,
  timing, trigger or landing parity claim.

## Gates and exclusions

No new area/edge, schema, save-profile repair, general trigger semantics,
Vega/Konal, P55 commerce, or earlier-cycle acceptance promotion. PORT_ONLY.
Prefer foreground-free CLI; any affected desktop check requires
live operator-away/idle/foreground/ownership gates before effects.
Runtime only in `runtime/disposable/work`, immutable authoritative and
legacy roots. Review at N or earlier only for achieved outcome,
material invalidation, necessary protected-file change or repeated
equivalent failure with no useful in-plan alternative. No user-only
prerequisite; `UA-C023-ATTACH` optional/deferred; `UA-OMO-VERSION` fulfilled.

Latest review: `reviews/review-RE-C353-r2.md`. Default verifies the bridge
and `reviews/transitions/RE-C353-r2-to-r3.json`, aligns factual STATE/NEXT,
then applies `revise`. No `activate` or reporter; revision archives are immutable.
