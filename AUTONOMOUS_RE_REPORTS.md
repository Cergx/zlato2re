<!-- re-reports {"cycle_id":"RE-C180","revision":3,"review_baseline":1839,"N":2} -->

# Active autonomous RE iteration reports

RE-C180r3/G5/N2; baseline1835/review1839; cycle4/10, interval0/2, next1840/review by1841. Same Load-admission outcome and four original acceptance groups; all COMPLETED1836–1839 canonical starts/reports below preserved, including BOTH recorded_late1837/1838. R2 repaired the live receiver and finite identity/env/derived-input gaps. Full acceptance remains false: rows/counts/last_clear_header/trade_preview and structural sets still omitted; current/noncurrent pair equality not asserted; cited observer-mutations.json absent. See reviews/review-RE-C180-r2.md. Append corrections without rewriting canonical reports.

C179 genuinely CLOSED PARTIAL finalr3: all ten research-only1826–1835 starts/reports archived VERBATIM under reviews/archive/RE-C179/; cycle10/10, final interval3/3, zero unused starts. Useful reported person/resource/manager-id acquisition, no buyable row/price/funds/paired transaction/product; all four original groups unmet. 1832-supplement corrects person-table base+4. 1835's own entries put CODE at1409203c and ASCII at14092040; direct-message/two-interface conclusion and overlapping table extents remain unproved. Preserve canonical evidence and append qualifications. Desktop pause is not demonstrated static impossibility; PARTIAL, not BLOCKED.

Parent verifies authentic bridge and ready reviews/transitions/RE-C180-r2-to-r3.json via verify-revision, aligns sole STATE/NEXT, applies revise (NOT activate). No cycle close, REPORTS reset or reporter; C179 reporting acknowledged. Complete original finite live snapshot/pair assertions and retain targeted raw mutation proof in the same joined ordinary consumer; preserve current canonical artifacts before cleanup. Begin BEFORE work. Preserve all history/lessons/deferred verdicts. BACKGROUND ONLY; desktop terminally paused; STOP/mode/pause/owner/roles/authorization unchanged. No user-only prerequisite; project incomplete; optimization UNMEASURED.

<!-- re-start {"iteration": 1836, "iteration_id": "Iteration1836", "cycle_id": "RE-C180", "started_utc": "2026-11-07T22:47:44.084365+00:00"} -->

<!-- re-report {"iteration": 1836, "iteration_id": "Iteration1836", "cycle_id": "RE-C180", "outcome": "completed", "body_sha256": "0508b2f0b639085512c2301150522ecfa4db61e6c4656a8b76b93c69cfd46329"} -->
Iteration 1836 reproduced the C180 candidate defect on the ordinary consumer and repaired it symmetrically.

**Reproduction, before any fix.** An ordinary `PlacedTerminalSession` at `l2_2_1`/(110,63) opened, dismissed and saved an order-free checkpoint: accepted, 964 bytes. A second session then took the authored ally-order route `open` → `4391` → `4462` → `568`, ending with `has_orders()` true and `policy_of('L2_1.P143_Zemfira') == 0`. `save` **refused** — "the checkpoint schema does not represent stored ally orders" — but `resume` of that same order-free file **ACCEPTED**, left `has_orders()` true with `policy == 0`, and replaced the level/target from the checkpoint. So a session state that no file can ever describe became live: Load installed a replacement world state beside orders the file never held. This is the asymmetry the plan named, reproduced rather than inferred; the retained capture is `runs/iteration1836-c180-load/repro.json`.

**Repair.** `PlacedSession.resume` now refuses on exactly the same ground as `save`, placed after the existing `quest_requests` guard and **before** `placed_checkpoint.read_payload(path)`, so nothing is decoded and nothing is published. The message is the same one Save already uses, so the two lifecycle edges speak consistently instead of one silently permitting what the other forbids.

**Verification.** The new regression test asserts the refusal, then asserts that nothing moved: `policy_state.stored()` unchanged, `(level, target)` unchanged, `resumed` still `False`, and the checkpoint file byte-identical. It also carries a positive control — after `restart()` clears the orders, the *same* file resumes successfully. Falsification: with the guard temporarily removed the test fails; restored, it passes. The full `tests.test_placed_terminal` module ran **117 tests OK** (276.8 s) and the floor in `tests/run_all.py` moved 116 → 117. `replay/README.md` records the symmetric refusal.

