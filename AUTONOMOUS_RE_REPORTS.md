<!-- re-reports {"cycle_id":"RE-C640","revision":1,"review_baseline":2917,"N":6} -->

# Active autonomous RE iteration reports

<!-- re-start {"iteration": 2918, "iteration_id": "Iteration2918", "cycle_id": "RE-C640", "started_utc": "2026-12-21T16:07:33.671883+00:00"} -->

<!-- re-report {"iteration": 2918, "iteration_id": "Iteration2918", "cycle_id": "RE-C640", "outcome": "partial", "body_sha256": "5300061f7aa2532a9db66ec58317f65b4e7a50e27efb7c8a30130199acf55bf1"} -->
FUN_1404f980 skeleton (body [1404f980, 1405063f]): the first switch is on the IDSPEC id (param_3) - 0/1/2 and 0x24-0x29 to the common D_0 path; 0x1f clamps via +0x14fc; 0x47 CLEARS the modifier count (param_2+0x14f4 = 0) and calls FUN_1400e020; 0x48 sets DAT_1407fb70+0x8c = 1; 0x4a-0x4d are summons. After the switch a param_3[2]&0x80 early-out leads to a SECOND switch on local_c4 - the next target for the requirement/level arm. Limits: no requirement/level arm bound yet. No port change. evidence/rl5-c640-idspec-skeleton-20261221.json.
<!-- /re-report -->
