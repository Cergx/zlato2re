<!-- re-reports {"cycle_id":"RE-C628","revision":1,"review_baseline":2851,"N":6} -->

# Active autonomous RE iteration reports

<!-- re-start {"iteration": 2852, "iteration_id": "Iteration2852", "cycle_id": "RE-C628", "started_utc": "2026-12-21T12:00:57.496174+00:00"} -->

<!-- re-report {"iteration": 2852, "iteration_id": "Iteration2852", "cycle_id": "RE-C628", "outcome": "completed", "body_sha256": "3b7858e3d57600fc7d174c1f4ad6e965a50354247db8004a2a359817359d0944"} -->
Offline geometry stage: an independent script reproduces the retained decisive points exactly - from the fresh L1_3 entrance (3354,643) the port's void-mask walk reaches 2652 positions, none inside the trigger_11 mask frame (rectangle -1,2933 72x96; active bbox 0,2935..69,3027) or its 480 px neighbourhood, nearest reachable (2670,1195) at 3145 px, and all active lattice points are blocked for the sprite-frame footprint (x-73 < 0 at the west edge). Two auxiliary counts differ from the retained text (34 vs 33 lattice points, 1751 vs 891 free positions) without changing the decisive facts. The three rivals (feet walkability, sprite-frame stop, cursor-only domain) are pre-registered with predicted furthest actor x and activation outcomes before any load; the one native session is the next stage. evidence/rl5-c628-offline-geometry-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2853, "iteration_id": "Iteration2853", "cycle_id": "RE-C628", "started_utc": "2026-12-21T12:09:34.771063+00:00"} -->

<!-- re-report {"iteration": 2853, "iteration_id": "Iteration2853", "cycle_id": "RE-C628", "outcome": "partial", "body_sha256": "4620e81c2109ee7799bf57f31327122536be36bfc031d86e2a834194f3ae4bb0"} -->
Native session on the fresh L1_3 start: the startup route is verified (menu -> new character -> Kotar intro by digit keys -> free movement; ground clicks move the hero, one click opened an office container by mistake, recorded). But the read is a DELIVERY FAILURE: without an actor-position reader the west drive cannot be verified and the mask cannot be mapped to screen coordinates, so no rival was discriminated and no activation was attempted. The plan's one retry is earned only with position feedback; the recorded method binds the position fields at load by scanning the actor record for the known spawn pair (3354,643). Runner ended with reset verified (baseline_hashes_match true). No port change. evidence/rl5-c628-native-session-delivery-failure-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2854, "iteration_id": "Iteration2854", "cycle_id": "RE-C628", "started_utc": "2026-12-21T12:23:24.296074+00:00"} -->

<!-- re-report {"iteration": 2854, "iteration_id": "Iteration2854", "cycle_id": "RE-C628", "outcome": "partial", "body_sha256": "327dba767a1946c1297d54668c62692e5811e44b13eb0537288ca1f9adaeee2f"} -->
Retry spent: the 2853 game was still open after the runner hold, so I drove it directly - but differential sampling while holding LEFT bound a small counter (offset 32, 6/0, dx 5) instead of a map position, so the west drive stays unverified and no rival is discriminated. The method failure is recorded: the bounds filter admitted a counter; the next method would require map-scale deltas in two directions. WM_CLOSE closed the game (one window, process exited), a leftover runtime process expired, and the final reset reports baseline_hashes_match true. Environment trap recorded: `tasklist //FI` through bash showed nothing while the Python subprocess listed the process. No port change. evidence/rl5-c628-retry-position-unbound-20261221.json.
<!-- /re-report -->
