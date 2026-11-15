<!-- re-reports {"cycle_id":"RE-C239","revision":1,"review_baseline":2008,"N":3} -->

# Active autonomous RE iteration reports

RE-C239 r1/G5/N3 — port native-authored save-schema discipline.
Baseline/review2008;cycle0/10;next2009;review by2011/before2012.
RE-C238 CLOSED PARTIAL; starts2005–2008/canonical reports
preserved verbatim in reviews/archive/RE-C238/iteration-reports.md.
No substantive work before verified activation and ONE acknowledged C238 reporter.
Capture-source equality control, invalid-header refusal with
stable-copy retry, and the 2005-post/2006-post native pair as
fixtures; in-dialogue F5 rerun, new save schema, debugger
attach/INT3, any memory text scan, raw heap-address reuse and
any panel chase forbidden.
Dynamic envelope: operator-desktop-resumption-20261113.
STOP/mode/owner/roles unchanged; only the operator clears STOP.
No user-only blocker; optimization UNMEASURED;project_complete:false.

<!-- re-start {"iteration": 2009, "iteration_id": "Iteration2009", "cycle_id": "RE-C239", "started_utc": "2026-11-14T21:50:00+00:00", "recorded_late": true, "note": "started after the protocol begin step was omitted; the work was performed in this iteration and the durable start is recorded now, counted normally"} -->

<!-- re-report {"iteration": 2009, "iteration_id": "Iteration2009", "cycle_id": "RE-C239", "outcome": "completed", "body_sha256": "c02e42ce3da25df73e9f704fdb884ef2f07b7ed5364d487603988a958b1dab84"} -->
Accounting: the durable `begin` came AFTER the implementation and tests (omitted at start); this start is recorded late and counted normally. No earlier row was rewritten or renumbered.

# Iteration2009 — capture-source discipline for native saves (completed)

Added an optional capture-source control to the live save-browser consumer (`configured_save_slots`). With `capture_point='in-dialogue'`:

- a save byte-identical to the baseline is refused by name (`equals the baseline ... F5 does not write during dialogue`), and no partial slot list is returned;
- a missing baseline refuses rather than silently disabling the control;
- an invalid header names the file, and `retry_seconds` re-reads until the bytes are stable/valid or the deadline expires.

Pinned two real native post-close writes as fixtures: 2005 (159,305 bytes, sha `297f9f…d784`) and 2006 mid-write (159,586 bytes, sha `6254d1…8a6b`), with provenance and the 2008 triple-baseline-equal negative (`6c838f…d3438`). Correction: both native fixtures carry a day0/day-of-week0 header variant rejected by the current parser; the valid stable-copy control is the baseline slot0, not a native post save.

Tests: new capture-source suite5/5 in0.369s; existing save consumers31/31 in1.921s. No new schema/decoder. Falsification ledger records the day0 variant, invalid fixture headers and the still-unresolved native pre-close state. PORT_ONLY; optimization UNMEASURED.
<!-- /re-report -->
