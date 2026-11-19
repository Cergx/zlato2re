<!-- re-reports {"cycle_id":"RE-C310","revision":2,"review_baseline":2178,"N":2} -->

# Active autonomous RE iteration reports

RE-C310 r2/G4/N2 — Calculated Journey map-to-exit selection;
cycle baseline 2177, review baseline 2178, first r2 start 2179,
review by 2180 before 2181. Iteration2178 retained from r1.

<!-- re-start {"iteration": 2178, "iteration_id": "Iteration2178", "cycle_id": "RE-C310", "started_utc": "2026-11-19T21:08:23.803950+00:00"} -->

<!-- re-report {"iteration": 2178, "iteration_id": "Iteration2178", "cycle_id": "RE-C310", "outcome": "completed", "body_sha256": "526ef7ed38cd69fa8489d5bc9d9c8d16eaad59b58005c1b3eea9f672cd4abdac"} -->
# Iteration2178 — Right-click map exit selection without travel

A secondary right-click on a rendered current exit marker now performs select-only binding. It resolves the exact `exit_rows` record by script/target/entry/point plus executable `exit-select`, sets the backing choice and refreshes the visible selector; it does not invoke Take, the planner or any movement. The map carries a visible hint describing left-click walk versus right-click select.

After Kotar's earned farewell, right-clicking `tg_exit_L1_2.scr` selected command `exit-select tg_exit_L1_2.scr 28 2935`, target L1_2, entry L1_2_e_L1_3; selector index0 showed that exact value, with no level, XY, motion or progress change. Repeating and an invalid hit retained the selection without travel. Separate Take then reached l1_2; priest page5224 and offered568 closed with owner/overrides/ordered requests/diary/rows equal to earned at arrival and after play. A left-click on the l1_2 `tg_exit_L1_1.scr` marker still scheduled its approach (MOVING then Stop).

Artifact `c310-exit-select.json` SHA `3f97d4a7…`; run OK30.492s. PORT_ONLY; generated gated Tk events. Optimization UNMEASURED.
<!-- /re-report -->

<!-- re-start {"iteration": 2179, "iteration_id": "Iteration2179", "cycle_id": "RE-C310", "started_utc": "2026-11-19T21:20:51.880323+00:00"} -->

<!-- re-report {"iteration": 2179, "iteration_id": "Iteration2179", "cycle_id": "RE-C310", "outcome": "completed", "body_sha256": "b6be2edcecff58e23e9dfb3a277294367ba60ae5b924a4e1ca88de4c45cdaf32"} -->
# Iteration2179 — Exit selection publishes one validated row set

The select-only handler now catches a refusing `exit_rows()` read and reports selection refusal without changing the prior backing choice. `refresh_exit_selector` accepts the already validated row list, so selection publishes the backing choice and visible selector from one read set rather than a second fallible read.

Injected first-read refusal retained the prior choice and `l1_3`, with a visible `Journey marker select refused`. After restoring the reader, the same right-click selected exact `tg_exit_L1_2.scr` `[28,2935]`/L1_2/L1_2_e_L1_3, selector index0. A wrapper that returned rows once then refused a second call still selected successfully with exactly1 read. Explicit Take then reached l1_2; priest5224 and offered568 closed with earned owner/overrides/requests/diary/rows preserved at arrival and after play. Left-click on the l1_2 exit marker scheduled an approach and advanced its index before Stop.

Artifact `c310-exit-select.json` SHA `8da9b953…`; run OK34.188s. PORT_ONLY; generated gated Tk events. Optimization UNMEASURED.
<!-- /re-report -->
