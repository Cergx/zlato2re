<!-- re-reports {"cycle_id":"RE-C627","revision":1,"review_baseline":2848,"N":6} -->

# Active autonomous RE iteration reports

<!-- re-start {"iteration": 2849, "iteration_id": "Iteration2849", "cycle_id": "RE-C627", "started_utc": "2026-12-21T11:41:53.025110+00:00"} -->

<!-- re-report {"iteration": 2849, "iteration_id": "Iteration2849", "cycle_id": "RE-C627", "outcome": "partial", "body_sha256": "f250de998a4146b8d28bf3869f1eb34cbe06cfaa4e43c46fbec231d9a46d8e5e"} -->
Correction and binding step: the mask table is filled from a CScript NODE's children - the evaluator case at 0x1403a153 passes the node itself as param_2 (and node+0x40 as the id), FUN_14038fa8 walks node+0x18 children, and a child with tag [child+0x3c]==0x16 contributes its value [child+0x48] as the mask. So bit 0x2000 is a script-supplied mask OR'd into the first active participant's +0xf8 - a script-set flag, not an item or stat field. The C626 'item records' reading is corrected in place in two evidence files. The port evaluates packaged CScript but does not model this flag write, so the input is still not port-available and the port keeps the no-flag capacity (no change). Next: map the case to a command name and search packaged scripts for mask 0x2000. evidence/rl5-c627-node-children-mask-20261221.json.
<!-- /re-report -->
