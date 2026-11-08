<!-- re-reports {"cycle_id":"RE-C182","revision":4,"review_baseline":1849,"N":2} -->

# Active autonomous RE iteration reports

RE-C182r1/G3/N3; baseline/review1844; cycle0/10, interval0/3, next1845/review by1847. Distinct exact source-row detail for the existing offered P55 trade inventory RESOURCE: displayed source-order ordinals and stateless `trade-row <n>` resolve the current row's id/reference/name/description/raw tuple. Duplicate technical ids remain distinct rows. Not owned stock, price, quantity, buy/sell, C177 proof repair or C179 row/price continuation. Ordinary held-loop detail/invalidation/reoffer/read-only fault-retry acceptance is planned, NOT delivered.

C181 genuinely CLOSED COMPLETED finalr2 with all four ORIGINAL bounded groups supported. Four COMPLETED1841–1844 starts/reports and final plan archived VERBATIM under reviews/archive/RE-C181/ after independent hash/body/accounting verification; final interval2/3, six unused ceiling starts. Canonical regenerated child PID16952 supersedes earlier20304 attribution.27-field immediate read/fault model/files equal, exact restoration before identical party retry, scoped installed-sink/live-control evidence and85 current finite pins supported. PORT_ONLY retained inactive diagnostics/unavailable-membership distinction/boundary refusal only; no order serialization/native AI/LIFE/target or C171 completion.

Parent verifies authentic strategist bridge and ready reviews/transitions/RE-C181-r2-to-RE-C182.receipt.json via verify-transition, aligns sole STATE/NEXT preserving Iteration1844/history/lesson high-water, activates, then completes ONE verified acknowledged C181 reporter using reviews/archive/RE-C181/reporter-inputs.json plus fresh parent-sampled recorded_utc BEFORE1845. Pending review/transition/reporting blocks new RE; this reset itself is not activation. Begin BEFORE substantive work and preserve unique evidence before cleanup.

BACKGROUND ONLY; desktop terminally paused; STOP/mode/pause/owner/roles/standing authorization unchanged. No Tk/Tcl/game/DXWnd/focus/input/capture/native-memory/debugger/audio/retry/new driver. Deferred verdicts unchanged; project incomplete; optimization UNMEASURED; no user-only prerequisite.

<!-- re-start {"iteration": 1845, "iteration_id": "Iteration1845", "cycle_id": "RE-C182", "started_utc": "2026-11-08T01:53:09.910696+00:00"} -->

<!-- re-report {"iteration": 1845, "iteration_id": "Iteration1845", "cycle_id": "RE-C182", "outcome": "completed", "body_sha256": "619e7ea52a1ae2466de3c1bf75f291470514d32a28333808ce3d9083fc5552f4"} -->
Iteration 1845 delivered the C182 task: exact source-row detail for the person-bound trade-request preview the terminal already publishes.

**Ordinals make the row addressable.** The preview now labels every row with its 1-based source-order ordinal in brackets (`[1]` … `[417]`) and states that the ordinal is the only selector, because the technical id is not unique — 15 rows in `inv009_armor_trader` share `MON_1_0_1`. Before this, the 417 rows were printed with an id, a reference, a name and a raw tuple, and a user could not name one of them.

**`trade-row <n>` prints one exact row.** Bound person and SEF resource member, the ordinal, and the row's id, reference, packaged name, packaged description and raw tuple, each with its packaged provenance (`tech_names.sdb`, `lit_names.sdb`, `descriptions.sdb`). The command is stateless and read-only: it selects nothing, publishes nothing and touches no state; it refuses when no preview is current or when `n` is not a 1-based integer in range, and the refusal leaves the preview and the session unchanged.

**Verified on the real product, not only in tests.** An ordinary child (`runs/iteration1845-c182-row/`) opened `l2_1` at (233,155), chose reply `4293`, printed the 417-row preview with ordinals, then `trade-row 1` → `MON_1_0_1`/812/«Деньги»/`1,10,100,500,1000`, `trade-row 417` → `MAT_1_15_1`/436/«Куски таулина», `trade-row 0` and `trade-row 9999` → `outside the current preview (1..417)`, `trade-row x` → integer refusal, `party` → the live roster, `quit`. Exit 0, empty stderr, no desktop attempt.

