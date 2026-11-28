# RE-C384 r4 final review — revise to r5/N1 refusal-pair acceptance repair

**Decision: `revise_approach` → RE-C384 r5/G5/N1.** Keep cycle RE-C384 and baseline2365; review baseline2371. Preserve all six canonical partial starts/reports2366–2371 (cycle6/10; r4 interval1/1). Start2372 is the only new start, with review by2372. The cycle remains open; no reporter, closure, reset or cycle rename. `acceptance_met:false`; G5 and `project_complete:false`.

## Actual behavior and limits

- Schema26 codec, ordinary paid2 Save, fresh/held happy-path restore, passive Commander no-regrant reopen, held expected-branch guard and four ordinary mutation refusals remain accepted PORT_ONLY behavior.
- The retained2371 manifest has six complete rows. Mechanical comparison shows rows0–3 are fully equal; `walk 1 0` changes `(2454,1186)` to `(2466,1186)`, and valid same-branch Load restores `(2454,1186)`. Valid/mutant pre/post byte preservation and five tests OK in48.065s are recorded. No product defect was reached.
- No graphical writer/reader, native/captured parity, open-page Save, generalized save, new route, quest install, commerce or optimization was added. Optimization is UNMEASURED; test duration is a correctness run. This review ran no test, build, game, debugger, input or capture.

## Why r4 still does not meet its declared acceptance

1. `tests/test_post_8390_checkpoint.py:385-396` asserts full equality only among refusal rows1–3. It never asserts full equality between the pre-refusal row0 and row1, and its restored/baseline join uses a 12-field projection. Identity, checkpoint identity, replies, branch/last_reply, resumed/publication/delivery and retired-header fields are not asserted there. Raw rows0–3 are equal, but unasserted fields do not complete the declared regression.
2. The r4 child covers only altered-owner, reordered-request and wrong-origin. The separate2369 wrong-branch ordinary test still compares five fields at `:259-269`. R4 required all four refusals with immediate complete pre/post rows.
3. The command list has one initial `inspect`, then three `load`/`inspect` pairs without a fresh pre-load row for each refusal. The retained equality is useful, but it is not the declared per-command capture.
4. The manifest records one `valid_sha256` and pre/post mutant digests, but no post-run valid digest. Its `source_sha256` contains paid2/P251/Commander resource pins, not hashes of the product/test source files. R4 required before/after valid/mutant digests and relevant product/test source hashes.

These are bounded assertion/artifact defects, not evidence of a codec or ordinary-load defect. A graphical/subsystem extension is not justified. One final finite start can close the exact r4 contract without rebuilding accepted behavior.

## Executable r5 outcome

1. Extend the existing ordinary-child test to issue wrong-branch, altered-owner, reordered-request and wrong-origin documents in one paid2 child. Emit `inspect` immediately before and after every `load`; assert exact equality of each complete parsed pair and equality across all pre/refusal rows. Keep all four named diagnostics.
2. Capture valid and all four mutant digests before launch and again afterward. Retain explicit before/after entries for every document. Add hashes of `tests/test_post_8390_checkpoint.py`, `replay/placed_checkpoint.py` and `replay/placed_terminal.py` while preserving paid2/P251/Commander pins.
3. Keep the real `walk 1 0` mutation and valid same-branch retry. Compare the complete restored row against an explicit document-derived expected projection covering checkpoint identity, branch/last_reply, page/replies, walker/origin/step, committed map, owner, requests, script owners, party, Diary and publication/delivery/retired-header fields; do not reduce this to five or twelve fields.
4. Retain child PID/argv/exact commands/stream paths and hashes plus every complete snapshot. Change product code only if the proof reaches a concrete defect; otherwise this is harness/evidence completion. Rerun only `tests/test_post_8390_checkpoint.py` once after the final edit.

Acceptance remains ordinary-terminal PORT_ONLY. No production Tk/graphical writer, OS input, screenshot/visual proof, native/game/debugger launch, new route planner, generic checkpoint framework, open-page/generalized save, P55/C362/Vega reopening, installed quest/Diary, commerce or optimization. User assistance is not required.

## Default handoff

Archive r4 plan/reports verbatim before replacement; preserve all six starts/reports and outcomes. Verify `reviews/transitions/RE-C384-r4-to-r5.json`, align factual STATE/NEXT without rewriting owner edits, then apply `revise` (not closed-cycle `activate`). Do not dispatch a reporter. Sole NEXT after verified revision: **RE-C384 r5/G5/N1 — next2372, review by2372: assert all four ordinary refusal pairs over complete rows and retain complete valid/mutant before/after plus product/test source hashes (PORT_ONLY).**
