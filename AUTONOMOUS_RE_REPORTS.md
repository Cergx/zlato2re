<!-- re-reports {"cycle_id":"RE-C184","revision":1,"review_baseline":1854,"N":4} -->

# Active autonomous RE iteration reports

RE-C184r1/G5/N4; baseline/review1854; cycle0/10, interval0/4, next1855/review by1858. New supported named-member order/flag checkpoint persistence is PLANNED, NOT delivered: ordinary Save/Load and distinct fresh-reader continuation with current and inactive retained orders. C176/C181 source-backed order producer/readout reused; C180's unrepresentable-order refusal remains valid for incapable profiles. Strict schema/input/closed-state validation is required for new bytes, not retroactive C171/C172 acceptance.

C183 genuinely CLOSED COMPLETED finalr3: all four ORIGINAL bounded20-row/21-page/trade-page groups accepted. Four COMPLETED1851–1854 starts/reports and final plan archived VERBATIM under reviews/archive/RE-C183/; cycle4/10, final interval1/1, six unused ceiling starts. CanonicalPID8176/exit0/empty stderr; actual prepared-page2 witness, exact callable restoration BEFORE identical next-command retry, no partial page. Independent seven full page-body/134 row/three detail joins,14 equal immediate read pairs/21 boundaries/31 fields/seven receivers/eleven files, full retry/final control bodies and40 current hashes. Retained39/39; healthy witness/restoration/sink mutations fail1/1/4; earlier empty-list crash15 failures retained honestly.132-test1853 floor reported, not reviewer-rerun.

Historical1851/1852 substituted50/9/page and1853 entry-fault overstatement remain in canonical reports with explicit later corrections. Launcher environment inherited, not independently child-resolved; resource/save pins_after reuse cached digests, supplemented by reviewer fresh hashes. Raw UTF-8 bytes and CRLF decoded-character counts are distinct from verifier normalized-character counts. Resource-only PORT_ONLY, not merchant stock/quantity/price/commerce/native parity/stream-write atomicity or measured optimization.

Parent verifies authentic strategist bridge and ready reviews/transitions/RE-C183-r3-to-RE-C184.receipt.json via verify-transition, aligns sole STATE/NEXT preserving Iteration1854/history/lesson high-water, activates, then completes ONE verified acknowledged C183 reporter using reviews/archive/RE-C183/reporter-inputs.json with fresh parent-sampled recorded_utc BEFORE1855. This reset is not activation. Pending review/transition/reporting blocks RE. Begin BEFORE substantive work.

BACKGROUND ONLY; desktop terminally paused. No Tk/Tcl/game/DXWnd/focus/input/capture/native-memory/debugger/audio/retry/new driver. Mode/STOP/pause/owner/roles/authorization unchanged. All deferred verdicts unchanged; whole project incomplete; optimization UNMEASURED; no user-only prerequisite.

<!-- re-start {"iteration": 1855, "iteration_id": "Iteration1855", "cycle_id": "RE-C184", "started_utc": "2026-11-08T04:04:35.214897+00:00"} -->

<!-- re-report {"iteration": 1855, "iteration_id": "Iteration1855", "cycle_id": "RE-C184", "outcome": "completed", "body_sha256": "105c92f7721b90d356cc1bdfc85b2334ea13a9c544bc4755bf341fd641af35bb"} -->
Iteration 1855 adds the persistence capability the C184 task names: the companion checkpoint now represents the stored ally orders and flags, so Save writes them and Load installs them.

**Schema 8 adds one bounded block.** `orders` is an ordered list of rows carrying **exactly** `person`, `policy_code` and `state_flag` — nothing else, so the file cannot smuggle an unbounded actor blob. Each person appears at most once, each value is an unsigned 32-bit integer (never a bool), rows are sorted by person, and on load every person must be an **admitted member**. A malformed row, a duplicate person, an out-of-range value or an unknown person is refused.