Limits: in-session PORT_ONLY lifecycle only — no native Load behaviour and no order persistence is claimed, no schema change was made or proposed, and the finding says nothing about loading into a session that holds no orders.
<!-- /re-report -->

<!-- re-start {"iteration": 1837, "iteration_id": "Iteration1837", "cycle_id": "RE-C180", "started_utc": "2026-11-07T23:00:46.46Z", "recorded_late": true, "note": "started after the protocol begin step was omitted; the work was performed in this iteration and the durable start is recorded now, counted normally"} -->

<!-- re-report {"iteration": 1837, "iteration_id": "Iteration1837", "cycle_id": "RE-C180", "outcome": "completed", "body_sha256": "6328bc26efc8ce30e06f8f8b2351184406712873cf205248e704d5a78fb0f047"} -->
**Accounting note.** The durable start marker for 1837 was recorded late: the work ran before the protocol `begin` step, the start row was appended afterwards with `recorded_late: true`, and the iteration is counted normally as a substantive start.

Iteration 1837 drove the whole C180 lifecycle through one ordinary stdin child and made the refusal observable rather than inferred.

**What the player did, and what happened.** The child starts with page 886 open, dismisses it, and `save` writes a real 964-byte checkpoint through the strict writer. Then the authored Zemfira route `open` → `4391` → `4462` installs a **current** order (`code=0 CMD_ALLY_DO_NOT_FIGHT flag=1 NO_POLICY FLEE`), `568` acknowledges, and `load` of that order-free file is refused: *"the checkpoint schema does not represent stored ally orders; state unchanged."* The authored removal `open` → `6645` → `900` closes with *"committed L23_zevfira_povtor=4"*, the roster becomes `members: (none)` and the published result is `3.0`, yet the stored order survives for the removed member — the **noncurrent** case — and `load` is refused again. `save` refuses with the same message, so both lifecycle edges now speak consistently. `restart` discards the orders, and after dismissing its opening the **identical** `load` returns *"Resumed committed: none."*, the restored roster reports `code=None ... decision=unsupported`, and ordinary dialogue installs a fresh order.

**Verification is ordering-aware, because order is the contract.** Sixteen checks assert the refusal *before* the removal, the noncurrent and save refusals *before* the restart, the accepted load *after* the restart, and the order-free readback *after* that load. Envelope: PID 20036, exit 0, empty stderr, 6502 bytes of transcript, product/pak/save/sink/config pins byte-stable, checkpoint 964 bytes with a recorded digest, **0** child desktop attempts against a live after-run failing-sink control.

**The falsification found something.** Removing the guard and re-running the identical child still exits 0 — completion alone cannot see the defect. The verifier caught it (12 passed, 4 failed), and the first version of `refusal_events_before_restart` was too weak: it was satisfied by the *save* refusal standing in for a *load* refusal. It now requires exactly three distinct refusal events with one before and two after the removal. With the guard restored the same child and verifier return 16/16.

**An incident I caused and fixed, not hidden.** The first bypass run deleted its own guard backup because the harness `clean()` did not whitelist it, leaving the source momentarily unprotected. The guard was restored from its exact known text, the focused regression re-passed, and `clean()` now preserves `bypass.json` and `guard.bak`.

**Where C180 stands.** Groups 1, 2 and 4 are met; group 3 is partly met — refusals leave the model and the file untouched and the accepted load publishes once, but the reached checkpoint read/validation fault *after* the explicit discard is not yet exercised. That fault, with whole-model equality and exact callable restoration before an identical retry, is the remaining start.
<!-- /re-report -->

<!-- re-start {"iteration": 1838, "iteration_id": "Iteration1838", "cycle_id": "RE-C180", "started_utc": "2026-11-07T23:04:25.25Z", "recorded_late": true, "note": "SECOND occurrence in C180: the harness work ran before the protocol begin step; the durable start is recorded now and the iteration is counted normally"} -->

