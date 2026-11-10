<!-- re-reports {"cycle_id":"RE-C189","revision":1,"review_baseline":1887,"N":3} -->

# Active autonomous RE iteration reports

RE-C189 r1/G3/N3 — exact technical-key lookup in the current trade resource preview. Baseline/review1887; no starts or reports yet. Next1888/review by1890 only after verified transition activation and acknowledged C188 reporting.

C188 CLOSED PARTIAL r1, three COMPLETED starts1885–1887 (3/10). Verbatim final plan, every start/report/correction and closure are preserved in reviews/archive/RE-C188/. Bounded owners labels/atomic readout/live recovery are supported; original independent full boundary-file population incomplete. No owners proof finalizer under C189.

BACKGROUND ONLY; desktop terminally paused. Mode/STOP/pause/owner/roles/standing authorization unchanged; only operator clears STOP. PORT_ONLY inventory RESOURCE, not stock/price/purchase. Project incomplete; optimization UNMEASURED.

<!-- re-start {"iteration": 1888, "iteration_id": "Iteration1888", "cycle_id": "RE-C189", "started_utc": "2026-11-10T00:02:24.136615+00:00"} -->

<!-- re-report {"iteration": 1888, "iteration_id": "Iteration1888", "cycle_id": "RE-C189", "outcome": "completed", "body_sha256": "1f5290d1ae4d20ec347b8b9c0d96a9a4f839f06b2652405b23c42c53770b7bbd"} -->
**Implemented the exact-key discovery consumer in the existing terminal.** `trade-find <technical-key>` now reuses the current person-bound trade preview and prints every source row whose packaged technical id exactly equals the case-sensitive argument. Each match keeps its original global 1-based ordinal, reference, packaged name and raw tuple; duplicate ids are separate rows. The complete response is prepared before the first byte. Missing/extra arguments, no current preview and failure preparation refuse by name; a valid unmatched key prints an explicit `matches: 0` body, distinct from no-preview refusal. No prefix/casefold/fuzzy matching, deduplication, implicit selection, preview mutation or new parser was added. Help and `replay/README.md` document the command.

**Measured source binding.** The ordinary `l2_1` offer at (233,155) from `L2_1.P55_Korchma_Trader1` still binds `scripts\inventory\inv009_armor_trader.inv`: 417 source rows; `MON_1_0_1` occurs 15 times at source ordinals 1..15 with reference 812 and distinct raw tuples (`[1] 1,10,100,500,1000`; `[15] 36,100,100,11565,23130`); `MAT_1_15_1` is row 417, reference 436. `trade-find MON_1_0_1` printed `matches: 15 of 417` with all 15 ordinals; `trade-find MAT_1_15_1` printed `matches: 1 of 417` with `[417]`; `mon_1_0_1`, `MON_1_0` and `NOPE` printed the explicit no-match body; pre-preview and malformed forms refused. A preparation failure left the output empty, and the lookup left the preview and session snapshot unchanged.

**Tests.** Four focused `trade-find` tests passed; the full `tests.test_placed_terminal` suite ran **166 tests OK in 414.705 s**. No held consumer/fault trial or final verifier was claimed in this iteration; 1889 owns that, and 1890 only encountered integration. PORT_ONLY; no native stock/price/purchase/gameplay claim; optimization UNMEASURED. Desktop remains terminally paused.
<!-- /re-report -->

<!-- re-start {"iteration": 1889, "iteration_id": "Iteration1889", "cycle_id": "RE-C189", "started_utc": "2026-11-10T00:18:49.379822+00:00"} -->

<!-- re-report {"iteration": 1889, "iteration_id": "Iteration1889", "cycle_id": "RE-C189", "outcome": "completed", "body_sha256": "9dff878883851f2c566c292681e10bab907b1957a39777a31ae5160eb9f85682"} -->
**Held ordinary consumer for `trade-find`.** One child (pid21608, exit0) opened the real `l2_1` offer at (233,155), `trade-find`-queried before any preview (named refusal), then after `4293` queried `MON_1_0_1` and `MAT_1_15_1`, inspected rows 1/15/417/1, repeated the money query, exercised the casefold no-match and both malformed forms, hit one real preparation fault, retried the identical query in the same child, retired the preview through ordinary `open`+`2661`, confirmed the no-preview refusal, and reoffered with `open`+`4293` for a control query. Four successful money bodies are byte-identical; the complete body carries all 15 source ordinals 1..15 and their distinct raw tuples; `MAT_1_15_1` resolves [417] ref436; repeated `trade-row 1` is identical. Every lookup/detail/refusal boundary pair is model/receiver/file identical.

**Fault and retirement.** After the complete 15-row response was prepared, the shim restored the exact real `trade_find_lines` and raised before any byte was written; the named refusal appeared with no success fragment; the identical retry and later control body equal the fault-free first body. The fault witness records 19 prepared lines, 15 matches, the actual first/last row, and the prepared-body digest; the same child identity joins all rows. Ordinary retirement cleared the preview (`2661` → `closed_without_page`), the next query refused no-preview, and reoffer restored the same 417 rows.

**Finite proof.** Verifier pinned before the child (`c6edc349…`), exact 33-path consumed file set and 43 launch pins, shape validation before access, and **15/15** checks. Nine named artifact/record mutations all bite: wrong name/tuple/global-ordinal, omitted duplicate, wrong retry, partial publication, missing restoration, retired-preview leak and wrong live-preview row. They are predicate witnesses, not live defect trials. The held child is the only live consumer trial. `contracts_probe.py` 9/9. The prior 1888 full suite remains 166 OK. PORT_ONLY; no native stock/price/purchase/ownership/gameplay claim; desktop paused; optimization UNMEASURED.
<!-- /re-report -->
