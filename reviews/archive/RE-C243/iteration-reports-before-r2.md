<!-- re-reports {"cycle_id":"RE-C243","revision":1,"review_baseline":2013,"N":3} -->

# Active autonomous RE iteration reports

RE-C243 r1/G5/N3 — quest-request close persistence differential on pinned fixtures.
Baseline/review2013;cycle0/10;next2014;review by2016/before2017.
RE-C242 CLOSED COMPLETED; start2013/canonical report
preserved verbatim in reviews/archive/RE-C242/iteration-reports.md.
No substantive work before verified activation and ONE acknowledged C242 reporter.
Quest-persistence surface from both pinned fixtures
vs baseline with exact spans; one bounded discrepancy
to QuestRegistrations/diary or the exact observed gap;
affected-scope plus existing save tests with
C239/C241/C242 green.
No native acquisition of any kind, no new schema beyond
a named exact-span decoder repair on proven parse
failure, no C242 span re-probing, no debugger
attach/INT3, no memory text scan, no raw heap-address
reuse, no panel chase, no refusal weakening.
Project-root writes only; STOP/mode/owner/roles unchanged; only the operator clears STOP.
No user-only blocker; optimization UNMEASURED;project_complete:false.

<!-- re-start {"iteration": 2014, "iteration_id": "Iteration2014", "cycle_id": "RE-C243", "started_utc": "2026-11-15T09:59:34.551225+00:00"} -->

<!-- re-report {"iteration": 2014, "iteration_id": "Iteration2014", "cycle_id": "RE-C243", "outcome": "completed", "body_sha256": "ebe35719161a282f662df8f8690424c40956debc36b3b462ef578e27e7f38e0f"} -->
# Iteration2014 — quest surface is diary words, not request IDs (completed)

Pinned exact world spans in all three files: `BT_DIARY` at836621 length188, `BT_HSTRY` at836821 length384, `BT_HERO` at837217.

Both post-close saves change two four-word diary blocks at odd spans: 2005 (6,28,2,280)→(7,45,34,620); 2006 →(7,48,53,640), at offsets836677/681/685/689 and the duplicate block836773/777/781/785. `BT_HSTRY` is byte-identical to baseline. Two pointer-like dwords also differ. No `road` string and no quest command IDs `0x07000004`/`0x07000001` appear; the only quest-named BT_VARS row is the already-pinned MainQuest.

The port QuestRegistrations road/road_1 requests are memory-only and have no decoded save counterpart. No existing decoder maps the changed diary words to quest registrations, so the exact observed gap is recorded: diary clock/timestamp-like words differ, but no quest-request identity is present in the readable save surface. No product change, no new decoder.

Tests: diary surface3/3 in0.038s; C242+C239 regressions8/8 in0.445s; existing save suite31/31 in1.657s. Falsification ledger: diary word semantics undecoded, no native request IDs, full terminal suite incomplete. PORT_ONLY; optimization UNMEASURED.
<!-- /re-report -->
