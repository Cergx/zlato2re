<!-- re-reports {"cycle_id":"RE-C240","revision":1,"review_baseline":2009,"N":2} -->

# Active autonomous RE iteration reports

RE-C240 r1/G1/N2 — native menu-save-vs-dialogue acquisition discriminator.
Baseline/review2009;cycle0/10;next2010;review by2011/before2012.
RE-C239 CLOSED COMPLETED; start2009/canonical report
preserved verbatim in reviews/archive/RE-C239/iteration-reports.md.
No substantive work before verified activation and ONE acknowledged C239 reporter.
One owned run decides WRITES vs BASELINE_EQUAL; read-only
verdict through the C239 control; in-dialogue F5 rerun, new
save schema, debugger attach/INT3, any memory text scan, raw
heap-address reuse and any panel chase forbidden.
Dynamic envelope: operator-desktop-resumption-20261113.
STOP/mode/owner/roles unchanged; only the operator clears STOP.
No user-only blocker; optimization UNMEASURED;project_complete:false.

<!-- re-start {"iteration": 2010, "iteration_id": "Iteration2010", "cycle_id": "RE-C240", "started_utc": "2026-11-15T00:40:53.711248+00:00"} -->

<!-- re-report {"iteration": 2010, "iteration_id": "Iteration2010", "cycle_id": "RE-C240", "outcome": "partial", "body_sha256": "53274b6d3ec7c10b091201227350ba59911b0181bd5f21bd9fb401926b1c5f7f"} -->
# Iteration2010 — ESC produced no menu on the dialogue page (partial)

Native PID9288 sent ESC while the Kotar opening page was open. `opening_menu.png` still shows the dialogue page, not the game menu. The Save button coordinate (510,150), slot0 (215,142) and OK (618,693) were delivered but no menu was present, so no menu save was invoked and no slot0 candidate was produced. The attempt aborted after OK.

This does not yet distinguish ESC suppression during dialogue from unsupported scan injection. One gameplay ESC positive control is needed. Cleanup true; no owned process; no debugger/scan/heap reuse. PORT_ONLY; optimization UNMEASURED.
<!-- /re-report -->
