# RE-C416 r1 review — acceptance PARTIAL; revise the same production-Tk cycle

**Decision: `revise_approach`.** RE-C416 remains open, PORT_ONLY. Baseline2459; r1 N=2 is spent by canonical partial starts/reports2460–2461 (2/10, final interval2/2). No failed, interrupted or unfinished start remains. R2 takes review baseline2461, N=1, next2462 and review by2462. No cycle close, REPORTS reset, activation or reporter.

## Actual behavior and retained proof

- `tests/test_c415_tk_schema28_w.py:117–164` uses the real Journey launcher, Save, Step right, Load and path-entry widgets under a mocked mainloop. It mutates x2010→2022, refuses a missing path with visible path/status and exact live-snapshot preservation, then retries the valid document and restores the complete printed session snapshot. This closes C415's altered-state graphical-Load gap.
- `tests/test_c415_tk_schema28_w.py:207–224` launches `replay.placed_terminal` in a distinct OS process. The retained manifest records parent PID7012, child PID6860 and return code0; the child stream reports page-free x2010/y1318 from the same 2008-byte schema28. A second in-process argv viewer also restores page-free, but is not counted as the distinct-process proof.
- `tests/test_c415_tk_schema28_w.py:165–187` selects P333 through the panel, observes page4648 and emitted replies `[4649,4650]`, then calls `created[0].choose(4649)` directly. The page closes and `last_reply` becomes4649. The test compares `committed_overrides`, `current_owner`, `script_owners`, `quest_requests` and `party` with the saved state.
- Recorded checks, not rerun: 2460 gated widget test 1 OK16.457s; 2461 gated widget test 1 OK18.945s. This review ran no test, build, game, debugger, input or capture.

This remains calculated production-Tk PORT_ONLY behavior with real widgets, programmatic invocation and mocked mainloop. No physical pointer, foreground/focus, screenshot, native admission/movement/timing/audio/RNG or captured/native parity was observed. Optimization UNMEASURED; no user action.

## First unmet predicate

**The emitted4649 ordinal is not selected through a Tk event.** The test bypasses the Journey reply button/digit callback and calls the production session handler directly (`:179`). That proves the handler, not the intended graphical event path required by r1.

The same test also retains no returned relation-effect record, so exactly one `tribe_relations` entry is not asserted; it never reopens P333 without replying, so no-effect-on-reopen is unobserved. Walker/origin and Diary fields appear in printed snapshots but are not included in the post-reply equality assertion. Complete provenance remains incomplete: the manifest has no stderr, structured child argv/stream hashes or complete changed product/test/resource hashes.

## Artifact correction

The C416 test still writes `runs/iteration2459-c415/manifest.json` and overwrote C415's retained manifest. C415's reporter input pins SHA-256 `07f2c7bc…`; the observed current SHA-256 is `0b88453d…`. The original bytes are unavailable. The observed bytes are preserved at `reviews/archive/RE-C416/iteration2459-c415-manifest-overwritten-by-2461.json`; do not reconstruct history or redispatch acknowledged C415 reporting. R2 must write a fresh C416 artifact.

Evidence2460/2461 and both immutable finish bodies remain unchanged. Their “Tk event”, exact-effect and complete-provenance implications are narrowed by this review. No persistent tribe-state model is claimed.

## R2 coherent outcome

Keep the earned schema28, altered-state Load and distinct OS-reader behavior. In one bounded iteration, drive reply4649 through the actual Journey reply widget callback, wrap the real production `choose` call to retain its returned result, and assert exactly one handler call and exactly one parsed tribe-relation record. Compare the complete declared state before/after, including committed values, owners, requests, party/policy, Diary, walker, origin and identity/source pins, allowing only authored close metadata. Reopen P333 without replying and prove no additional handler call, relation effect or declared-state mutation.

Write a fresh `runs/iteration2462-c416/manifest.json` with actual widget actions, handler count/result, parsed page/reply/effect, complete state pairs, held/fresh argv/PIDs/return codes/stdout/stderr and source/saved/product/test/resource hashes. Run only the gated widget consumer and directly affected checkpoint/terminal/Tk-dialogue checks. Repair only a defect reached by that real callback; do not add a second save convention, generalized world state or native arm.

## Default handoff

Independently verify the specialist bridge receipt/result and bind its run ID. Run `python tools/re_workflow.py verify-revision --receipt reviews/transitions/RE-C416-r1-to-r2.json`, align factual STATE/NEXT without rewriting owner files, then run `revise`. Do not run `verify-transition`/`activate`; do not dispatch a reporter. Preserve starts/reports2460–2461, both immutable finish bodies, the r1 plan/reports archives and all C416 accounting.

Sole Current NEXT after revision: **RE-C416 r2/G5/N1 (2/10; next2462, review by2462): select emitted P333 reply4649 through the real Journey widget callback, prove one relation effect and no-effect reopen with complete state/provenance in a fresh artifact. PORT_ONLY.**