**Save writes, Load installs.** The companion profile no longer refuses an order-bearing checkpoint: it writes the rows from the live stored map, and `resume` installs the file's rows into a fresh session, which then shows the order and the native-backed readback (`policy_code 0`, `state_flag 1`, decision `FLEE`). Loading a clean file over a live order-bearing session **replaces** the live map with the file's state instead of refusing — the file now represents this state, so refusing would be wrong. `restart` still clears the live map and leaves the file untouched.

**The refusal is retained where it is still true.** The owner and journey profiles cannot represent orders, so an order-bearing save there still refuses with `the checkpoint schema does not represent stored ally orders` and writes no file. A stored policy with no integer state flag refuses rather than fabricating one.

**Tests.** Three tests were added (round trip with a fresh session, the retained non-companion refusal, and the non-admitted-person tamper refusal); three C180-era tests that pinned the old refusal were **replaced** with tests of the new contract — the refusal was the recorded defect this cycle exists to fix, so those tests pinned the defect rather than a requirement; and the boundary/document agreement test now asserts schema 8 with an empty `orders` block for its route. The retained noncurrent order is covered too: after the authored removal the roster is empty, the retained order is still persisted, and a fresh session resumes with the empty roster plus that order.

Limits: the schema carries the stored policy code and state flag only — not native actor identity, AI, proximity or timing; no purchase, sale, price, stock or native commerce claim; the owner and journey profiles still refuse order-bearing saves; PORT_ONLY, desktop paused, no optimization claim.
<!-- /re-report -->

<!-- re-start {"iteration": 1856, "iteration_id": "Iteration1856", "cycle_id": "RE-C184", "started_utc": "2026-11-08T04:20:17.707265+00:00"} -->

<!-- re-report {"iteration": 1856, "iteration_id": "Iteration1856", "cycle_id": "RE-C184", "outcome": "completed", "body_sha256": "0efd1dacb453b7958b86aeb62af97f7b557608689656c68f69ba38f0b6542254"} -->
Iteration 1856 proves the schema-8 capability across a real process boundary — and records one boundary rather than papering over it.

**Writer process.** `python -m replay.placed_terminal --level l2_2_1` with `4391 / 4462 / 568 / save <path> / quit` exits 0 with empty stderr and writes 1044 bytes: schema 8, roster `["L2_1.P143_Zemfira"]`, and one order row `{person: L2_1.P143_Zemfira, policy_code: 0, state_flag: 1}`.

**Reader process, separate OS process.** `--resume-checkpoint <path>` with `party / quit` exits 0 and prints `1. L2_1.P143_Zemfira`, `companions: 1`, and `policy L2_1.P143_Zemfira: code=0 name=CMD_ALLY_DO_NOT_FIGHT flag=1 readback=NO_POLICY decision=FLEE`. The stored order came from the file alone.

**Strict refusal across the boundary.** The same reader invocation on a copy whose order names `L2_1.P999_Not_A_Member` exits **2** with `Placed terminal refused resume: a companion order names 'L2_1.P999_Not_A_Member', which is not an admitted member`, and publishes nothing — no fallback to a fresh page.

**The noncurrent order persists.** The authored removal route (`open / 6645 / 900 / save`) produces a document with `party: []`, `party_result: 3.0` and the retained order row, which is exactly the state C184 needed to represent.

**One boundary is recorded instead of hidden.** After a resume the reader runs its ordinary startup, which opens the target page; that page carries its own ally/party effects and re-admits the roster from the packaged source, so the readout after startup reflects the packaged page rather than the file's roster. Rewriting `open()`'s admission to prefer the file would put the C176/C181-accepted routes at risk for no demonstrated defect, so it is recorded as a boundary: the stored order and flag do survive the resume and read back correctly, and the retained file itself carries `party: []`.

Limits: no product change and no new test in this iteration — it is retained cross-process acceptance of the 1855 schema; the roster-on-startup behaviour above is documented, not fixed; no native AI or commerce claim; PORT_ONLY, desktop paused.
<!-- /re-report -->
