<!-- re-reports {"cycle_id":"RE-C381","revision":1,"review_baseline":2354,"N":3} -->

# Active autonomous RE iteration reports

RE-C381 r1/G3/N3 — post-8390 reward visibility and passive Commander reopen.
Baseline2354; review baseline2354; next2355; review by2357.
RE-C380 final r3 is CLOSED PARTIAL at8/10; all starts/reports2347–2354 are
preserved in `reviews/archive/RE-C380/iteration-reports-r3.md`.
C380 review/closure: `reviews/review-RE-C380-r3.md`,
`reviews/archive/RE-C380/closure.json`.
Default verifies/activates `reviews/transitions/RE-C380-to-RE-C381.json`, aligns
STATE and completes C380 reporting before begin2355.

<!-- re-start {"iteration": 2355, "iteration_id": "Iteration2355", "cycle_id": "RE-C381", "started_utc": "2026-11-28T08:20:41.582683+00:00"} -->

<!-- re-report {"iteration": 2355, "iteration_id": "Iteration2355", "cycle_id": "RE-C381", "outcome": "partial", "body_sha256": "594659a600513cce505704d5bba1188a1c16b81453db4dfa7b1ec88875e7d9a0"} -->
RE-C381 r1 added a distinct-child ordinary-terminal test: both post-8390 branches visibly reported inventory/item 532=2, page-open routing/opening was refused, dismiss closed the page, and passive Commander reopen reached 7644 without a duplicate grant. Focused test OK 10.363s. PORT_ONLY.
<!-- /re-report -->

<!-- re-start {"iteration": 2356, "iteration_id": "Iteration2356", "cycle_id": "RE-C381", "started_utc": "2026-11-28T08:23:57.614068+00:00"} -->

<!-- re-report {"iteration": 2356, "iteration_id": "Iteration2356", "cycle_id": "RE-C381", "outcome": "partial", "body_sha256": "94a96f8fbc3a9ca00b413791230368ee27c1998b6c71aa4730221649a058f849"} -->
RE-C381 r2 located named source-read refusal diagnostics in replay/placed_terminal.py (:3952-:4069). No fault injection, same-command retry or post-8390 state-preservation join was produced. PORT_ONLY.
<!-- /re-report -->

<!-- re-start {"iteration": 2357, "iteration_id": "Iteration2357", "cycle_id": "RE-C381", "started_utc": "2026-11-28T08:25:17.267240+00:00"} -->

<!-- re-report {"iteration": 2357, "iteration_id": "Iteration2357", "cycle_id": "RE-C381", "outcome": "partial", "body_sha256": "e6abb134bdb22c4948703d1d2ad94bc3fa60cdd86a0d5aa21e29c3a75fb91e57"} -->
RE-C381 final interval proved visible post-8390 inventory rewards and passive Commander reopen without duplicate grant in distinct ordinary children, and located named source-read refusal diagnostics. No fault injection, same-command retry or post-fault state join. PORT_ONLY.
<!-- /re-report -->
