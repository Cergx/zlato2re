<!-- re-reports {"cycle_id":"RE-C181","revision":2,"review_baseline":1842,"N":3} -->

# Active autonomous RE iteration reports

RE-C181r2/G1/N3; baseline1840/review1842; preserve COMPLETED1841–1842, cycle2/10, interval0/3, next1843/review by1845. R1 review extend_budget, acceptance_met:false, cycle_closed:false; narrow diagnostic output demonstrated, original joined lifecycle/read-only fault/installed-child-sink envelope still partial. Same outcome and four original acceptance groups; no reset/reporter. Begin BEFORE substantive work; preserve unique evidence before cleanup.

C180 genuinely CLOSED COMPLETED finalr3: all four original bounded groups supported; all five COMPLETED1836–1840 canonical starts/reports and BOTH recorded_late1837/1838 archived VERBATIM under reviews/archive/RE-C180/. Final interval1/2, five unused ceiling starts. PORT_ONLY Load-admission safety only; no native save/AI/LIFE/order persistence/C171 completion. See reviews/review-RE-C180-r3.md and closure/audit/reporter-inputs.json. Frozen accepted run must not be overwritten by its cleanup/mutation scripts.

Parent verifies authentic strategist bridge and ready reviews/transitions/RE-C181-r1-to-r2.json via verify-revision, aligns sole STATE/NEXT preserving Iteration1842/history/lesson high-water, and applies revise (NOT activate). C180 reporting is already acknowledged. Pending review blocks new RE until settled; no closed-cycle reporter or new user gate.

BACKGROUND ONLY; desktop terminally paused; STOP/mode/pause/owner/roles/standing authorization unchanged. No Tk/Tcl/game/DXWnd/focus/input/capture/native-memory/debugger/audio/retry/new driver. All deferred verdicts unchanged; project incomplete; optimization UNMEASURED; no user-only prerequisite.

<!-- re-start {"iteration": 1841, "iteration_id": "Iteration1841", "cycle_id": "RE-C181", "started_utc": "2026-11-07T23:31:44.051368+00:00"} -->

<!-- re-report {"iteration": 1841, "iteration_id": "Iteration1841", "cycle_id": "RE-C181", "outcome": "completed", "body_sha256": "2c86a9b1d1c35dc40775cf0b9a07d1954cc7d434ffd005a117b057e0b9ba3976"} -->
Iteration 1841 delivered C181's outcome: a stored ally order that survives for a removed member is now visible to the player as an explicitly noncurrent diagnostic.

**The gap was real.** `party_readout()` and `print_party` enumerated current members only, so after the authored removal the transcript showed `members: (none)` and no policy line at all — even though the stored order was still there and Save/Load correctly refused it. The player had no way to see why saving was blocked.

**What it prints now.** With a current order nothing changes. After the authored removal `6645`/`900` the roster still reports `members: (none)`, `companions: 0`, `total including Hero: 1`, and a labelled block follows:

```
  retained orders (noncurrent, inactive; NOT an active companion and NOT counted above):
    L2_1.P143_Zemfira: code=0 flag=1 active=no
```

No `decision=` line is printed for a retained order, because nothing is active — the model does not invent a combat decision for a member who is not in the roster. `party_readout()` exposes the same records as `retained` with `active: False`.

**Read-only is enforced by the test, not just asserted.** The regression asserts `retained == []` before the removal, the exact retained record after it, that the roster counts exclude it, that no `decision=` appears, and that the stored map is **unchanged** (`{'policies': {'L2_1.P143_Zemfira': 0}, 'flags': {...: 1}}`) with `has_orders()` still true — so reading the diagnostic neither clears nor migrates an order.

**Verification:** the new test passes, the full `tests.test_placed_terminal` module ran **118 tests OK** (274.1 s), the floor moved 117 → 118, and `replay/README.md` documents the block and its meaning.

Limits: read-only diagnostics only — nothing is cleared, migrated, activated or persisted and the schema is untouched; no native AI/LIFE/target semantics are claimed for a retained order; the roster authority remains the packaged admission.
<!-- /re-report -->

<!-- re-start {"iteration": 1842, "iteration_id": "Iteration1842", "cycle_id": "RE-C181", "started_utc": "2026-11-07T23:38:08.204543+00:00"} -->

<!-- re-report {"iteration": 1842, "iteration_id": "Iteration1842", "cycle_id": "RE-C181", "outcome": "completed", "body_sha256": "978d4e90dd532c6568820867029414c0c05b5a78d39cc08a683d4c32784f871c"} -->
Iteration 1842 proved the retained-order diagnostic through the real terminal, in a fresh run directory so the accepted C180 artifacts were never touched.

**What the player sees, in order.** With a current authored order, `party` prints the roster and the policy line and **no** retained block. After the authored removal `6645`/`900` the roster reads `members: (none)`, `companions: 0`, `total including Hero: 1`, and then:

```
  retained orders (noncurrent, inactive; NOT an active companion and NOT counted above):
    L2_1.P143_Zemfira: code=0 flag=1 active=no
```

No `decision=` appears for the retained order. After `restart` the roster is re-admitted, the policy reads `code=None`, and the retained block is gone — the order was discarded by the explicit action, not hidden by the readout.

**Verification:** 11 checks, 0 failures, on a child with exit 0, empty stderr, byte-stable pins (product/paks/saves/sink/harness/config), a 964-byte checkpoint and **0** desktop attempts against a live after-run failing-sink control.

