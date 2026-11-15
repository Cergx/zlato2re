<!-- re-reports {"cycle_id":"RE-C243","revision":4,"review_baseline":2016,"N":3} -->

# Active autonomous RE iteration reports

RE-C243 r4/G5/N3 — same quest-request close persistence outcome.
Cycle baseline2013/review2016;cycle3/10;next2017;review by2019/before2020.
THREE completed2014–2016 starts/reports below retained verbatim; NO reset.
R3 plan/pre-revision reports: reviews/archive/RE-C243/.
No new start before verified bridge/verify-revision and parent revise, NOT activate.
No closed-cycle reporter. Review: reviews/review-RE-C243-r3.md.
R3 correctly pins grouped root482/child_count1/child483/pending0 with exact closure.
2015 child1/missing-root inference is superseded; numeric raw prefixes remain.
2014 literal/opcode absence did not prove numeric registration absence.
2016 consumer test stops at emitted request keys; it does NOT consume that actual
batch or install diary state. Generic hardcoded-batch coverage is separate.
Complete one comparison: actual farewell-emitted batch -> existing enqueue/consume/
diary conversion -> normalized supported native fields and localized row.
Record terminal request-only versus converted/installed distinction honestly.
No product discrepancy or native close timing is proved. Prefix comparisons
do not prove exhaustive only-date/pointer changes. Same-run pre-close, opaque/
unpinned fields and full terminal suite remain open. Keep C239/C241/C242 green.
No native acquisition/F5/menu-save/debugger/text scans/heap reuse/panel chase/
broad census/new schema/standalone inspector/speculative production diary wiring.
Project-root writes only; STOP/mode/owner/roles unchanged; no user-only blocker.
Optimization UNMEASURED;PORT_ONLY;project_complete:false;
acceptance_met:false;cycle_closed:false.

<!-- re-start {"iteration": 2014, "iteration_id": "Iteration2014", "cycle_id": "RE-C243", "started_utc": "2026-11-15T09:59:34.551225+00:00"} -->

<!-- re-report {"iteration": 2014, "iteration_id": "Iteration2014", "cycle_id": "RE-C243", "outcome": "completed", "body_sha256": "ebe35719161a282f662df8f8690424c40956debc36b3b462ef578e27e7f38e0f"} -->
# Iteration2014 — quest surface is diary words, not request IDs (completed)

Pinned exact world spans in all three files: `BT_DIARY` at836621 length188, `BT_HSTRY` at836821 length384, `BT_HERO` at837217.

Both post-close saves change two four-word diary blocks at odd spans: 2005 (6,28,2,280)→(7,45,34,620); 2006 →(7,48,53,640), at offsets836677/681/685/689 and the duplicate block836773/777/781/785. `BT_HSTRY` is byte-identical to baseline. Two pointer-like dwords also differ. No `road` string and no quest command IDs `0x07000004`/`0x07000001` appear; the only quest-named BT_VARS row is the already-pinned MainQuest.

The port QuestRegistrations road/road_1 requests are memory-only and have no decoded save counterpart. No existing decoder maps the changed diary words to quest registrations, so the exact observed gap is recorded: diary clock/timestamp-like words differ, but no quest-request identity is present in the readable save surface. No product change, no new decoder.

Tests: diary surface3/3 in0.038s; C242+C239 regressions8/8 in0.445s; existing save suite31/31 in1.657s. Falsification ledger: diary word semantics undecoded, no native request IDs, full terminal suite incomplete. PORT_ONLY; optimization UNMEASURED.
<!-- /re-report -->

<!-- re-start {"iteration": 2015, "iteration_id": "Iteration2015", "cycle_id": "RE-C243", "started_utc": "2026-11-15T10:08:32.009125+00:00"} -->

<!-- re-report {"iteration": 2015, "iteration_id": "Iteration2015", "cycle_id": "RE-C243", "outcome": "completed", "body_sha256": "4c8de5fc985b2426bfbd27bd7072a5fc806573c3269b7882c5618956107af356"} -->
# Iteration2015 — keyed diary population decoded (completed)

The BT_DIARY body begins at world836633 (length188): an 8-byte header `[1,2]`, two 88-byte records at body offsets8 and96, and a 4-byte tail.

