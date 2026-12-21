<!-- re-reports {"cycle_id":"RE-C627","revision":1,"review_baseline":2848,"N":6} -->

# Active autonomous RE iteration reports

<!-- re-start {"iteration": 2849, "iteration_id": "Iteration2849", "cycle_id": "RE-C627", "started_utc": "2026-12-21T11:41:53.025110+00:00"} -->

<!-- re-report {"iteration": 2849, "iteration_id": "Iteration2849", "cycle_id": "RE-C627", "outcome": "partial", "body_sha256": "f250de998a4146b8d28bf3869f1eb34cbe06cfaa4e43c46fbec231d9a46d8e5e"} -->
Correction and binding step: the mask table is filled from a CScript NODE's children - the evaluator case at 0x1403a153 passes the node itself as param_2 (and node+0x40 as the id), FUN_14038fa8 walks node+0x18 children, and a child with tag [child+0x3c]==0x16 contributes its value [child+0x48] as the mask. So bit 0x2000 is a script-supplied mask OR'd into the first active participant's +0xf8 - a script-set flag, not an item or stat field. The C626 'item records' reading is corrected in place in two evidence files. The port evaluates packaged CScript but does not model this flag write, so the input is still not port-available and the port keeps the no-flag capacity (no change). Next: map the case to a command name and search packaged scripts for mask 0x2000. evidence/rl5-c627-node-children-mask-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2850, "iteration_id": "Iteration2850", "cycle_id": "RE-C627", "started_utc": "2026-12-21T11:46:38.097753+00:00"} -->

<!-- re-report {"iteration": 2850, "iteration_id": "Iteration2850", "cycle_id": "RE-C627", "outcome": "partial", "body_sha256": "7053f131553a6b2170d496cb0fb72906b5f0d518a21aca3d16a1cacb27a13789"} -->
Offline join of the mask mechanism: the evaluator tag 0x30 case (0x1403a153) passes a call node whose tag-22 children are PERSON PARAMETER references (+0x48 = index; index 13 resolves to INTELLIGENCE in a packaged graph). The flags word therefore accumulates parameter indexes as bits: with the settings gate OFF it ORs the raw index and cannot produce 0x2000; only gate-ON plus index 13 would. A full scripts.pak scan finds no tag-48 call passing 0x2000 (0 hits; 8192 appears only as three plain number literals). The port already models person parameters, but the capacity object is not proven to be the participant, so no port change: the remaining join is the runtime read of mask table element 0 and the first participant's +0xf8 while the sheet is open. evidence/rl5-c627-script-param-mask-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2851, "iteration_id": "Iteration2851", "cycle_id": "RE-C627", "started_utc": "2026-12-21T11:52:24.867503+00:00"} -->

<!-- re-report {"iteration": 2851, "iteration_id": "Iteration2851", "cycle_id": "RE-C627", "outcome": "partial", "body_sha256": "aacd79f19d7a967a857d4fa976f9c4913069076d8bd4a4ec15c288ec758c6b75"} -->
Runtime join (one native start, 618 samples at 0.1 s with the sheet open on crafted-dword7): the mask table elements 0-3 are ZERO (mask and type) and the first participant's +0xf8 bit 0x2000 is 0, while the sheet displays the x1.1 capacity 44.0 and AP 32/36. The traced script mask path is therefore refuted as the source (H1 not observed), and the capacity object's flag has no identified writer. A sub-0.1 s transient fill would be missed, but no fill was ever seen and the table is not zeroed by the code read. No port change: the branch input stays unbound. Reset verified; evidence/rl5-c627-runtime-mask-zero-20261221.json.
<!-- /re-report -->
