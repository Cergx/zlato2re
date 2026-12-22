<!-- re-reports {"cycle_id":"RE-C661","revision":1,"review_baseline":2977,"N":6} -->

# Active autonomous RE iteration reports

<!-- re-start {"iteration": 2978, "iteration_id": "Iteration2978", "cycle_id": "RE-C661", "started_utc": "2026-12-22T17:59:49.639158+00:00"} -->

<!-- re-report {"iteration": 2978, "iteration_id": "Iteration2978", "cycle_id": "RE-C661", "outcome": "completed", "body_sha256": "dfc2d5fa1f7f5aefcc951f44a2f706e3a17b5be3b8980bc1af1f2ec694ce6b6e"} -->
# RE-C661 r1 start 2978 — census-selected tg_exit_L1_1 (asset51) feet entry: COMPLETED candidate

Outcome: completed (pending r1 review). Port fix landed edge-flagged.

## Selection (fresh census through actual consumers)
Plan order tg_exit_L1_1 → L1_2_5 → L1_2_6 → L1_2_3, then catalog. **tg_exit_L1_1 asset51 selected first**: pre-fix endpoint (3618,2641) 0 active px, feet_entry false, no CGRP group intersecting the mask (no door precondition), 660 reachable active cells under closed occupancy. Later divergences retained in screening (L1_2_5 asset49 CG_kuzna, L1_2_3 asset30 CG_dvuhet); bound controls (asset57/42/39) verified feet_entry true in the same census.

## Native legs (two sessions, one start)
Session 1 (drive11): gate+hit exact, T11 arrival (309,51), census stand (4014,2641) reached at assert d=2 under the owned sampler. Hover/rep legs delivery-skipped: the domain representative (4028,2645) derives to screen x=1020 at the max-east camera — outside the driver's inside margin. Feet click onto (4014,2650) fired the transition to L1_1 (36,60) pos (438,544).

Retry session (drive12, materially changed delivery — the plan's single retry): hover/rep priced at the nearest HIT active pixel (4000,2651) (screen-inside), everything else identical. Sampler owned through every leg (1410 rows, 355.2s, no gap >1s, 41 arrival rows, zero skipped legs): hover ≥6s at asserted stand **no fire**; rep click walked the hero onto the clicked active pixel (4000,2651) inside the mask (sampler rows) → **transition to (36,60) pos (438,544)** == packaged entry anchor. fire_after_walk_rep, as in C657.

## Port consumer
RED retained from census: endpoint (3618,2641) cell (301,293) 0 active px. Diagnosis (diag.py): the stored goal cell is walker-free, so the blocked-center gate skipped the feet branch entirely — a divergence shape unlike C654–C660. Fix: edge-flagged `l12_l11_feet_edge`, `_feet_asset` generalized to 51 (no `_feet_door`), and branch entry generalized for this edge only (feet plan preferred, approach fallback unchanged). GREEN: endpoint (3738,2794) cell (311,310) 6 active px, feet_entry true. New pin `test_exact_l1_2_trigger51_feet_goal`; controls after the final edit: exit_goal 11 OK, exit_point OK, ground_movement OK, kotar_terminal_checkpoint OK.

Evidence: `evidence/rl5-c661-trigger51-2978-20261222.json`. Cleanup: both PIDs terminated and verified gone; session-1 runner exit 0 reset verified; retry runner FAILED cleanup (reset WinError 2 on a dxwnd exports path) disclosed, manual recapture via taskkill verification.
<!-- /re-report -->
