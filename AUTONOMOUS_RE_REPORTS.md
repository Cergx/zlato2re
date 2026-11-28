<!-- re-reports {"cycle_id":"RE-C381","revision":2,"review_baseline":2357,"N":1} -->

# Active autonomous RE iteration reports

RE-C381 r2/G3/N1 — complete post-8390 ordinary inventory/item acceptance.
Baseline2354; review baseline2357; next2358; review by2358.
RE-C381 r1 is superseded, not closed: all partial starts/reports2355–2357
remain preserved (3/10) in `reviews/archive/RE-C381/iteration-reports-r1.md`.
R1 review/disposition: `reviews/review-RE-C381-r1.md`,
`reviews/archive/RE-C381/revision1-closure.json`.
Same cycle; no reporter, REPORTS reset or closed-cycle activation.
RE-C380 final r3 remains CLOSED PARTIAL at8/10; its canonical starts/reports
2347–2354 remain in `reviews/archive/RE-C380/iteration-reports-r3.md`.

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

<!-- re-start {"iteration": 2358, "iteration_id": "Iteration2358", "cycle_id": "RE-C381", "started_utc": "2026-11-28T08:37:34.761777+00:00"} -->

<!-- re-report {"iteration": 2358, "iteration_id": "Iteration2358", "cycle_id": "RE-C381", "outcome": "partial", "body_sha256": "c085203aa74be4212dd69117e4bee5c6401d535b0e4d07648728fa7ec62593cd"} -->
RE-C381 r2 extended the distinct-child test with exact packaged sword text, weight and provenance assertions; focused test OK in 10.311s. No one-shot source fault, same-command retry or post-fault state join. PORT_ONLY.
<!-- /re-report -->
