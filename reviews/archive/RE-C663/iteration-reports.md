<!-- re-reports {"cycle_id":"RE-C663","revision":1,"review_baseline":2979,"N":6} -->

# Active autonomous RE iteration reports

<!-- re-start {"iteration": 2980, "iteration_id": "Iteration2980", "cycle_id": "RE-C663", "started_utc": "2026-12-22T18:46:28.813408+00:00"} -->

<!-- re-report {"iteration": 2980, "iteration_id": "Iteration2980", "cycle_id": "RE-C663", "outcome": "partial", "body_sha256": "7f0a08477944b72b86dfece4737f437fa0bef2e0075098ae9a2f4c97f82ba244"} -->
# RE-C663 r1 start 2980 — census-selected tg_exit_L1_2_3 (asset30): PARTIAL boundary (d)

Outcome: partial (boundary (d)). No port change.

## Selection and decode
Fresh census selected **tg_exit_L1_2_3 asset30 first**: endpoint (438,1210) 0 active px, feet_entry false. CG_dvuhet (13 cells, bbox [34,129,37,133]) overlaps 12 mask cells; reachable active closed=0/open=7. door_dvuhet SEF-closed; door points: open_at (416,1093), close_at (380,1083), SDSC static_0 (407,1085). Feet-goal cell (37,131) blocked-closed/free-open; census stand (438,1210) free closed. Bound controls asset57/42/39/51/49 verified feet_entry true in the same census.

## Native legs (one driver, sampler through every leg: 2271 rows, 573.1s, no gaps, zero skipped legs)
Gate+hit exact, T11 arrival (309,51), stand asserted d=1. Hover rep ≥6s: no fire. Closed-phase feet control: hero walked (439,1209)→(448,1202) cell (37,133) — the CG south-east corner — and stopped; no entry. Rep click: no transition, hero unmoved. Door click #1 at open_at (416,1093): delivered, no transition in 20s, click-crop diff 0.097, message diff 0.0. Feet click (unconditional, never proxy-gated): delivered, no entry. Door click #2 at SDSC (407,1085): delivered, no transition in 20s, click-crop diff 0.0. Feet click #2 (unconditional): delivered, no entry, hero still (448,1202). A continuation click at the frame-estimated door panel centre was not delivery-verified (no receipt) and is excluded from the kill evidence; the following feet click also produced no entry.

Door-state honesty: the doorway sprite is already visually open with an NPC standing in it; message bars are empty in all immediate frames; glass crops at both click points are unchanged (panel-crop diffs 2.9/3.8 confounded by the NPC). Unseparated rivals for the record: the doorway NPC may block the passage cell; the TDSC/SDSC points may not be the sprite interaction point; the native door state may already be open and entry may need a deeper/other target.

## Decision
PARTIAL boundary (d): the decoded footprint covers every mask-adjacent cell reachable closed (0), and both delivery-verified door-area clicks produced no transition and no clear door-state change in immediate frames within 15s. The asset30 edge keeps its prior port behavior (exit-select remains the verified route); no code or test changes this start. Reopening: a decoded door-object record naming a reachable entry cell/pixel not yet clicked natively, or a new discriminator (doorway-NPC interaction or deeper click target) with its own binding.

Evidence: `evidence/rl5-c663-trigger30-2980-20261222.json`. Cleanup: PID 21256 terminated and verified gone; runner exit 0, reset verified; pre-begin reset recorded non-empty.
<!-- /re-report -->
