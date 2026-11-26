<!-- re-plan {"cycle_id":"RE-C353","revision":1,"status":"active","type":"Ordinary walking cave exit integration","global_milestone":"G4","baseline_iteration":2241,"review_baseline":2241,"N":3,"latest_review":"reviews/review-RE-C352.md"} -->

# RE-C353 r1 — Walk to the active cave return in the ordinary terminal

## Outcome and accounting

On the exact packaged `l21_2` / `tg_exit_L10_5.scr` / `L10_5` edge,
make ordinary `exit-go` walk the controlled Player to a reachable active
mask pixel, revalidate that same live point, and hand off once to
`L10_5_e_L21_2`. Continue through the authored return and an offered
Commander action with the earned owner and progress. This is an explicit
calculated command, not automatic native trigger activation.

Cycle/review baseline 2241, interval 0/3, cycle 0/10. First 2242;
checkpoint by 2244/before 2245. Check live gates and record
`python tools/re_workflow.py begin --iteration 2242` before substantive
work (and the corresponding begin for each later start). No C352
accounting carries into this distinct cycle; all three C352 starts are archived.

## Necessary reuse and dependent work

1. Use the existing paid2 `--walk --resume-checkpoint` input (pin in
   `evidence/product-iteration-2238.json`), live l10_1→l10_5→l21_2
   exits, and three legal steps east from the road-side cave arrival
   `(1146,3046)` to reproduce `(1182,3046)` through ordinary commands.
   Use `evidence/product-iteration-2214.json` and the C336 reachability
   witness (`evidence/product-iteration-2217.json`, endpoint `(1122,3130)`
   versus representative `(1125,3128)`) to scope acquisition. C335's
   schema21 is the recorded reachability source, not a new terminal
   reader requirement. Inspect the actual cave `exit-go` result as the
   changed-surface baseline; do not claim a historical command failure.
2. Bind the exact live edge, mask, legal footprint and destination
   entry. Make the existing `walk_exit_plan`/`walk_exit_go` use an
   active-only ranked endpoint on that edge, one bounded cardinal
   traversal, real steps, arrival membership and existing staged
   `walk_travel`. Reuse `travel.native_trigger_domain` / `native_trigger_point`,
   `_walk_plan_candidates` and the existing cave rule in `journey_exit_plan`;
   keep shared mask/candidate rules headless, with no second walker,
   planner, command, or Tk import in CLI. Keep cap, no route, source
   read refusal and wrong edge distinct; do not select the
   representative point as a fallback. No change to unrelated
   `exit-go`, explicit `exit-select`, Tk motion, or checkpoints. If
   sharing moves the existing Tk rule, verify that affected consumer
   under live desktop gates; no old C336/C351 driver reuse.
3. Use one ordinary held CLI scenario, with observation at the
   real command/preparation boundary and the affected narrow check.
   Use emitted exit rows and offered reply mapping, not private
   scene installers or manufactured progress. Finish implementation
   and consumer smoke in the same milestone when supported; N is
   not a quota.

## Observable acceptance

- From the reached cave state, `exit-go tg_exit_L10_5.scr` executes
  positive legal cardinal steps, reports the actual Player endpoint
  as a mask hit (not the row's representative point), and installs
  `L10_5_e_L21_2` once at `(510,436)`. The ordinary onward exit reaches
  `L10_1_e_L10_5`; use the actual restored paid-state Commander offer,
  preserving the live Hero and P543 rows, P551 and requests except
  for the authored consequence of the chosen Commander reply.
- Reach one arrival mask read fault after the executed steps. No
  destination or dialogue is published; the real stopped cave XY,
  owner, ledger and progress remain, and the refusal must not claim
  the command's starting XY was unchanged. Restore the reader and
  repeat the identical command in the same child, from the reached
  endpoint, with no repeated steps and one successful handoff. One
  genuinely non-hit or wrong-current-edge contrast refuses without
  synthesizing a position, changing ownership, or handing off.
- Existing unrelated stored-cell behaviour/refusals and remote
  `exit-select` retain their own semantics. Keep the source
  checkpoint bytes and protected inputs unchanged. No native
  occupancy, cursor, timing, trigger or landing parity claim.

## Gates and exclusions

No new area/edge, schema, general trigger semantics, Vega/Konal, P55
commerce, or earlier-cycle acceptance promotion. PORT_ONLY.
Prefer foreground-free CLI; any affected desktop check requires
live operator-away/idle/foreground/ownership gates before effects.
Runtime only in `runtime/disposable/work`, immutable authoritative and
legacy roots. Review at N or earlier only for achieved outcome,
material invalidation, necessary protected-file change or repeated
equivalent failure with no useful in-plan alternative. No user-only
prerequisite; `UA-C023-ATTACH` optional/deferred; `UA-OMO-VERSION` fulfilled.

Latest review: `reviews/review-RE-C352.md`. Default verifies the bridge
and `reviews/transitions/RE-C352-to-RE-C353.json`, aligns factual STATE,
activates, then verifies and acknowledges one C352 reporter before 2242.
