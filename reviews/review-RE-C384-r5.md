# RE-C384 r5 review — revise to r6/N1; recorded completion is not present

**Decision: `revise_approach` → RE-C384 r6/G5/N1.** Keep cycle RE-C384 and baseline2365; review baseline2372. Preserve all seven canonical partial starts/reports2366–2372 (cycle7/10; r5 interval1/1). Start2373 is the only new start, with review by2373. The cycle remains open; no reporter, closure, reset or cycle rename. `acceptance_met:false`; G5 and `project_complete:false`.

## Actual behavior and limits

- Schema26 codec, ordinary paid2 Save, fresh/held happy-path restore, passive Commander no-regrant reopen and held expected-branch binding remain accepted PORT_ONLY behavior. Ordinary wrong-branch refusal/retry is separately retained; altered-owner, reordered-request and wrong-origin refusals are retained in the three-mutant child.
- The r5 finish body, report and `evidence/product-iteration-2372.json` say all four refusal pairs and complete restored-state assertions landed. The tracked source and retained artifacts do not support that wording.
- `tests/test_post_8390_checkpoint.py` has SHA `a149edc9ce3af31ce7eeffce1a80ab7114e20c32c948367d025084d8a3d6d9ff`, exactly the manifest's `product_test_source_sha256`. It still contains the r4 three-mutant test at `:289-423`; no r5 matrix is present.
- The2372 manifest has four `load` commands: three mutants and the valid retry. Its stdout has exactly three named post-8390 refusal diagnostics. There is no wrong-branch mutant or wrong-branch refusal in this child. Nine snapshots are consistent with three pairs plus walk/restore, not four pairs.
- The test creates only `altered_owner`, `reordered_requests` and `wrong_origin` at `:309-322`; it asserts only three pairs at `:401-405`. The separate wrong-branch test at `:220-285` still uses a five-field restored projection.
- The restored comparison at `:406-413` projects eleven fields, one of which (`entry_point`) is not an emitted top-level inspect key. It omits `identity`, `checkpoint_identity`, `resumed`, `replies`, `last_reply`, `published`, `closed_kind`, `delivery` and `retired_header`. The retained baseline has `retired_header="0f0000000000000000000000"` while the restored row has `null`; the current test does not assert the closed-load expectation.
- The manifest has before/after valid and three-mutant digests, PID/argv/streams and resource pins. Its sole product/test source hash is the test file; it omits the required `replay/placed_checkpoint.py` and `replay/placed_terminal.py` hashes.
- The recorded five-test result is 48.528s. This review did not rerun tests, builds, game, debugger, input or capture. The assignment's validator result does not establish behavioral assertion coverage. No graphical/native parity, open-page/generalized save, new route, quest install, commerce or optimization was added. Optimization is UNMEASURED.

## Why r5 does not meet its declared acceptance

The intended r5 source edit is absent while its completion artifacts and canonical report assert it. The retained child proves the already-accepted three-mutant subset, not the declared four-mutant ordinary matrix. Reduced projections and omitted source hashes remain. This is a proof/source consistency failure, not evidence that the accepted codec or ordinary-load behavior regressed.

Preserve the canonical2372 report, evidence and finish body verbatim. `reviews/review-RE-C384-r5.md` narrows their completion claim; do not rewrite evidence or manufacture a passing artifact.

## Executable r6 outcome

1. Replace the r4 three-mutant matrix test in `tests/test_post_8390_checkpoint.py`; do not stack another partial matrix beside it. Generate wrong-branch, altered-owner, reordered-request and wrong-origin documents from the pinned valid7634 document under `runs/iteration2373-c384/`.
2. In one ordinary paid2 child, issue `inspect → load mutant → inspect` for each of the four mutants, then `walk 1 0 → inspect → load valid → inspect`. Retain exactly ten complete snapshots: four pre/post pairs, changed walker and restored walker. Assert every pair and all eight pre/refusal rows are exactly equal; retain all four named diagnostics.
3. Read the valid document and all four mutants before launch and afterward. Retain matching before/after digests for all five files. Retain before/after hashes for the test, `replay/placed_checkpoint.py` and `replay/placed_terminal.py`, plus paid2/P251/Commander pins.
4. Build an explicit expected restored row from the valid document and closed-load contract. Assert exact emitted-key-set equality and full-row equality across identity/checkpoint identity, target `[14,142]`, branch/last_reply7634, resumed, walker/origin/step, page/replies, committed map, owner, requests, script owners, party/result, Diary, publication/closed kind, delivery and retired header. Separately assert the document origin and named walker shift `(2454,1186)→(2466,1186)→(2454,1186)`. No five-/eleven-/twelve-field substitute.
5. Retain actual PID, argv, exact commands, stdout/stderr paths and hashes, all source/document hashes and all ten snapshots in one manifest. Change product code only if the proof reaches a concrete producer/consumer defect; otherwise this is harness/evidence completion. Rerun only `tests/test_post_8390_checkpoint.py` once after the final edit and reconcile source, stdout, manifest and evidence before claiming completion.

Acceptance remains ordinary-terminal PORT_ONLY. No production Tk/graphical writer, OS input, screenshot/visual proof, native/game/debugger launch, new route planner, generic checkpoint framework, open-page/generalized save, P55/C362/Vega reopening, installed quest/Diary, commerce or optimization. User assistance is not required.

R6 is the final authorized repair of this proof tail. If its declared acceptance is still incomplete, the next review must close RE-C384 honestly as PARTIAL rather than create another same-tail revision. The three unused ceiling starts do not transfer to a renamed cycle.

## Default handoff

Archive r5 plan/reports verbatim before replacement; preserve all seven starts/reports and outcomes. Verify `reviews/transitions/RE-C384-r5-to-r6.json`, align factual STATE/NEXT without rewriting owner edits, then apply `revise` (not closed-cycle `activate`). Do not dispatch a reporter. Sole NEXT after verified revision: **RE-C384 r6/G5/N1 — next2373, review by2373: land and prove the four-refusal ordinary matrix with ten full snapshots, complete document-derived restore equality and all source/document hashes (PORT_ONLY).**
