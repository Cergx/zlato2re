<!-- re-reports {"cycle_id":"RE-C657","revision":1,"review_baseline":2972,"N":6} -->

# Active autonomous RE iteration reports

<!-- re-start {"iteration": 2973, "iteration_id": "Iteration2973", "cycle_id": "RE-C657", "started_utc": "2026-12-22T16:25:44.153488+00:00"} -->

<!-- re-report {"iteration": 2973, "iteration_id": "Iteration2973", "cycle_id": "RE-C657", "outcome": "completed", "body_sha256": "aa52a4ed87124907d567d4476456bfd411ece8a57fe18b6f96fc4e8812d5e550"} -->
RE-C657 r1 2973: COMPLETED proposed. Census exact: trigger_1 asset1 bbox [382,230,522,353] 11809 active, entry L25_2_e_L25_1 (173,389), port endpoint (390,355) cell (32,39) with 0 active pixels (divergence), feet goal exact HIT (474,346). Session pid20592: gate+hit exact retained; owned sampler continuous 1597 rows maxgap 0.26s; T23 arrival (39,41) reproduced; stand asserted d=0 at (474,373); hover rep (427,230) no fire stationary; ONE rep click: hero walked on foot north into mask, transition fired mid-walk (first watch snap already L25_2 grid (173,389) pos (2082,3505)), sampler tail ...(38,38) in-mask cell -> None -> (173,389). Feet rival bound; cursor-only and sprite-stop refuted. Fix: walk_exit_plan l251_l252_feet_edge asset1 goals native-free active mask cells (generalized _feet_asset with trigger_11), approach fallback; reverse test RED (32,39 not in mask) -> GREEN. Controls: exit_goal 7, exit_point 3, c475_worldmap 1, ground_movement 65, kotar 50 green. Reset captured artifact + runner COMPLETED clean. Limits: exact firing pixel sampler-spaced, edge-flagged only. evidence/rl5-c657-reverse2973-20261222.json. Request early review; usage unavailable.
<!-- /re-report -->
