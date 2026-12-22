<!-- re-reports {"cycle_id":"RE-C654","revision":1,"review_baseline":2968,"N":6} -->

# Active autonomous RE iteration reports

<!-- re-start {"iteration": 2969, "iteration_id": "Iteration2969", "cycle_id": "RE-C654", "started_utc": "2026-12-22T14:42:00.068374+00:00"} -->

<!-- re-report {"iteration": 2969, "iteration_id": "Iteration2969", "cycle_id": "RE-C654", "outcome": "completed", "body_sha256": "884d0734c41cc5ec4ab6b04654518cf18797a6db4bfa45a233f7c9997244b523"} -->
RE-C654 r1 2969: COMPLETED proposed. Census reproduced C628 geometry exactly (2652 reachable, nearest (2670,1195) 3145px, domain asset11 4565). Pre-registered rivals a feet / b sprite-stop+cursor / c cursor-only before load. Fresh session pid5212: reader gate exact pos (3354,643) grid (279,71); waypoint drive reached (2669,1193) within 2px of port prediction; cursor click+hover at derived mask points from stand = no transition; centre ground click then feet-walked hero west (2669,1193)->(1466,1844) into domain, transition fired, arrival L1_2 grid (309,51) == port L1_2_e_L1_3 entry. Rival (a) discriminated, (b) refuted both parts. Fix at walk_exit_plan: l13_l12_feet_edge goals native-free mask cells (feet_entry_cells) with approach fallback; test_exit_goal feet assertion RED before/GREEN after; refusal synthetic extended to feet+approach emptiness. Green: exit_goal 4, exit_point 3, ground_movement 65, kotar_checkpoint 50. Reset captured-stdout artifact retained (earlier None capture discarded). Limits: exact firing cell untraced (sampler ended at stand), transfer beyond trigger_11 unproven and edge-flagged only. evidence/rl5-c654-trigger11-2969-20261222.json. Request early review; usage unavailable.
<!-- /re-report -->
