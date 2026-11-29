# RE-C405 r1 review — acceptance PARTIAL; revise the same P333 consumer cycle

**Decision: `revise_approach`.** C405 remains open, PORT_ONLY. Baseline2436; r1 N=3 is spent. Preserve all three canonical partial starts/reports2437–2439 (3/10), including their immutable finish bodies. No failed, interrupted or unfinished starts. R2 takes review baseline2439, N=2, next2440 and review by2441. No cycle close, REPORTS reset, activation or reporter.

## Actual behavior and limits

The production L3_3 path now caches `l33_input_snapshot` at first open and replies read that cache (`replay/input_play.py:5099–5114,5201–5219`). The retained mocked-mainloop Tk caller invokes the real bound approach button and digit press/release handlers, reaches page1283, chooses10721→544, commits `shantazhist_povtor=3.0`, reopens4648 and chooses4649 with one `set-tribes-relation`. It retains declared owner/ledger/request/Diary/item fields and `podstrekatel_povtor=3.0`, checks the cached identity after the final reply, and asserts L3_3 title/exit status plus destroyed-root behavior (`tests/test_c395_destination_context.py:233–298`). These are calculated-port consumer observations, not physical input, native/captured/admitted parity or a graphical launch.

Recorded checks, not rerun in review: C395 1 OK27.770s/30.199s/29.679s for2437/2438/2439. The assignment reports commits `a92b69e81f`, `0313fa514c`, `8746d29d0c`. Optimization UNMEASURED; no user action.

## First unmet predicate

**The retained input is not one identified source-byte snapshot.** First open calls `configured_area_save_inputs` and `configured_session_inputs` separately; each resolves the configured save and reads its bytes again (`replay/dialogue_entry.py:659–717`). The cache identity is SHA-256 of `repr((rows, counts, session_inputs))`, not a stable configured-save identity plus source payload digest (`replay/input_play.py:5103–5110`). A source change between those reads can mix inputs, and the retained artifact has neither save identity nor payload SHA-256. Missing/ambiguous input refusal before page/effect mutation is not exercised through the accepted P333 open path.

## Other unmet predicates and factual corrections

- P333 opens/reopens call `controls['placed']` directly (`tests/test_c395_destination_context.py:262,273`), not the bound P event. The test's `press_digit` calls `on_key` and `on_key_release`; the latter is not the production `on_dialogue_key_release` bound at `replay/input_play.py:5661–5663`. Evidence2438/finish2438's “Open button” wording is not supported: with `placed_session is None`, production creates the approach button but no Open nearby button (`8973–8984`); P is the open path (`5405–5410`).
- The forced second call returns `False` from mocked `Player.step`; the assertion expects the whole walk's start (`tests/test_c395_destination_context.py:233–249`). Production likewise restores the route start (`replay/input_play.py:4851–4859`). This proves route-start rollback, not restoration of the immediate pre-step position under a post-mutation blocked-predicate failure. No per-step identity/delta/blocked trace is retained.
- The test still writes `runs/iteration2436-c404/manifest.json` (`tests/test_c395_destination_context.py:310–332`). No fresh2437–2439 manifest exists. Snapshot identity, exact Player/start, steps/visited/limit, per-step/fault/retry data, onward-action retirement and callback-exception census are absent from the artifact. Clean test completion does not independently prove zero Tk callback errors. Evidence2437's per-page identity wording exceeds the single final identity assertion.
- C405 intentionally did not require a full suite; that is not a gap. The focused production caller remains the correct verification surface.

## R2 coherent outcome

Keep C405 and the earned prefix. First bind one configured L3_1 payload once, derive rows/counts/session from it, retain stable save identity and payload SHA-256, and prove missing/ambiguous and post-open source-change refusal/reuse through the real P-key open path. Then drive the accepted P333 chain only through bound approach/P/digit events, capture the live Player and every one-lattice/blocked transition, force one post-mutation blocked failure with immediate pre-step restoration and same-control retry, and write a fresh complete consumer/lifecycle artifact. Do not add a general pathfinder, teleport, native arm or C400/C401/C402 proof tail. G2/G4 remain PARTIAL; `project_complete:false`.

## Default handoff

Verify the specialist bridge receipt/result and bind the run ID. Archive verification is represented by `reviews/archive/RE-C405/revision-r1-to-r2.json`; apply `verify-revision` then `revise` using `reviews/transitions/RE-C405-r1-to-r2.json`, not `verify-transition`/`activate`. No reporter. Keep `Iteration: 2439`, mode/STOP/owner/roles, searchable STATE and all three immutable partial finish bodies. Sole Current NEXT: **RE-C405 r2/G2/N2 (3/10; next2440, review by2441): bind one source-byte L3_1 snapshot and complete P333 acceptance through bound P/digit controls, immediate pre-step blocked rollback/retry and a fresh full consumer/lifecycle artifact. PORT_ONLY.** Recheck STOP, ownership and workflow gates before begin2440.