**A mutation that first proved nothing.** I replaced the retained comprehension with `[] or [...]` — which is a no-op in Python — and the verifier dutifully reported 0 failures. Rather than reinterpret that as robustness, I rewrote the mutation to replace the comprehension with an empty list: **3 checks then failed** (`retained_present_after_the_removal`, `roster_excludes_the_retained_order`, `no_decision_claimed_for_a_retained_order`), the product was restored byte-identically, and the canonical run plus unit test reconfirmed 11/11 and OK.

Limits: read-only diagnostics only; no native AI/LIFE/target semantics for a retained order and no active-companion claim; one mutation over the retained projection, not a campaign.
<!-- /re-report -->

<!-- re-start {"iteration": 1843, "iteration_id": "Iteration1843", "cycle_id": "RE-C181", "started_utc": "2026-11-07T23:44:10.906947+00:00"} -->

<!-- re-report {"iteration": 1843, "iteration_id": "Iteration1843", "cycle_id": "RE-C181", "outcome": "completed", "body_sha256": "8789066fe01888ed4242d861b25800167cf1f81363c8ed59df3d0322ee02232a"} -->
Iteration 1843 reproduced two real defects in the readout path and fixed both.

**A supported readout fault escaped the whole command loop.** Raising `ValueError`, `KeyError` or even the product's own `PlacedSessionRefused` from `party_readout` propagated out of `print_party` **and out of `run()`** — the child would have died with a traceback, while every other command already had a refusal channel. The `party` dispatch now refuses at the boundary: the product's own exception prints `Refused: <error>; state unchanged.`, and `OSError`/`ValueError`/`KeyError` print `Refused: party readout failed: <error>; state unchanged.` After the fix each type refuses twice across two `party` commands, the loop survives and exits 0, and normal output is unchanged.

**Stored orders disappeared when membership was unavailable.** `party_readout` returned before consulting the stored map whenever `party is None`, so an order that still blocked Save/Load vanished from the readout. The edge is reachable through a **supported transition**: the authored order at `l2_2_1`/(110,63) survives `travel_to('L2_1')`, a packaged level with no roster authority. The readout now returns `membership: 'unavailable'` plus the retained records, and the terminal prints `retained orders (membership unavailable, inactive; NOT an active companion and NOT counted above):` with `L2_1.P143_Zemfira: code=0 flag=1 active=no`. An unknown roster is therefore never shown as empty, and the blocking order stays visible.

**Verification.** Both behaviours were reproduced before their fixes, so neither new test is vacuous; they pass now. The full module ran **120 tests OK** (277.9 s), the floor moved 118 → 120, and `replay/README.md` documents both surfaces.

**Still open for the cycle:** a joined ordinary lifecycle that also exercises Save/Load refusals while ordered, repeated retained reads, the same valid Load after Restart and a fresh post-Load order; a C181-owned observer and launcher with its own pins, sink installation and live-receiver binding; and a reached readout fault in that run with whole-model/file pairs, exact restoration before the identical retry and a live failing-sink control.

Limits: read-only diagnostics and boundary refusal only; nothing is cleared, migrated, activated or persisted; the refusal reports the error text without classifying or retrying; no native AI/LIFE/target semantics are claimed.
<!-- /re-report -->

<!-- re-start {"iteration": 1844, "iteration_id": "Iteration1844", "cycle_id": "RE-C181", "started_utc": "2026-11-07T23:51:58.637844+00:00"} -->

<!-- re-report {"iteration": 1844, "iteration_id": "Iteration1844", "cycle_id": "RE-C181", "outcome": "completed", "body_sha256": "9f61d0ee62ef0fcce7e20161b2b4beca347e6da9955f206cdf9d2b3646475fc4"} -->
Iteration 1844 delivered the joined lifecycle the review asked for, with a C181-owned observer instead of the copied one.

**One ordinary child, the whole route.** `save` writes 964 bytes; the authored order `4391`/`4462`/`568` installs a current order and `party` prints the roster with **no** retained block; `load` is refused; a repeated `party` gives the same readout; the authored removal `6645`/`900` empties the roster and prints the retained block with `L2_1.P143_Zemfira: code=0 flag=1 active=no`; a **second** `party` prints a byte-identical block; `load` and `save` are both refused for the retained order; `restart` discards; the next `party` hits the injected readout fault and refuses by name; the **identical** `party` prints the diagnostics; the same `load` then reports `Resumed committed: none.`; the restored roster is order-free; and ordinary dialogue installs a fresh order before a clean quit.

**The fault is placed where it belongs.** It targets the real consumed `PlacedSession.party_readout` and is armed only when the explicit `Restart` completes, so no pre-restart readout can consume it — no boundary before the restart records `fault_consumed`, and exactly one fault line appears, after it. The exact callable is restored inside the stdin readline that returns the retry, asserted by identity (`same_object: true`) and position.

**The envelope is real this time.** The child runs with `PYTHONPATH` pointing at the observer that joins the C163 sink, so `sink_installed` is `True` with a null error and the empty attempt log is abstention evidence rather than missing instrumentation. Pins name **this** run's `run.py`, `verify.py` and observer; the selected environment includes `PYTHONPATH`, `CLI_PROOF_LOG` and `CLI_FILES` with declared unset keys; derived inputs are inventoried.

**Verification and falsification.** 20 checks, 0 failures. Two retained mutations: disarming the arming step fails 6 checks (including the fault being named once and the retry), and skipping the restore fails 4 (identity, position and both equality checks). Both restored the observer byte-identically; the canonical run was regenerated to 20/20 afterwards.

Limits: read-only diagnostics and boundary refusal only; one injected readout failure at one consumed callable is not a fault campaign; PORT_ONLY with no native AI/LIFE/target semantics.
<!-- /re-report -->
