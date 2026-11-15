<!-- re-reports {"cycle_id":"RE-C243","revision":3,"review_baseline":2015,"N":3} -->

# Active autonomous RE iteration reports

RE-C243 r3/G5/N3 — same quest-request close persistence outcome.
Cycle baseline2013/review2015;cycle2/10;next2016;review by2018/before2019.
TWO completed2014–2015 starts/reports below retained verbatim; NO reset.
R2 plan/pre-revision reports: reviews/archive/RE-C243/.
No new start before verified bridge/verify-revision and parent revise, NOT activate.
No closed-cycle reporter. Review: reviews/review-RE-C243-r2.md.
Review correction to preserved2015: numeric prefixes are valid, but root+4
is a stored child count under the existing serializer, not pending child1.
The saved root group is distinct from pending requests; -1 absence among two
selected second dwords does NOT prove missing native root or consumer defect.
The trailing pending count is unasserted; prefix tests do not prove an exhaustive
only-date/pointer differential. Apply existing nested/pending framing, then
compare actual consumed farewell root/children/pending state. Keep opaque bytes
opaque, same-run pre-close comparator/full terminal suite explicitly open.
Keep C239 refusals/C241 weekday-zero join/C242 spans green; PORT_ONLY.
No native acquisition/new schema/source-string census/debugger/text scans/
heap reuse/panel chase/refusal weakening. Project-root writes only.
STOP/mode/owner/roles unchanged. No user-only blocker; optimization UNMEASURED.
project_complete:false;acceptance_met:false;cycle_closed:false.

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