**Five new tests, 124 → 125 in the module, all passing.** They cover the printed ordinal per row and its uniqueness, a deep row keeping its own identity, the displayed-ordinal-to-selector join parsed from the preview output, every refusal path (no preview, zero, negative, past the end, non-integer, missing argument) with whole-snapshot equality, and the selector hint.

**Falsified, not asserted.** Three mutations of the product: zero-based ordinals, a dropped integer guard in the command loop, and a bypassed no-preview refusal. They fail 2, 1 and 2 of the named tests respectively, and the product was restored byte-identically (sha256 compared before and after). The join test was added precisely because the first mutation round showed the ordinal-to-row join was not yet covered.

Limits: this is a read-only display and selector over an already acquired resource. It does not model merchant identity, stock, price, quantity or any purchase/sale transaction, and it does not advance native trade or whole-game progression; PORT_ONLY throughout.
<!-- /re-report -->

<!-- re-start {"iteration": 1846, "iteration_id": "Iteration1846", "cycle_id": "RE-C182", "started_utc": "2026-11-08T02:08:37.358007+00:00"} -->

<!-- re-report {"iteration": 1846, "iteration_id": "Iteration1846", "cycle_id": "RE-C182", "outcome": "completed", "body_sha256": "5744ef4bbc37c52579021ae6f978b85e08d760cc134dbd658962fe01de3e84d9"} -->
Iteration 1846 closed the remaining C182 groups by finding and fixing a defect in the command boundary, not by re-testing the happy path.

**Two reachable crashes, one class.** `str.isdigit()` accepts unicode digits that `int()` rejects: `'²'.isdigit()` is `True` while `int('²')` raises `ValueError`. Both the new `trade-row` check and the pre-existing `choose` key lookup used bare `isdigit()`, so typing `trade-row ²` or `choose ²` killed the whole session with an unhandled traceback — reproduced on the real product first (`runs/iteration1846-c182-boundary.err`, exit 1, `ValueError: invalid literal for int() with base 10: '²'`). `PlacedSession.select_ordinal` already had the correct guard (`isascii() and isdigit()`); the command loop had adopted it in neither place. Both loop sites now match that convention, and the same input that crashed now refuses with `Refused: trade-row needs a 1-based integer ordinal; state unchanged.`, keeps the session alive and exits 0 with empty stderr.

**The composed ordinary route the plan asked for** runs end to end on the real product (`runs/iteration1846-c182-route.out`): offered `4293` → preview → `trade-row 1` → repeat (identical) → `trade-row 0` refused out of range → `open` (a non-trade page) → `trade-row 1` refused because no preview is current → `4293` reoffered → `trade-row 1` works again → `quit`. Two previews, three details, both refusals in order, clean exit.

**Two new tests, 125 → 127**, both passing in the module run. `test_unicode_digits_cannot_escape_the_command_loop` drives the loop with `choose ²` and `trade-row ²`, asserts both refusals, asserts a later `party` still works, and compares the whole end-state snapshot against a control run that omits the two commands; `test_ordinary_offer_detail_repeat_invalidate_reoffer_route` asserts the route counts and both refusals from stdout.

**Falsified:** three mutations — restoring `isdigit()` in `trade-row`, restoring it in `choose`, and making the detail always print row 1 — fail 1, 1 and 2 named tests, and the product was restored byte-identically. The first and second failures confirm each guard is load-bearing on its own, not only as a pair.

Limits: the fix is input hardening plus a read-only route; nothing about merchant identity, stock, price, quantity, transactions or native trade behavior is claimed, and no state changes on any refused command. PORT_ONLY throughout.
<!-- /re-report -->

<!-- re-start {"iteration": 1847, "iteration_id": "Iteration1847", "cycle_id": "RE-C182", "started_utc": "2026-11-08T02:15:59.900018+00:00"} -->

<!-- re-report {"iteration": 1847, "iteration_id": "Iteration1847", "cycle_id": "RE-C182", "outcome": "completed", "body_sha256": "187bca41218c38e6276ef65b0f1c0c34f0e0184e91139e55a73bbb8e2e45fedf"} -->
Iteration 1847 closed the last C182 group: a reached readout fault, exact restoration and an identical retry, on the real consumer.

