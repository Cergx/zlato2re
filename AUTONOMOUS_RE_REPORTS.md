<!-- re-reports {"cycle_id":"RE-C626","revision":1,"review_baseline":2842,"N":6} -->

# Active autonomous RE iteration reports

<!-- re-start {"iteration": 2843, "iteration_id": "Iteration2843", "cycle_id": "RE-C626", "started_utc": "2026-12-21T11:11:40.905242+00:00"} -->

<!-- re-report {"iteration": 2843, "iteration_id": "Iteration2843", "cycle_id": "RE-C626", "outcome": "partial", "body_sha256": "adb89d351af9d405bd58bdd4310bd93c95ccff744f0080da5671b69763da6220"} -->
Town sheet read on crafted-dword7 (the read C625 never took, held-I in the disposable runtime): the sheet shows AP 32/36 and Вес 48.2/44 - capacity 44.0, the x1.1 value, in TOWN without combat. The combat-context reading of the branch is therefore WITHDRAWN (the C625 claim was an inference from actor sampling, now refuted by the direct read; the actor's flag still never flips). The port's no-flag 40.0/36/28 does not match this native town sheet, but the branch input is unidentified: surviving rivals are level-correlated or saved-source. No formula change, no level fit (plan rule). R_skill6 and the gate rival are refuted by the frame. Reset verified; evidence/rl5-c626-town-sheet-x1_1-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2844, "iteration_id": "Iteration2844", "cycle_id": "RE-C626", "started_utc": "2026-12-21T11:21:12.959168+00:00"} -->

<!-- re-report {"iteration": 2844, "iteration_id": "Iteration2844", "cycle_id": "RE-C626", "outcome": "partial", "body_sha256": "1ff60946e6891f2881152e1056b82eb64375de0418237d9bbe1c457867621237"} -->
Static continuation on the x1.1 input: the sheet-cluster setter for person+0xf8 found (gate-aware, mask parameter, ORs the bit), but a join of all world-table person rows over 47 samples shows NO person carrying bit 0x2000 - the branch object is display-side. The setter's callers need the function entry, which the flat disassembly could not give (switch-case region); the next static step is a Ghidra CallersOf. No port change; the town sheet (44.0 vs port 40.0) stays the open discrepancy. evidence/rl5-c626-flags-setter-lead-20261221.json.
<!-- /re-report -->