<!-- re-report {"iteration": 1838, "iteration_id": "Iteration1838", "cycle_id": "RE-C180", "outcome": "completed", "body_sha256": "5abb18b4ea3d6ab72834ebdb82f5186cabec690fc602194396dce2b5d81d5148"} -->
**Accounting note.** The durable start marker for 1838 was recorded late — the SECOND occurrence in C180 — because the harness work ran before the protocol `begin` step. The start row was appended afterwards with `recorded_late: true` and the iteration is counted normally as a substantive start.

Iteration 1838 exercised the last unmet part of C180: a reached checkpoint-read failure AFTER the explicit discard.

**The fault targets the real consumed callable.** The observer replaces `placed_checkpoint.read_payload` — the reader `PlacedSession.resume` actually calls — and raises `placed_checkpoint.PlacedCheckpointError('injected checkpoint reader fault')` on its **first** call, using the product's own exception type so the terminal's refusal path handles it rather than a crash. It is placed after `restart` and `dismiss`, so it is never hidden behind the live-order guard.

**The guard provably consumes no checkpoint read.** The observer counts reader calls at every command boundary. Every boundary up to and including the one before `restart` shows `read_calls == 0`, and the whole child performs exactly **one** reader call — the faulted one. So the three order refusals (current Load, noncurrent Load, Save) refused before consumption, and the fault could not have been spent early.

**Lifecycle tail as observed.** `Restarted at l2_2_1 (110, 63); checkpoint file untouched` → `Refused: injected checkpoint reader fault; state unchanged.` → the **identical** `load` returns `Resumed committed: none.` The callable is restored inside the stdin readline that returns the retry line, i.e. before the product parses it, and the restore is asserted by identity (`placed_checkpoint`, `read_payload`, `same_object: true`) and by position, not merely by a succeeding retry.

**Equality.** The whole session snapshot at the boundary before the faulted load equals the snapshot at the retry read, and the path-keyed population — the 964-byte checkpoint, digest unchanged — is identical across the refusal.

**Verification:** 23 checks, 0 failures. **Two mutations, each disarming a different part:** removing the live-order guard leaves the child exiting 0 but fails four refusal checks; disarming the observer's restore leaves the child exiting 0 but fails `callable_restored_exactly`, `restore_precedes_the_identical_retry` and both equality checks. The second mutation also showed that `retry_succeeds_once_after_the_fault` does *not* discriminate, because the wrapper delegates after its one shot — recorded rather than glossed, and the reason the restore is asserted by identity and position.

Limits: PORT_ONLY lifecycle only — no native save/AI/LIFE semantics, no order persistence, no schema change; one injected read failure at one consumed callable is not a fault campaign; the observer asserts the model at the boundaries the product exposes, not an OS-wide audit.
<!-- /re-report -->

<!-- re-start {"iteration": 1839, "iteration_id": "Iteration1839", "cycle_id": "RE-C180", "started_utc": "2026-11-07T23:11:23.712332+00:00"} -->

<!-- re-report {"iteration": 1839, "iteration_id": "Iteration1839", "cycle_id": "RE-C180", "outcome": "completed", "body_sha256": "7fd69f7681ae20dc36a0f4d38a64a81fec7a143e41a24649a55ccfda60c49b2e"} -->
Iteration 1839 repaired the wrong-object observer defect the r2 review found, and found a second trap underneath it.

**The defect, accepted in full.** The observer bound `STATE['session'] = self` on every `PlacedSession` construction. `restart()` builds a sibling candidate and copies fields back into the live terminal, so after Restart the observer followed the **abandoned** candidate. That is exactly why the r1 proof showed `view 886` before both post-dismiss loads, `resumed: false` after a successful load, and an empty `policy_state` through the final fresh order — the "post-Restart model equality" was an equality of a candidate nobody was talking to.

**The obvious repair does not work, and that matters.** Patching `placed_terminal.PlacedTerminalSession.run` binds nothing here: `python -m replay.placed_terminal` executes a **separate `__main__` copy** of the module, so the patched class is not the running one. The symptom was unmistakable — 2 proof rows instead of 27, no command boundaries at all. The receiver is now located by walking the live frame chain for a `PlacedSession` instance, so binding follows the object actually executing the command loop regardless of module identity: **27 rows, every one `receiver_is_live=True`, one distinct receiver id for the whole child.**

