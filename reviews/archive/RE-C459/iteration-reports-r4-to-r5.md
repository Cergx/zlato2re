<!-- re-reports {"cycle_id":"RE-C459","revision":4,"review_baseline":2596,"N":2} -->

# Active autonomous RE iteration reports

RE-C459 r4/G5/N2 — fail-closed physical post-terminal checkpoint lifecycle.
Baseline 2592; review baseline 2596; next 2597; review by 2598. Cycle 4/10.
Starts/reports 2593 completed and 2594–2596 partial are preserved verbatim.

R3 PARTIAL: physical Entry path, wrong-terminal refusal, valid Load and
exact-byte Save As observed with Inventory closed. The retained driver
still has pre-guard foreground actions; do not run it unchanged. Held-view,
physical Commander and production-path latch proof remain open. R4 revises
the same outcome to qualify the real gate first, then complete the route.

Review: `reviews/review-RE-C459-r3.md`; disposition:
`reviews/archive/RE-C459/revision-r3-to-r4.json`. Default verifies and applies
`reviews/transitions/RE-C459-r3-to-r4.json` with `verify-revision`/`revise`.
No reset, activation or reporter.

<!-- re-start {"iteration": 2593, "iteration_id": "Iteration2593", "cycle_id": "RE-C459", "started_utc": "2026-11-30T11:12:31.270648+00:00"} -->

<!-- re-report {"iteration": 2593, "iteration_id": "Iteration2593", "cycle_id": "RE-C459", "outcome": "completed", "body_sha256": "37fdd0772ef541cc38be0f1a690d39fdb9e3a0f78c8f00f6f123f73b4adfc394"} -->
RE-C459 iteration2593: harness and gate completed.
- Full held view and raw streams joined.
- Shared gate refusal controls OK.
<!-- /re-report -->

<!-- re-start {"iteration": 2594, "iteration_id": "Iteration2594", "cycle_id": "RE-C459", "started_utc": "2026-11-30T11:28:11.232780+00:00"} -->

<!-- re-report {"iteration": 2594, "iteration_id": "Iteration2594", "cycle_id": "RE-C459", "outcome": "partial", "body_sha256": "6fde05a7620e541297f1160b3c587797a0a7bd484548f2dc826f11b45cba9a99"} -->
RE-C459 iteration2594: physical driver unfinished.
- Patched Tk mainloop not invoked.
- Non-physical gate/harness green.
<!-- /re-report -->

<!-- re-start {"iteration": 2595, "iteration_id": "Iteration2595", "cycle_id": "RE-C459", "started_utc": "2026-11-30T11:53:53.135978+00:00"} -->

<!-- re-report {"iteration": 2595, "iteration_id": "Iteration2595", "cycle_id": "RE-C459", "outcome": "partial", "body_sha256": "4e96a2ea832b08c2e6e746b346ba02a6dfea2052e0f49d66feb49e96bc04e2a1"} -->
RE-C459 r2 iteration2595: physical pointer phases partial.
- Keyboard entry focus unresolved.
- Gate/harness green; no full physical acceptance.
<!-- /re-report -->

<!-- re-start {"iteration": 2596, "iteration_id": "Iteration2596", "cycle_id": "RE-C459", "started_utc": "2026-11-30T16:45:44.172479+00:00"} -->

<!-- re-report {"iteration": 2596, "iteration_id": "Iteration2596", "cycle_id": "RE-C459", "outcome": "partial", "body_sha256": "f10dbc9f594272ad1685464508af2f6caaf42508bcf1529a69aa03c92d4df257"} -->
RE-C459 r3 iteration2596: physical guarded Entry focus, bad/valid terminal Load, Save As.
- Save byte-identical c1c67b...066e; CLI and fresh graphical readers accepted.
- Physical Commander7644 reopen remains unproven.
<!-- /re-report -->
<!-- re-start {"iteration": 2597, "iteration_id": "Iteration2597", "cycle_id": "RE-C459", "started_utc": "2026-11-30T16:55:00.000000+00:00"} -->

<!-- re-report {"iteration": 2597, "iteration_id": "Iteration2597", "cycle_id": "RE-C459", "outcome": "partial", "body_sha256": "043fbf58c894266e7f5b2dd1d391060c1e2fcd953f30ac72c75a297d4bad22be"} -->
RE-C459 r4 iteration2597: session-pinned operator-away gate, negative zero-delivery probe.
- Held Inventory through bad/valid Load and Save As; entry readbacks exact; save byte-identical.
- Commander7644 physical reopen remains unproven.
<!-- /re-report -->