**The observer binds the class that actually runs.** `python -m replay.placed_terminal` executes a separate `__main__` copy, so a name-only patch binds nothing (the C180 lesson). The harness imports `replay.placed_terminal` once and calls its own `main()`, so the class the command loop instantiates is the class the observer patches; the install row records `same_module: replay.placed_terminal` and `installed: true`.

**The fault exposed a defect, which is the point.** The `trade-row` dispatch caught only `PlacedSessionRefused`, so a real source failure inside the consumed `print_trade_row` escaped `run()` entirely — reproduced first: exit 1, traceback, `ValueError: injected trade-row detail fault`. The boundary now catches `(OSError, ValueError, KeyError, TypeError)` and refuses with `Refused: trade row detail failed: <error>; state unchanged.` The post-close preview print is guarded the same way but reports `Trade preview failed after the close: <error>`, because the close is already applied and claiming otherwise would be a lie.

**Restoration is exact and precedes the retry.** The wrapper puts the original class attribute back *before* it raises; the proof records `restored_is_original: true` with equal object ids, and no `retry` row exists — the wrapper never saw the retry, which is what proves it was uninstalled. The identical retry then prints one complete row, byte-identical to both blocks of a fault-free control run of the unmodified product.

**Verification: 15/15, all from files and proof rows.** Named fault refusal, clean exit with empty stderr, the fault reaching the current preview (person, resource member, 417 rows), installation on the running module, restoration identity, restoration-before-retry, no partial row written, one detail block in the faulted child versus two in the control, retry equal to both control blocks, and no checkpoint written.

**Falsified twice.** Removing the new boundary fails 6 checks (no refusal, no detail, non-clean exit), and keeping the wrapper installed fails 2 (restoration identity and the wrapper-viewed retry). Both artifacts were restored byte-identically, and the accepted run was regenerated afterwards. The verifier itself was hardened first, because a degenerate corpus made it raise instead of reporting — a verifier that cannot report a broken corpus is not a verifier.

**One product test added, 127 → 128:** a patched source failure refuses at the boundary, the session survives and serves the next command.

Limits: read-only detail only; nothing about stock, price, quantity, purchase, sale or native trade is claimed; one injected failure at one consumed callable is not a fault campaign; PORT_ONLY throughout.
<!-- /re-report -->

<!-- re-start {"iteration": 1848, "iteration_id": "Iteration1848", "cycle_id": "RE-C182", "started_utc": "2026-11-08T02:41:55.289Z", "recorded_late": true, "note": "started after the protocol begin step was omitted; the work was performed in this iteration and the durable start is recorded now, counted normally"} -->

<!-- re-report {"iteration": 1848, "iteration_id": "Iteration1848", "cycle_id": "RE-C182", "outcome": "completed", "body_sha256": "487909cb137fe03e1dd8d8ed69f1f0d810ea0fbc27400e47726a656686c806e5"} -->
Iteration 1848 built the ONE coherent ordinary-child envelope the r2 review specified, and it immediately found a real product defect.

**The defect: a silent close.** Choosing the offered nontrade reply `2661` returns `{'kind': 'closed_without_page'}` — a dict, not `None` — so the reply path skipped the `result is None` branch, skipped `placed_close`, and fell through to `_print_page`, which prints nothing when no view exists. The user saw only the prompt change from `reply>` to `session>`. `open` already handled this case explicitly; the reply path did not. It now prints `Closed without a page (closed_without_page); the shared delivery is retired.` and the new test `test_offered_nontrade_reply_reports_its_silent_close` also pins that no preview is published and a later detail read refuses.

**The joined route, one ordinary child** (`runs/iteration1848-c182-joined/`, exit 0, empty stderr): `4293` offer → preview; `trade-row 1` and `trade-row 2` (two source positions sharing `MON_1_0_1`, distinct tuples) and `trade-row 417` (`MAT_1_15_1`, reference 436); repeat of row 1; malformed (`abc`) and out-of-range (`9999`) refusals; `open` retirement and an absent-preview refusal; the offered nontrade `2661` and a **second** absent-preview refusal proving it publishes no preview; `open` again and `4293` reoffer; the armed fault on `trade-row 1`; `party` as the immediate boundary; the identical retry; `quit`. Two previews, both closes, both refusals in order.

