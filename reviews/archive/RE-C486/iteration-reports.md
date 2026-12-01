<!-- re-reports {"cycle_id":"RE-C486","revision":1,"review_baseline":2628,"N":1,"execution_status":"bounded","authorized_starts":1} -->

# Active autonomous RE iteration reports

RE-C486 r1/G3 — bounded read-only analysis of the retained slot0/L1_3 Kotar hit.
Both baselines 2628. Only iteration 2629 is authorized, after verified activation
and live gates. C485's zero-start REPORTS are archived verbatim; nothing carries
forward. No runtime, input, product change, extension or `/loop`.

<!-- re-start {"iteration": 2629, "iteration_id": "Iteration2629", "cycle_id": "RE-C486", "started_utc": "2026-12-01T20:26:15.506180+00:00"} -->

<!-- re-report {"iteration": 2629, "iteration_id": "Iteration2629", "cycle_id": "RE-C486", "outcome": "partial", "body_sha256": "84dd5128a9a790e906de5b257a0735aad398f2d0ae29025943c21c76d8a59be7"} -->
# RE-C486 2629 finish

Intended: reconcile the retained slot0/L1_3 Kotar hit with C482/C484 and bind
or reject the calculator/consumer link, including 0x40.

Actual: source actor is key22 (row_109c=44), not key1; Client descriptor
[2,2,0,0], target id2, world+0x605c=1. At 20:12:17.240Z source22+0x2660 was the
sentinel; at 20:12:17.812Z it was 2 and target2 held event [22,2,1089,5,0],
LIFE 92->87, ENERGY782, gate0. The event layout matches producer 0x1401bbcc ->
calculator 0x14055c58 -> consumer 0x1401ccac. 0x441=0x400|0x40|0x1; 0x400 is
the normal calculator LIFE gate and 0x40 is preserved pre-OR from source mode,
no-row default, or normalization; consumer does not create it. The observed
simple-branch arithmetic 92-5=87 matches, but split branch is not excluded.

No product change, new game, input, debugger or parity. Predicted damage was
not derived: source22+0xf54, resolved source row/branch, local_cfc, RNG/helper
inputs and receiver+0x164 remain unobserved. First missing: mode origin and
calculator row/branch; smallest resolution is one same-instance
calculator-entry/return record. Verification 17/17 PASS. Evidence
product-iteration-2629; analysis 351e1858; report under runs/iteration2629-c486.
Next: review, close and report C486, then pause.
<!-- /re-report -->
