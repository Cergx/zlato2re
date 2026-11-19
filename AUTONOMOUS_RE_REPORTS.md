<!-- re-reports {"cycle_id":"RE-C299","revision":1,"review_baseline":2160,"N":3,"latest_review":"reviews/review-RE-C298-r4-close.md"} -->

# Active autonomous RE iteration reports

RE-C299 r1/G6/N3 — Readable calculated journey Journal;
baseline and review baseline 2160, first 2161, review by 2163 before 2164.

<!-- re-start {"iteration": 2161, "iteration_id": "Iteration2161", "cycle_id": "RE-C299", "started_utc": "2026-11-19T10:00:04.762832+00:00"} -->

<!-- re-report {"iteration": 2161, "iteration_id": "Iteration2161", "cycle_id": "RE-C299", "outcome": "completed", "body_sha256": "d2257ccd971fc43eaefb0e1f2e804ae18ee25b2f0c4aef831e27795e49bd7c22"} -->
# Iteration2161 — Persistent calculated journey Journal

The Journal action now opens one journey-owned, non-modal, scrollable, read-only `Toplevel` fed directly from the installed `calculated_diary_rows`; it reuses and raises the same window, closes with the journey, and updates only when the installed diary signature changes. Journal text no longer uses the journey status label; terminal diary and Inventory are unchanged.

The focused C285 case showed the fresh empty state, loaded root482/date11.05.1124 localized title and descriptions, then left the Journal open while the actual selected exit Approach advanced to MOVING step31 and status changed. The Journal text stayed identical and readable; Stop preserved checkpoint bytes. Restart with the Journal open displayed the fresh empty state with no stale row. In the same fresh session, actual Kotar replies13649/15021/13699 closed to Kotar_povtor1/root482/child483, and the open Journal updated to the newly installed localized rows and date; checkpoint bytes remained unchanged.

Artifact `c299-journal.json` SHA `57325a78…`; run OK16.142s. PORT_ONLY; movement stopped before handoff; no native layout claim. Optimization UNMEASURED.
<!-- /re-report -->
