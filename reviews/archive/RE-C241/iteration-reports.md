<!-- re-reports {"cycle_id":"RE-C241","revision":1,"review_baseline":2011,"N":3} -->

# Active autonomous RE iteration reports

RE-C241 r1/G5/N3 — minimal day0 header relaxation with named live consumer.
Baseline/review2011;cycle0/10;next2012;review by2014/before2015.
RE-C240 CLOSED COMPLETED; starts2010–2011/canonical reports
preserved verbatim in reviews/archive/RE-C240/iteration-reports.md.
No substantive work before verified activation and ONE acknowledged C240 reporter.
Both native post fixtures GREEN through the live route with every
C239 refusal intact; affected-scope plus existing save tests.
No native acquisition of any kind, no new schema beyond the
day0 join, no debugger attach/INT3, no memory text scan, no raw
heap-address reuse, no panel chase, no refusal weakening.
Project-root writes only; STOP/mode/owner/roles unchanged; only the operator clears STOP.
No user-only blocker; optimization UNMEASURED;project_complete:false.

<!-- re-start {"iteration": 2012, "iteration_id": "Iteration2012", "cycle_id": "RE-C241", "started_utc": "2026-11-15T09:00:20.392683+00:00"} -->

<!-- re-report {"iteration": 2012, "iteration_id": "Iteration2012", "cycle_id": "RE-C241", "outcome": "completed", "body_sha256": "f0c9e1f55353c4df9bced2441dc1b9814e0122527660a91dfd7e69697a5d0fd0"} -->
# Iteration2012 — weekday-zero header join green (completed)

Accounting: implementation and tests ran before the durable `begin`; the start is recorded late at09:00:20Z and counted normally. No earlier row was rewritten.

`save_reader.load_header` now accepts `day_of_week=0` with a valid day1..31 and exposes `weekday_zero`; every other calendar bound is unchanged. Both native post-close fixtures are valid weekday-zero saves (`2026-11-15`, day-of-week0) and load GREEN through the live `configured_save_slots` route: 2005 saved 02:05:25, 2006 saved 02:09:33. The 2006 "midwrite" filename is historical; its header is valid and not proof of corruption.

Every C239 refusal still fires: in-dialogue baseline equality, missing baseline, non-dayzero invalid header (weekday8), and stable-copy retry to a valid file. Tests: capture-source6/6 in0.403s; existing save consumers31/31 in2.255s.

Falsification ledger: other header variants untested; native pre-close state still unavailable; full terminal suite incomplete. No native acquisition, no new schema. PORT_ONLY; optimization UNMEASURED.
<!-- /re-report -->
