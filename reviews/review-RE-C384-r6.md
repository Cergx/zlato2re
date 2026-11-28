# RE-C384 r6 final review — CLOSED PARTIAL; select schema26 Journey consumer

**Decision: `close_partial` → RE-C385 r1/G5/N3.** Keep C384 baseline2365 and final review baseline2373. All eight canonical starts/reports2366–2373 remain `partial` and count (final interval2373,1/1; cycle8/10). No failed, interrupted or unfinished start remains. `acceptance_met:false`; G5 and `project_complete:false`. The two unused ceiling starts do not transfer.

## Actual behavior and retained proof

- Schema26 covers closed post-8390 branches7634/7635 with Hero812×995+532×2, exact capital identity/walker/origin, committed map, ordered P251 requests, script owners and packaged pins. Ordinary paid2 Save, held/fresh happy-path restore, passive Commander no-regrant reopen and held expected-branch binding remain accepted PORT_ONLY behavior.
- The tracked r6 test now contains one four-mutant ordinary matrix. Its retained child PID2628 issued all four mutant loads plus the valid retry; stdout contains all four named refusal diagnostics. The manifest has ten complete snapshots, matching before/after digests for all five documents, PID/argv/commands/streams and test/checkpoint/terminal/paid2/P251/Commander hashes.
- Independent mechanical reading of the retained manifest confirms all eight refusal rows are exactly equal, rows4/5 are equal, the walker moves `(2454,1186)→(2466,1186)→(2454,1186)`, and restored row9 equals the retained expected row. Current test/checkpoint/terminal/paid2/document/stream bytes match every manifest hash.
- HEAD is `79be640bb848c7934ea7e756902d2078dd328ec3`. The assignment reports validator failures0 over2702 files; this review did not rerun it. The canonical stripped-text finish-body SHA is `651a2baf2235bc6fa4e5dcb61b3fdab744ebb86c93d91e368a1dcb127d677be1`; the raw file SHA is `98f91518da2e76ae61bd4cbfd5e9c6c633ca67be934c5389238df0918ef80eec` because it retains the final newline.
- Recorded focused result: five tests OK in48.925s. This review ran no test, build, game, debugger, input or capture. Optimization is UNMEASURED; test duration is a correctness run.

## Why r6 still misses its declared acceptance

1. `tests/test_post_8390_checkpoint.py:369-370` checks indices `(1,2,3,5,6,7)` against row0 and omits index4. The retained bytes happen to prove row4==row0==row5, but the tracked test does not assert the fourth pre-refusal row or its immediate pair. The plan requires every pair and all eight rows to be asserted.
2. `:371-376` builds `expected` from `rows[0]`, not from the valid document and closed-load contract as required. `set(rows[9]) == set(expected)` compares two observed shapes; a field omitted by both `inspect` and the copied expectation would pass. Full-row equality is useful, but this is not an independent document-derived expected row over a declared emitted-key set.
3. `:398-409` records one post-run `source_sha256` map. It contains the required source hashes and they match current bytes, but no pre-launch test/checkpoint/terminal hashes were retained. The plan explicitly requires before/after source hashes.
4. `evidence/product-iteration-2373.json` says `FOUR_REFUSAL_MATRIX_PROVEN`. Preserve that evidence and the canonical report/finish body verbatim; this review narrows the completion claim. The retained artifacts support the behavior, not every declared regression predicate.

This is a proof/source consistency failure, not evidence that schema26 or ordinary Load regressed. R6 was the final authorized proof-tail repair and explicitly requires honest PARTIAL closure if acceptance remains incomplete. Do not create another same-tail revision.

## Successor — RE-C385 r1/G5/N3: schema26 production Journey consumer

`replay/input_play.py` currently has no `POST_8390_PROFILE` branch. That is a concrete missing caller, not a speculative Tk expansion. Close one bounded source→caller→intended-consumer path for earned branch7634; both codec branches remain accepted without requiring two graphical acquisitions.

1. **2374 — wire the existing schema26 reader/writer into production Journey.** Add profile detection and fresh l10_1 startup at the direct viewer and Journey resume paths; route Save and held Load explicitly; cover launcher/panel/viewer CLI entry points. Reuse `walk_save_post_8390_position`, `walk_load_post_8390_position` and the accepted codec. Keep every other profile unchanged. Run focused post-8390 and affected Journey/checkpoint tests.
2. **2375 — invoke the actual production widgets in a distinct background-safe child.** Reuse the C365 mocked-mainloop pattern, not a cloned panel or seeded model. Resume the pinned earned7634 bytes, invoke visible Save, perform a held wrong-branch Load with complete panel/session/path/file preservation, retry the valid file through the same Load control, then use a distinct fresh argv reader. Passively reopen Commander7644 and prove no second sword, debit, request or progression. Retain child PID/argv/actions/streams/source and document hashes plus complete before/refusal/retry/restored snapshots.
3. **2376 — reached defect only, otherwise review early.** Repair only a defect reached by that production child and rerun directly affected tests. Do not manufacture a third start or wait for desktop access.

Acceptance is production-widget graphical consumption PORT_ONLY. No OS pointer, foreground/capture, screenshot/visual proof, native parity, open-page Save, generalized save, new route, P55/C362/Vega, installed quest/Diary, commerce or optimization claim. User assistance is not required.

## Default handoff and reporting

Keep `Iteration: 2373`, mode, STOP, ownership, role mappings, all eight C384 starts/reports and searchable STATE history. Record **RE-C384 final r6 CLOSED PARTIAL at8/10**: schema26 ordinary persistence/no-regrant and four refusal artifacts are accepted; the tracked test omits row4, uses an observed-row-derived expected shape rather than a document-derived declared shape, and lacks pre-launch source hashes. No graphical/native parity exists.

Independently verify the strategist bridge receipt/result and bind its run ID. Run `verify-transition` with `reviews/transitions/RE-C384-to-RE-C385.json`, align factual STATE/NEXT without rewriting owner edits, then `activate`. Dispatch and acknowledge one C384 reporter using `reviews/archive/RE-C384/reporter-inputs.json` and a fresh parent-clock `recorded_utc` before beginning2374. Sole NEXT after verified transition and acknowledged reporting: **RE-C385 r1/G5/N3 — next2374, review by2376: wire schema26 into production Journey and prove one bounded earned7634 Save/held-Load/fresh-resume/no-regrant consumer through actual background-safe production widgets (PORT_ONLY).**
