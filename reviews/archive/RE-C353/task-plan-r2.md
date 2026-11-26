<!-- re-plan {"cycle_id":"RE-C353","revision":2,"status":"active","type":"Ordinary walking cave exit integration","global_milestone":"G4","baseline_iteration":2241,"review_baseline":2242,"N":2,"latest_review":"reviews/review-RE-C353-r1.md"} -->

# RE-C353 r2 — Finish the ordinary walking cave-return command

## Outcome and accounting

On the exact packaged `l21_2` / `tg_exit_L10_5.scr` / `L10_5` edge,
make ordinary `exit-go` walk the controlled Player to a reachable active
mask pixel, revalidate that same live point, and hand off once to
`L10_5_e_L21_2`. Continue through the authored return and an offered
Commander action with the earned owner and progress. This is an explicit
calculated command, not automatic native trigger activation.

Cycle baseline 2241, review baseline 2242; iteration 2242 remains
completed and counted (cycle 1/10, new interval 0/2). Start 2243;
review by 2244/before 2245, the original deadline. Check live gates and
record `python tools/re_workflow.py begin --iteration 2243` before
substantive work. No cycle rename, report reset or new reporter.

## Necessary reuse and dependent work

1. Reuse the retained schema23 writer document from C349 (`c353-cli.json`
   pins the SHA-256); its request-bearing Player starts at `(3906,2914)`.
   Reuse the existing ordinary startup/line consumer. On the exact cave
   command, exercise one reached destination scene read refusal after a
   positive walk: inject at `travel.load_destination_scene` or its exact
   destination reader before scene install, not at `walk_exit_go` or
   `walk_travel`. Capture the actual refusal and stopped source state.
   The r1 source suggests the current generic `state unchanged` suffix
   is false here; the retained r1 artifacts did not execute this fault.
2. Correct the exact edge's post-walk refusal reporting using the
   current `PlacedSessionWalkedRefused` behavior, actual endpoint and
   committed steps. Preserve the source stop; do not roll back legal
   walking or publish a destination on a refused preparation. Keep
   planning/no-progress, staged preparation and successful handoff
   distinct. Reuse `walk_exit_plan`, the shared headless mask rule and
   staged `walk_travel`. No second walker, command, schema or Tk change.
3. In the ordinary request-bearing line consumer, exercise each fault
   at its actual late production boundary (arrival mask lookup and
   downstream destination preparation) and retry each identical
   command immediately in the same child. Use independent held runs
   from the same input so each fault is reached after positive steps.
   Use emitted exit rows and reply mapping. Keep the successful
   paid2 road-side route and r1 Tk check as existing support; use only
   narrow checks for the changed terminal behavior. Finish in 2243 if
   supported; 2244 is for useful dependent work, not a quota.

## Observable acceptance

- Retain the r1 paid2 road-side positive result: `(1182,3046)` → 12
  legal cardinal steps → live `(1122,3130)` `mask=hit`, different from
  representative `(1125,3128)`, then one `L10_5_e_L21_2` handoff to
  `(510,436)`. An ordinary schema23 retry/return must also reach
  `L10_1_e_L10_5` and Commander 7649 / offered 7651 with the Hero and
  P543 rows, P551 and the ordered P251 requests retained, changing
  only the authored `L12` consequence.
- For each one-shot read fault, observe the real prompt/refusal after
  a positive walk to `(1122,3130)`, no destination or dialogue
  publication, and preservation of cave entry/scene, actual stopped
  Player, owner, ledger, committed, requests and source document.
  No false `state unchanged` claim. Restore the reader and repeat the
  identical command from the reached point in the same child: zero
  steps and one handoff. Add one genuine wrong-current-edge refusal
  or real mask non-hit, not an injected status dictionary, with no
  fabricated position, ownership change or handoff.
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

Latest review: `reviews/review-RE-C353-r1.md`. Default verifies the bridge
and `reviews/transitions/RE-C353-r1-to-r2.json`, aligns factual STATE/NEXT,
then applies `revise`. No `activate` or reporter; r1 archives are immutable.
