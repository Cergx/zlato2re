<!-- re-reports {"cycle_id":"RE-C243","revision":2,"review_baseline":2014,"N":3} -->

# Active autonomous RE iteration reports

RE-C243 r2/G5/N3 — same quest-request close persistence outcome; revised approach.
Cycle baseline2013/review2014;cycle1/10;next2015;review by2017/before2018.
ONE completed2014 start/report below retained verbatim; no reset or cycle close.
R1 and pre-revision reports: reviews/archive/RE-C243/.
No new start before verified bridge/verify-revision and parent `revise` (NOT activate).
No closed-cycle reporter. Review: reviews/review-RE-C243-r1.md.
Use evidence801/803 native BT_DIARY writer/reader and numeric482/483 references;
decode exact keyed population in baseline+both pinned fixtures, then compare
QuestRegistrations/diary close consumer or record the exact decoded gap.
Review correction to the preserved report: literal road/opcode absence is NOT
numeric-registration absence; port checkpoint already persists quest/diary roots;
native .sav join, changed-word semantics and same-run pre-close comparator remain open.
Keep C239 refusals/C241 weekday-zero live-route join/C242 spans green.
No native acquisition/new speculative schema/span re-probe/debugger/memory scans/
heap reuse/panel chase/refusal weakening; project-root writes only.
STOP/mode/owner/roles unchanged; operator alone clears STOP.
No user-only blocker; optimization UNMEASURED;project_complete:false.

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