**The live state is now truthful.** After Restart the boundary reports `has_orders: false`; the faulted load shows `read_calls: 1`; the boundary after the accepted load reports `resumed: true, has_orders: false`; and after the fresh authored order, `resumed: true, has_orders: true`. The r1 contradictions are gone on the object that actually answers commands — which is the specific evidence the review asked for.

**Envelope identity gaps closed in the same canonical run.** `run.py`, `verify.py` and the observer are pinned; the observer records its own path, byte count and sha256 in the summary so the effective second sink is identified rather than assumed; `CLI_PROOF_LOG` and `CLI_FILES` are inside the recorded environment; `ATOMIC_CONTROL_CASE` and `ZLATO2RE_TEST_MODE` are declared **unset** rather than defaulted; and the consumed derived inputs are inventoried (`RL_5`, 945 save rows, the pak data dir, and the ordinary `save` command as the checkpoint producer).

**Three mutations, each caught, each leaving the child at exit 0.** Guard bypass → 4 refusal checks fail. Restore disarm → restoration identity, its position and both equality checks fail. Wrong-object binding → the receiver, `resumed` and fresh-order checks fail. Completion cannot detect any of the three; only the observing checks can. Product regression: both order-checkpoint tests still pass with the guard intact.

Limits: PORT_ONLY lifecycle only, no product semantics changed, no native AI or order persistence; frame-walk binding is a test instrument, not a product contract; one injected read failure is not a fault campaign.
<!-- /re-report -->

<!-- re-start {"iteration": 1840, "iteration_id": "Iteration1840", "cycle_id": "RE-C180", "started_utc": "2026-11-07T23:19:55.470449+00:00"} -->

<!-- re-report {"iteration": 1840, "iteration_id": "Iteration1840", "cycle_id": "RE-C180", "outcome": "completed", "body_sha256": "c6e1ac53a3e45d8df86abbde05e005c2b07d150af6c85a09e0c3a7d53eddaead"} -->
Iteration 1840 closed the three gaps r3 named, and one of them exposed a further weakness in my own falsification.

**Snapshot completeness.** The snapshot now records **27 keys**, adding the four r3 named: `rows`, `counts`, `last_clear_header` and `trade_preview`. `_jsonable` gains a structural `set`/`frozenset` case emitting `{'type': ..., 'items': sorted([...])}`, so an evaluation input can no longer degrade to `repr`. The summary also states the **exclusions** explicitly: paks, the publish callable, imported modules and host-config path objects are not snapshotted because their identities are pinned in the manifest.

**Observing acceptance joined to the sequence.** `current_and_noncurrent_refusals_preserve_the_pair` compares the whole snapshot *and* the path-keyed files between each refusal boundary and the boundary after it, for both the current and noncurrent order. `sequence_is_resumed_then_fresh_order` asserts index order `restored < resumed < fresh-order` in the real boundary sequence, replacing the earlier any-row booleans. `observer_bound_to_the_live_receiver` no longer rests on self-comparison: it now requires that at least one boundary occurs **after a further construction** — restart building its sibling — while the receiver id is unchanged.

**Retained mutation evidence.** `mutations.py` runs each mutation and keeps uniquely named raw artifacts (`mutation-<name>.json` plus `mutation-<name>-child.out`, `-proof.jsonl`, `-verify.json`) with the instrument's original, mutated and restored identities; `clean()` now preserves `observe/` and every `mutation-` name. Results, each with the child still exiting 0: guard bypass **8** failures, restore disarm **5**, wrong-object binding **2** — all three restored byte-identically.

**The further weakness.** My first wrong-object mutation produced **zero** failures, because the frame-walk binding repaired the construction overwrite on the very next read. A mutation that does not reproduce the defect proves nothing, so it now applies **both** halves — bind at construction *and* stop the frame walk from correcting it — which reproduces the r1 defect and is caught by the receiver and sequence checks.

Canonical run is a **new identity** (PID 21492, exit 0, empty stderr, 31/31), the product is intact (guard present, both order-checkpoint tests pass), and 13 mutation artifacts are retained.

Limits: PORT_ONLY lifecycle only; no native save/AI/LIFE semantics, no order persistence, no schema change; frame-walk binding is a test instrument, not a product contract; three declared mutations are not a fault campaign.
<!-- /re-report -->