**Envelope, not just output counts.** The observer binds the class the loop instantiates (the harness imports `replay.placed_terminal` once and calls its own `main`), and records: install identity and the child's own PID, both preview publications with close numbers, the arming point (close 2, before the fault), the fault row with person/member/417 rows, the restored callable identity with equal ids, the declared model snapshot and path-keyed file observation immediately before the raise and again at the next observed boundary, and stable receiver ids for session/delivery/presentation/party/policy/owner. Across the fault: `model_equal: true` (declared population, excluding only the roster container and its own result, which the `party` readout itself writes), `files_equal: true`, receivers identical.

**Execution metadata and pins.** The launcher records argv, cwd, executable, the child's reported PID, numeric exit, the environment it sets, the keys it declares unset with verification, and sha256 pins of 11 product/docs files, two sink files and five harness files, all non-null and unchanged after the run. The C163 failing sink is installed **in the child** through `PYTHONPATH`, reports `GUARD_INSTALLED`, and the attempt log is empty — abstention evidence, not missing instrumentation.

**Verification: 28 checks, 0 failures.** Including a content join that compares every detail block back to its own preview row (id, reference, name, raw tuple) — which the first ablation round proved was missing.

**Three ablations, all biting:** removing the silent-close message fails 1; making the detail always print row 1 fails 1 (only after the content join was added — the first round produced 0, and that is recorded); keeping the wrapper installed fails 2. All artifacts restored byte-identically, and the accepted run was regenerated afterwards.

Limits: read-only detail and refusal; no merchant identity, stock, price, quantity, purchase, sale or native transaction; one injected failure at one consumed callable is not a fault campaign; the model snapshot is the terminal session's declared population, not an OS-wide claim.
<!-- /re-report -->

<!-- re-start {"iteration": 1849, "iteration_id": "Iteration1849", "cycle_id": "RE-C182", "started_utc": "2026-11-08T02:47:12.683981+00:00"} -->

<!-- re-report {"iteration": 1849, "iteration_id": "Iteration1849", "cycle_id": "RE-C182", "outcome": "completed", "body_sha256": "87bb2ab727090093168515037c97b8cfc68edc22275984d7bdd7b3a8b4845c94"} -->
Iteration 1849 rebuilt the envelope the r3 review asked for, and every correction it named is now measured rather than asserted.

**Per-command observation that survives restoration.** The observer no longer depends on the detail callable: it wraps `run` and substitutes a stdin proxy that snapshots the complete declared model, the receiver ids and a path-keyed file population **before** handing each line to the loop. Eighteen boundaries cover the seventeen commands plus the end state, so each consecutive pair is "state after command N" and "state before command N+1". All ten `trade-row` pairs are equal — the successful reads, the two malformed/out-of-range refusals, both absent-preview refusals, the fault refusal and the retry — while the publishing `4293`, `open`, `2661` and `quit` pairs differ, which proves the equality is not vacuous.

**The review's point about `party` is confirmed by measurement.** With roster and result now inside the compared population, the `party` pair is equal: `party_readout` is read-only. The 1848 exclusion was unfounded and is gone.

**The fault is observed before any other command.** Its pair is (fault command → next boundary), the next boundary is `party`, and the pair is equal, so the refusal changed nothing and was seen before anything else ran.

**Source identity is finite and pinned.** 28 non-null pins, stable across the run: 14 product/docs files, 2 config files (`local/host.json`, `automation/host_paths.py`), the four packaged PAKs actually consumed (`sdb`, `items`, `scripts`, `levels`, hashed over 542847/4044708/3000694/402004345 bytes), 6 harness files and both sink files.

**The sink is asserted where it matters.** The child's own `sitecustomize` loads the C163 sink by path, records `guard_installed: true` with the product child's PID, and fires one positive control that raises — leaving exactly one line in `desktop.jsonl`, for the control case only, and none for the product route. `verify.py` requires the log to exist; a missing file can no longer pass as zero attempts.

