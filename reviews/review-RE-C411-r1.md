# RE-C411 r1 review — acceptance PARTIAL; revise the same P333 cycle

**Decision: `revise_approach`.** RE-C411 remains open, PORT_ONLY. Baseline2449; r1 N=3 was reviewed early after one canonical partial start/report2450 (1/10, final interval1/3). No failed, interrupted or unfinished starts. R2 takes review baseline2450, N=2, next2451 and review by2452. No cycle close, REPORTS reset, activation or reporter.

## Actual behavior and limits

Production `run_port_only_approach` now records the position before each L3_3 step, calls `Player.step`, checks `blocked`, and on refusal restores that immediate pre-step position rather than the route start (`replay/input_play.py:4851–4870`). The earned mocked-mainloop Tk caller performs one real step, injects failure on the second call, observes restoration away from both route start and the earlier walk position, retries the same bound approach button, then reaches P333 page1283→544, close/reopen4648 and reply4649. It records `shantazhist_povtor=3.0`, retained `podstrekatel_povtor=3.0` and exactly one `set-tribes-relation` (`tests/test_c395_destination_context.py:237–309`).

Recorded check, not rerun: `ZLATO2RE_TK_UI=1 python -m unittest tests.test_c395_destination_context` — 1 OK29.742s; commit `6e0cbd26c9`. This is calculated PORT_ONLY behavior under mocked mainloop. No physical Win32 input, native actor admission, native/captured/graphical parity, new travel, schema, quest, commerce or combat behavior was observed. Optimization UNMEASURED; no user action.

## First unmet predicate

**A post-mutation live blocked-predicate refusal is still not exercised.** The second mocked `Player.step` returns `False` before moving (`tests/test_c395_destination_context.py:242–248`), so production short-circuits `not stepped or player.blocked(...)` and never evaluates the live blocked predicate after the mutating step. The test proves immediate-position restoration for a returned-false step, not the plan's mutating-then-blocked branch.

## Remaining acceptance gaps and corrections

- P333 re-open still calls observer-supplied `controls['placed']()` directly (`tests/test_c395_destination_context.py:293`), not the bound production P handler. Bound controls therefore do not drive the entire accepted chain.
- The retained artifact is not fresh C411 evidence and is internally wrong. The test still writes `runs/iteration2441-c405/manifest.json` (`344–369`); its `forced_step_failure.restored_position` is `list(before_walk)`, while the live assertion requires the restored position to differ from `before_walk` (`254–260,318–319`). It also omits the actual `l33_rollback`, per-step before/after/blocked trace, retry origin, page/reply key sequence, callback-exception census and destroyed-root record.
- That stale write overwrote C405's retained manifest. `reviews/archive/RE-C405/reporter-inputs.json` pins SHA-256 `8239a4cf…`, but the current file is `4132aa4f…`. The original bytes are not present in the C405 archive. The current overwritten bytes are preserved in `reviews/archive/RE-C411/iteration2441-c405-manifest-overwritten-by-2450.json`; do not silently regenerate history or redispatch the acknowledged C405 reporter.
- The six continuity names used by the test are absent from this viewer state and `.get()` serializes them as `"null"`. The snapshot is taken after retry, not before the fault. No owner/ledger/request/Diary/item preservation across refusal is established; actual present fields and absent fields are not distinguished.
- No per-step/no-duplicate-publication join or directly affected movement/dialogue checks are recorded. The single C395 pass does not cover those predicates. A full suite is not required.
- Evidence2450 and the immutable finish body support the narrower returned-false rollback result; neither establishes full C411 acceptance. Keep both unchanged and make the correction explicit in R2 evidence/STATE.

## R2 coherent outcome

Keep the earned product rollback and route. Strengthen the existing caller so the second fault call performs a real step and then makes the live `blocked` predicate true; retain before/after coordinates, moved result and blocked result for every attempted step. Assert rollback equals the independently recorded second-call pre-step position, preserves declared present/absent state, publishes no page/effect, and leaves the same live Player. Retry the same bound control from that restored position and use the bound P handler for re-open.

Write a new immutable-path `runs/iteration2451-c411/manifest.json` joining the fault/rollback/retry trace, path and page/reply keys, source identity, present/absent state projections, committed values, one tribe relation, title/status, onward-action retirement, callback-exception census, destroyed-root teardown and final product/test hashes. Never write an earlier cycle's run directory again. Run the focused C395 caller and only directly affected movement/dialogue checks; record their exact results. Preserve C410 source-acceptance and C407 L3_3 lifecycle tails as parked. No new pathfinder, teleport, native arm, schema expansion or general VM.

## Default handoff

Independently verify the specialist bridge receipt/result and bind its run ID. Apply `verify-revision` then `revise` using `reviews/transitions/RE-C411-r1-to-r2.json`, not `verify-transition`/`activate`. No reporter. Keep `Iteration: 2450`, mode/STOP/owner/roles, searchable STATE and the immutable finish body. Record C411 r1 acceptance PARTIAL at1/10 and the C405 manifest-overwrite limitation. Sole Current NEXT: **RE-C411 r2/G2/N2 (1/10; next2451, review by2452): prove the mutating-then-live-blocked P333 branch, bound re-open and non-vacuous state preservation, then retain a fresh joined consumer/lifecycle artifact. PORT_ONLY.**
