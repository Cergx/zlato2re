<!-- re-reports {"cycle_id":"RE-C666","revision":1,"review_baseline":2989,"N":6} -->

# Active autonomous RE iteration reports

<!-- re-start {"iteration": 2990, "iteration_id": "Iteration2990", "cycle_id": "RE-C666", "started_utc": "2026-12-23T16:47:17.865484+00:00"} -->

<!-- re-report {"iteration": 2990, "iteration_id": "Iteration2990", "cycle_id": "RE-C666", "outcome": "completed", "body_sha256": "4400d1f80142392b1a165d27244e51f92a46513c1b337b4a0e7b9ba3008a18dd"} -->
# RE-C666 start 2990 — outbound consumer fixed; reverse leg boundary

Outcome: completed with named boundary on the reverse leg.

**(1) Outbound consumer (fixed + pinned).** The ordinary `exit-go` planner goals mask-cell *centers*; for asset36/45 the nearest centers are inactive pixels ((1434,2605), (2382,2776)), which would not fire under the bound native rule. Edge-flagged feet entry for those two edges now restricts candidates to mask cells whose center is an active pixel — endpoints (1446,2605) / (2394,2776); assets 26/33 already active and unchanged. Pin `test_walk_exit_go_feet_goals_c665_edges` green (FLOORS 198→199), arrival pins re-verified.

**(2) Reverse L1_2_6→L1_2 (boundary).** Census: reverse script tg_exit_L1_2.scr (asset18), entry cell (123,294) into L1_2, rect in tl2 space (942,688,160×104). Outbound repro reached the interior (deep1 click (1446,2618) after feet1/feet2 inert anchors — outbound anchor sensitivity noted). The separating reverse legs then all failed to move the hero from the landing anchor (1002,697): hover (cursor-only ✓), closed-phase feet control delivered but inert, rep/feet_b/feet_c void-skipped at black derived pixels, corridor/doorway/leaf/double-clicks delivered but the hero never moved — the landing anchor is collision-pinned for the native walker, and the port walker likewise blocks the whole neighbourhood (0 walker-free active pixels). This is a named departure-mechanics boundary, not a no-trigger claim. Per plan contingency the next candidate (L1_2_10 return) is eligible next start.

Evidence: `evidence/rl5-c666-return36-2990-20261223.json`. Cleanup: service stopped, reset verified.
<!-- /re-report -->
