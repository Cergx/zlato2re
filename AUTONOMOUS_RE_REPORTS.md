<!-- re-reports {"cycle_id":"RE-C181","revision":1,"review_baseline":1840,"N":3} -->

# Active autonomous RE iteration reports

RE-C181r1/G1/N3; baseline/review1840; cycle0/10, interval0/3, next1841/review by1843. Truthful read-only retained noncurrent ally-order diagnostics through ordinary party output, not order persistence or C180 reacceptance. Begin BEFORE substantive work; use a NEW run directory and preserve unique evidence before cleanup.

C180 genuinely CLOSED COMPLETED finalr3: all four original bounded groups supported; all five COMPLETED1836–1840 canonical starts/reports and BOTH recorded_late1837/1838 archived VERBATIM under reviews/archive/RE-C180/. Final interval1/2, five unused ceiling starts. PORT_ONLY Load-admission safety only; no native save/AI/LIFE/order persistence/C171 completion. See reviews/review-RE-C180-r3.md and closure/audit/reporter-inputs.json. Frozen accepted run must not be overwritten by its cleanup/mutation scripts.

Parent verifies authentic strategist bridge and ready reviews/transitions/RE-C180-r3-to-RE-C181.receipt.json via verify-transition, aligns sole STATE/NEXT preserving Iteration1840/history/lesson high-water, activates, and completes ONE verified acknowledged C180 @task report BEFORE1841. Pending review/reporting blocks new RE until settled. No new user gate.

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
