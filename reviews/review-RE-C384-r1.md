# RE-C384 r1 review — same-cycle defect-only extension to r2/N1

**Decision: `revise_approach` → RE-C384 r2/G5/N1.** Keep cycle RE-C384 and baseline2365; review baseline2368. Preserve all three canonical partial starts/reports2366–2368 (cycle3/10; r1 interval3/3). Start2369 is the only new start, with review by2369. The cycle remains open; no reporter, closure, reset or cycle rename.

## Actual behavior and limits

- Schema26 is implemented for both closed post-8390 branches7634/7635 with Hero `812×995 + 532×2`, exact capital identity/walker/origin, committed map, sole P543 ledger, ordered P251 requests, script owners and packaged pins. Byte-stable round trips and schema25's paid-owner refusal are supported by `tests/test_post_8390_checkpoint.py:60-106`.
- Ordinary paid2 children earn both branches, dismiss, Save, restore in fresh processes and passively reopen Commander without a second owner grant. Held Load restores owner/committed state. These are accepted PORT_ONLY happy paths; no graphical/native parity is claimed.
- The expected-branch codec guard repaired the direct wrong-branch mutation. Recorded affected coverage is16 tests OK in124.319s; evidence2366/2367/2368 and canonical finish-body SHA `4e63a88a22acbbb33d655286b73cc521715288fd993f0da7e868f18ad9574254` support the reported run. This review ran no test, build, game, debugger, input or capture. Optimization is UNMEASURED.

## Reached defect and verifier gaps

`replay/placed_terminal.py:2843-2863` reads the stored branch and then passes that same value as `expected_branch` to the decoder. A held ordinary Load therefore cannot reject a document mutated to the other valid branch. `tests/test_post_8390_checkpoint.py:164-177` currently loads7635 while the live child holds7634, masking the missing consumer expectation. The direct codec mutation at lines182-214 proves only the codec API, not ordinary publication refusal.

The same test does not meet the plan's complete preservation/artifact criterion: lines178-180 assert only that a SHA-256 hex string is nonempty, which cannot detect changed bytes; fresh rows at lines148-162 do not assert branch/last_reply, script owners, party, Diary or closed page; the held assertion covers only owner and committed map. Child stdout/stderr and PID/argv are captured in memory but not retained. The four mutations are not issued through the ordinary `load` command with before/after live-state and file-byte joins.

## Executable r2 outcome

1. Bind held Load's expected branch to the current earned closed branch when one exists; fresh startup still accepts either stored earned branch. Keep the existing codec, Save and fresh/held happy paths.
2. Exercise wrong-branch, altered-owner, reordered-request and wrong-origin documents through the real ordinary terminal Load command. For each, prove refusal before publication, complete declared live-state and file-byte preservation, then one successful retry with the unchanged valid document.
3. Assert restored branch/last_reply, identity, walker/origin, committed map, owner, ledger, requests, script owners, party, Diary and closed page across held/fresh/no-regrant checks. Replace the tautological digest assertion with exact before/after bytes or digests. Retain child PID/argv/commands/stdout/stderr/input/output/source hashes under `runs/iteration2369-c384/`.
4. Change only product code reached by this consumer proof; rerun the directly affected post-8390/checkpoint tests once. No Tk, native/captured parity, open-page Save, generalized save, new route, commerce, quest install or optimization work.

No user action is required. G5 and `project_complete` remain PARTIAL/false.

## Default handoff

Archive r1 plan/reports verbatim before replacement; preserve every start/report and outcome. Verify `reviews/transitions/RE-C384-r1-to-r2.json`, align factual STATE/NEXT without rewriting owner edits, then apply `revise` (not closed-cycle `activate`). Do not dispatch a reporter. Sole NEXT after verified revision: **RE-C384 r2/G5/N1 — next2369, review by2369: bind held expected-branch semantics and prove ordinary mutation refusal with complete state/file preservation and retained child artifacts (PORT_ONLY).**