- record0: key482, child1, value0, flag1;
- record1: key482, child483, value0, flag0xffffffff.

Numeric keys482/483 resolve to `road`/`road_1`; key483 **is present**, so the r1 literal-string test was not evidence of absent registrations. The two-record population is identical in baseline and both post-close saves; only date/pointer regions differ.

Bounded discrepancy: the native population has children `[1,483]` for key482 and no root sentinel child=-1 record. The port close path queues root482 child=-1 plus stage482/483. Stage483 matches a native record; the root request has no counterpart in this BT_DIARY population. Exact observed gap: root state may live outside this population or in an undecoded field; no mapping invented.

Tests: keyed3/3 in0.032s; combined diary/C242/C239 14/14 in0.484s; existing save suite31/31 in1.737s. Falsification ledger: root child=-1 location unresolved, record0 child1 semantics undecoded, date/pointer regions unnamed, full terminal suite incomplete. PORT_ONLY; optimization UNMEASURED.
<!-- /re-report -->

<!-- re-start {"iteration": 2016, "iteration_id": "Iteration2016", "cycle_id": "RE-C243", "started_utc": "2026-11-15T10:16:44.958454+00:00"} -->

<!-- re-report {"iteration": 2016, "iteration_id": "Iteration2016", "cycle_id": "RE-C243", "outcome": "completed", "body_sha256": "298e0b764f20dc8b23ea487ca654bd723d03d3a3a88a3f5f679f69b4ffd2835f"} -->
# Iteration2016 — stored root group matches the port close keys (completed)

BT_DIARY body at836633 (188 bytes): outer group count1, group record count2. The root header at836645 is key482 with **child count1** (word+4), not a child key. The one child record at836733 is key482/child483; the trailing pending count is0. This framing matches the reader contract `outer count → per-group [record count][records] → pending count`.

Correction: 2015 interpreted root word+4 as child1 and inferred a missing root from the absent `-1` sentinel. The root is represented by the stored header; the child is483. Evidence2015 now carries this correction.

Port farewell close requests resolve `road`→482 and `road_1`→483 and are ordered root road then stage road/road_1. The stored native root482 has exactly one child483, so the keyed identity/structure agrees with the port consumer. Baseline and both post-close fixtures carry the same root/child; only date/pointer regions differ. The remaining gap is timing: baseline is not a same-run pre-close state, so no close delta can be inferred.

Tests: root group4/4 in1.880s; diary surface+C242+C239 11/11 in0.467s; existing save suite31/31 in1.641s. No product change. Falsification ledger: no same-run pre-close state, opaque date/pointer bytes, full terminal suite incomplete. PORT_ONLY; optimization UNMEASURED.
<!-- /re-report -->

<!-- re-start {"iteration": 2017, "iteration_id": "Iteration2017", "cycle_id": "RE-C243", "started_utc": "2026-11-15T10:24:08.294880+00:00"} -->

<!-- re-report {"iteration": 2017, "iteration_id": "Iteration2017", "cycle_id": "RE-C243", "outcome": "completed", "body_sha256": "766d2c1412a1a793c5fb3d08ca208bb9fd1744fdd13144dfa561e6406c83eb4e"} -->
# Iteration2017 — consumed diary root matches stored child (completed)

The actual port close consumer now completes the chain: farewell close requests → `QuestRegistrations.enqueue` (road482 root, road_1 483 stage) → `drain_calculated_quest_registrations` → `DiaryRegistrations` roots. The consumed root482 has `children=(483,)` and `completed_children=()`, matching the stored native BT_DIARY root header (key482, child count1) and child record (482→483). Pending count is0.

The stored group is identical in baseline and both post-close fixtures; only date/pointer regions differ. No bounded keyed/consumer discrepancy remains. The exact remaining gap is timing: baseline is not a same-run pre-close state, so no close delta can be inferred.

New test5/5 in3.902s. No product change, no new decoder/schema, no native acquisition. Falsification ledger: no same-run pre-close state, opaque date/pointer fields, full terminal suite incomplete. PORT_ONLY; optimization UNMEASURED.
<!-- /re-report -->
