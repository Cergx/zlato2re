<!-- re-reports {"cycle_id":"RE-C310","revision":1,"review_baseline":2177,"N":3} -->

# Active autonomous RE iteration reports

RE-C310 r1/G4/N3 — Calculated Journey map-to-exit selection;
cycle and review baseline 2177, first 2178, review by 2180 before 2181.

<!-- re-start {"iteration": 2178, "iteration_id": "Iteration2178", "cycle_id": "RE-C310", "started_utc": "2026-11-19T21:08:23.803950+00:00"} -->

<!-- re-report {"iteration": 2178, "iteration_id": "Iteration2178", "cycle_id": "RE-C310", "outcome": "completed", "body_sha256": "526ef7ed38cd69fa8489d5bc9d9c8d16eaad59b58005c1b3eea9f672cd4abdac"} -->
# Iteration2178 — Right-click map exit selection without travel

A secondary right-click on a rendered current exit marker now performs select-only binding. It resolves the exact `exit_rows` record by script/target/entry/point plus executable `exit-select`, sets the backing choice and refreshes the visible selector; it does not invoke Take, the planner or any movement. The map carries a visible hint describing left-click walk versus right-click select.

After Kotar's earned farewell, right-clicking `tg_exit_L1_2.scr` selected command `exit-select tg_exit_L1_2.scr 28 2935`, target L1_2, entry L1_2_e_L1_3; selector index0 showed that exact value, with no level, XY, motion or progress change. Repeating and an invalid hit retained the selection without travel. Separate Take then reached l1_2; priest page5224 and offered568 closed with owner/overrides/ordered requests/diary/rows equal to earned at arrival and after play. A left-click on the l1_2 `tg_exit_L1_1.scr` marker still scheduled its approach (MOVING then Stop).

Artifact `c310-exit-select.json` SHA `3f97d4a7…`; run OK30.492s. PORT_ONLY; generated gated Tk events. Optimization UNMEASURED.
<!-- /re-report -->
