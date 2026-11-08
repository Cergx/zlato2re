<!-- re-reports {"cycle_id":"RE-C182","revision":1,"review_baseline":1844,"N":3} -->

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
