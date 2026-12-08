# RE-C413 r1 review — acceptance PARTIAL; revise the same ordinary-walk cycle

**Decision: `revise_approach`.** RE-C413 remains open, PORT_ONLY. Baseline2452; r1 N=3 was reviewed early after one canonical partial start/report2453 (1/10, final interval1/3). No failed, interrupted or unfinished starts. R2 takes review baseline2453, N=2, next2454 and review by2455. No cycle close, REPORTS reset, activation or reporter.

## Actual behavior and retained proof

- `WALK_EDGE_DESTINATIONS` now includes `('l3_1', 'tg_exit_L3_3.scr', 'l3_3')`, and `walk_travel` rejects an unsupported tuple before loading or installing a destination (`replay/placed_terminal.py:90–105,3956–3988`). The recorded real child first receives a wrong-script refusal, then travels to `L3_3_e_L3_1(157,38,5)`, walks 91 ordinary steps to P333, opens page4648 twice and chooses reply4649 twice. Each close prints one `set-tribes-relation` record through the ordinary consumer (`replay/placed_terminal.py:313–328`).
- The manifest retains actual argv, PID21376, return code0, commands, complete stdout/stderr text and four product/test hashes. Those four hashes match the current files. Recorded check, not rerun: `python -m unittest tests.test_c413_ordinary_walk_p333` — 1 OK2.843s; commit `905033340` is current HEAD.
- This remains calculated PORT_ONLY behavior. No native actor admission, movement, timing, audio, RNG, captured/graphical parity or physical input was observed. Optimization UNMEASURED; no user action.

## First unmet predicate

**The exact incoming context is not fail-closed.** `walk_travel` checks only that the source/script/target tuple is supported, the destination entry is non-`None`, and its footprint is unblocked. It does not require `area_key == 'L3_1'` or validate the destination entry name/coordinates/direction against `L3_3_e_L3_1(157,38,5)` before mutation (`replay/placed_terminal.py:3965–3985`). The existing `exact_l31_l33_handoff` performs the stricter packaged-domain/entry/footprint validation but is not called here (`replay/travel.py:406–446`).

The recorded child demonstrates the area mismatch: its argv omits `--area-key`, so ordinary startup selects `RL_5`/slot1 and the walk is admitted. That source already has the close committed; the child therefore opens only page4648. It never executes the required page1283→reply10721/page544→close with `shantazhist_povtor=3.0`.

## Remaining acceptance gaps and corrections

- The test hardcodes `choose 1` and the manifest's structured entry/steps/page/reply/effect values. It does not derive reply ordinals from emitted pages or parse/count the per-close effect records. The stdout contains two effect records because reply4649 is executed twice; “one set-tribes-relation” is supportable only per close, not as a total-count assertion.
- The wrong-script check asserts a message substring. The retry is a different valid command, not an identical refused command, and no before/after scene/player/page/declared-state equality is retained. Static ordering supports pre-install refusal, but the artifact does not prove preservation.
- No blocked-entry or Restart check is present. R2 should state Restart's existing contract precisely: page-free return to the declared fresh walk origin, not a teleport to the L3_3 destination entry.
- The manifest has no structured dialogue state pairs, resource hashes, stream hashes or complete product hash set. Evidence2453 and the immutable finish body remain unchanged; their broader exact-context/artifact wording is narrowed by this review.

## R2 coherent outcome

Keep the earned edge and 91-step route. At the existing walk-admission boundary, require the `L3_1` source context and validate the exact packaged entry triple before mutation, reusing the existing strict handoff validator where practical. Drive the real child with `--level l3_1 --area-key L3_1 --walk`; parse emitted pages/replies instead of hardcoding action labels; execute page1283→544→close, reopen4648 and reply4649; and prove `shantazhist_povtor=3.0` plus exactly one relation record on the final close.

Retain same-receiver wrong-script refusal/valid retry, wrong-area and blocked-entry pre-mutation refusals, page-free Restart at the declared fresh origin, actual movement/source identity, complete present/absent declared-state pairs and a fresh `runs/iteration2454-c413/manifest.json`. Run only focused terminal, movement and directly affected dialogue checks. No new pathfinder, teleport, save schema, generalized travel, native arm or source framework; native parity and C407/C411/C412 proof tails stay parked.

## Default handoff

Independently verify the specialist bridge receipt/result and bind its run ID. Current `reviews/workflow-status.json` has `review:null`; record/verify this review before applying it. Run `python tools/re_workflow.py verify-revision --receipt reviews/transitions/RE-C413-r1-to-r2.json`, align factual STATE/NEXT without rewriting owner files, then `revise`. Do not run `verify-transition`/`activate`; do not dispatch a reporter. Keep `Iteration:2453`, mode/STOP/owner/roles, searchable STATE and the immutable finish body. Preserve start/report2453 and all C413 accounting.

Sole Current NEXT after revision: **RE-C413 r2/G2/N2 (1/10; next2454, review by2455): enforce exact L3_1 source/entry admission, then play the emitted P333 page1283→544→close/reopen4648/reply4649 lifecycle through the real ordinary walk child with non-vacuous refusal/state/artifact joins. PORT_ONLY.**