**All detail content is joined.** Five blocks in order (1, 2, 417, 1, 1), each matched to its prepared row, packaged description and raw tuple. The post-fault retry equals the control's **last** block — the control has six blocks because its reoffered read also succeeds, which is the honest difference.

**Verification 26/26, four ablations all biting:** no fault (3 failures), skipped restoration (1), sink dropped from the child (3), wrong row (1). One hygiene defect was found in my own ablation step — the text-mode restore rewrote LF as CRLF — and it is corrected in the record rather than papered over; the canonical run was regenerated to 26/26.

No product file changed in this iteration, so the module was deliberately not re-run; the 129-test floor from 1848 stands. Limits: the snapshot is the terminal session's declared population, not OS-wide atomicity; one injected failure at one consumed callable is not a fault campaign; PORT_ONLY, read-only, desktop paused.
<!-- /re-report -->

<!-- re-start {"iteration": 1850, "iteration_id": "Iteration1850", "cycle_id": "RE-C182", "started_utc": "2026-11-08T03:01:26.946726+00:00"} -->

<!-- re-report {"iteration": 1850, "iteration_id": "Iteration1850", "cycle_id": "RE-C182", "outcome": "completed", "body_sha256": "a4a9bd8de318b398b5d36ea52b2bf320c5e00a373ad0acd4fff8824d6de7d751"} -->
Iteration 1850 closed the provenance gap the r4 review named: every consumed input is now taken from the producer that actually resolves it, and the sink is proven at its hook bindings rather than at its own raiser.

**Inputs follow the real resolvers.** The launcher imports `resolve_host_path` and `configured_save_slots` instead of hardcoding `../zlato2game/Data`. It records the resolved authoritative root (`C:\re\zlato2game`) and pak dir (`C:\re\zlato2game\Data`), the ten-candidate save population by path and sha256, and the selected save — `slot1.sav`, the unique configured slot whose `BT_INFO` area key is `RL_5`, with match count 1, size and hash. The four consumed PAKs are pinned by resolved path and hash (`sdb` 542847, `items` 4044708, `scripts` 3000694, `levels` 402004345 bytes), as are the actual producers `save_browser.py`, `save_reader.py` and `sdb_text.py`. Forty pins, all non-null, stable across the run.

**Effective environment is recorded with meaning.** `ZLATO2RE_HOST_CONFIG`, `ZLATO2RE_AUTHORITATIVE_ZLATO2`, `ZLATO2RE_PAK_DATA_DIR`, `ATOMIC_CONTROL_CASE` and `CLI_FILES` are each observed unset, with an explicit per-key meaning that the project default resolver applies — so a matching hash is bound to the resolver-selected path, not to a coincidence of a hardcoded string.

**The save bytes are watched, not just decoded.** Eleven watched paths (ten saves plus the absent checkpoint) are hashed at every one of the eighteen command boundaries: every save is present at every boundary and the bytes are identical across the whole run. The run performs no save, and the checkpoint is never written.

**The sink is proven where it matters.** For all seven guarded user32 entries the child asserts the attribute *is* the sink raiser and records the binding map; only then does it call `SetCursorPos` as the control, so the real API is unreachable once identity holds. `identity_checked: true`, `raised: true`, one log line for the control case with the child's PID, and no product attempt.

**The r3 route is reused unchanged and still passes:** eighteen boundaries, all ten `trade-row` pairs unchanged, publishing commands differing, the fault pair observed before `party`, both previews with arming at close 2, exact restoration, five detail blocks joined in order to their prepared rows and descriptions, and the retry equal to the control's last block.

**Verification 32/32. Four ablations all bite:** swapping the selected save for the first candidate (2 failures), dropping the candidate pins (2), dropping the child sink (4), and the wrong-row product mutation (1). Replacements were byte-level so every restore is verified identical, and the canonical run was regenerated to 32/32.

Limits: no product change, so the 129-test floor from 1848 stands and the module was not re-run. The save population is read, never written — scoped non-mutation of those bytes, not persistence evidence. One injected failure at one consumed callable is not a fault campaign. PORT_ONLY, read-only, desktop paused.
<!-- /re-report -->
