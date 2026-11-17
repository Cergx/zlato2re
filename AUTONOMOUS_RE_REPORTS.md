<!-- re-reports {"cycle_id":"RE-C281","revision":1,"review_baseline":2108,"N":3,"latest_review":"reviews/review-RE-C280-r3-close.md"} -->

# Active autonomous RE iteration reports

RE-C281 r1/G5/N3 — exact paid-journey Hero owner multiplicity and actual
Save/Load consumer. Baseline/review baseline2108; next2109; review by2111
before2112. C280 archives contain all three original starts and reports.

<!-- re-start {"iteration": 2109, "iteration_id": "Iteration2109", "cycle_id": "RE-C281", "started_utc": "2026-11-17T18:26:17.309909+00:00"} -->

<!-- re-report {"iteration": 2109, "iteration_id": "Iteration2109", "cycle_id": "RE-C281", "outcome": "completed", "body_sha256": "69cf3928bc9ad78214d727f6d752747229e295bcb56b605037691ee311acf72d"} -->
# Iteration2109 — Exact paid owner multiplicity

`_paid_l10_pair` now compares the complete sorted owner-row list against `[(812,995),(532,1)]` rather than a set. Identical duplicate rows are no longer collapsed at the paid checkpoint guard; valid pair/order semantics and the existing recipient/resource/ledger checks are unchanged. The pre-fix set comprehension was source-inspected: no earlier decoder guard rejected a duplicate owner row.

The ordinary paid GUI still writes the same 2059-byte document SHA256 `feab17d24cca55de839fff75fe19198acdc54c2ec40fa107619b62b6a00f5279`, reloads Hero812=995 and532=1 exactly once with recipient MON_1_0_1=5, and continues the offered P543 page7741 nonpayment without duplicating payment. A controlled malformed document (`paid-l10-duplicate.json`, 2284 bytes, SHA256 `93c89e6337cb53b3f9de7f45e0134474986e865222d49d6ce79b87b5697dbb0f`, owner rows `[(812,995),(532,1),(812,995)]`) reached the actual `Load journey` boundary and was refused with `paid Hero owner is not exactly 812=995 and 532=1`; pre-load session snapshot, PhotoImage and choice widgets stayed unchanged. The identical valid Load then succeeded and retained the exact two rows and continuation. Restart/fresh commander behavior was retained. This is a controlled malformed-document boundary, not a claim that ordinary play can create the duplicate or that native saves share this schema.

Paid GUI OK64.302s. PORT_ONLY finite checkpoint; no native/world parity. Full suite not rerun. UNMEASURED.
<!-- /re-report -->
