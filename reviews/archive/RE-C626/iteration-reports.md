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

<!-- re-start {"iteration": 2845, "iteration_id": "Iteration2845", "cycle_id": "RE-C626", "started_utc": "2026-12-21T11:24:05.876915+00:00"} -->

<!-- re-report {"iteration": 2845, "iteration_id": "Iteration2845", "cycle_id": "RE-C626", "outcome": "partial", "body_sha256": "378b09432ff4122f6a6a54d18938d8538f8d312996806212619db3b71c2fe722"} -->
Ghidra follow-up on the person+0xf8 setter: FUN_14009b38 has one caller (0x14041298) that ORs the mask from the runtime table at 0x14089740 (element 0) into the person from the world; that table is filled per slot from item records (type 0x16 at [item+0x3c], mask at [item+0x48]) and is zero at load. The chain is documented but the x1.1 input is NOT identified (runtime mask, no proven join to the sheet object). No port change; the town sheet mismatch stays open. evidence/rl5-c626-setter-caller-mask-table-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2846, "iteration_id": "Iteration2846", "cycle_id": "RE-C626", "started_utc": "2026-12-21T11:31:00.593745+00:00"} -->

<!-- re-report {"iteration": 2846, "iteration_id": "Iteration2846", "cycle_id": "RE-C626", "outcome": "partial", "body_sha256": "6b87fe1c6cf496705e5d647a8f7458feb95dbfe6b8689f854bfb2258e6d913c9"} -->
Level-edit sheet read (second and final native sheet read of the cycle), one dword changed on crafted-dword7: XP 19389 -> 900 (level 4). The sheet still shows the x1.1 capacity branch - Вес 48.2/37.8 = (34.4 from the native's own level-4 constitution 9) x 1.1 - so the level rival is REFUTED and the input is a save/runtime value the XP edit did not change. The port shows 38.4 (constitution 11) vs the native 37.8 - the worn-effect gate boundary (C619/C623), and the port AP max 38 vs native 32 the same. Caveat: the XP edit also clamps stats, so it is not a pure level edit, but the level fell 20 -> 4 while the branch stayed on. What in the save sets the flag is still unidentified (lead: setter mask table from item type 0x16 records). Reset verified; evidence/rl5-c626-level-edit-x1_1-stays-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2847, "iteration_id": "Iteration2847", "cycle_id": "RE-C626", "started_utc": "2026-12-21T11:32:59.619633+00:00"} -->

<!-- re-report {"iteration": 2847, "iteration_id": "Iteration2847", "cycle_id": "RE-C626", "outcome": "partial", "body_sha256": "147c70cf323291f8a52a745f0973413daaf8736fa67d53b7b8e5a597817700ba"} -->
Chain extension (static, three Ghidra queries): the +0xf8 mask is OR'd into the FIRST ACTIVE PARTICIPANT of the world (participant bitmask), the mask table is filled from an object's +0x18 item list by FUN_14038fa8 (item type [item+0x3c]=0x16 -> mask [item+0x48]), whose only caller is FUN_14039888 (then dispatches by id through DAT_14088ddc). The chain is one hop from the item list; which list object, whether a worn item carries 0x2000, and any port-available input remain unbound. No native session, no port change. evidence/rl5-c626-participant-mask-chain-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2848, "iteration_id": "Iteration2848", "cycle_id": "RE-C626", "started_utc": "2026-12-21T11:34:00.849780+00:00"} -->

<!-- re-report {"iteration": 2848, "iteration_id": "Iteration2848", "cycle_id": "RE-C626", "outcome": "partial", "body_sha256": "6c33c02e200462e116a6ddebac771cd4a9562645c1c6a069171f9abe44fd39d1"} -->
Final static step of the cycle: the mask-table filler FUN_14039888 is called from the CScript evaluator family (FUN_1403a010 - the node evaluator the port already documents - and FUN_1403a914). The x1.1 capacity input is script-driven participant state, not a simple save stat; no port-available input is bound and no port change follows. The port keeps the no-flag capacity for its out-of-combat surfaces; the native town sheet difference on crafted-dword7 (44.0 vs 40.0) would need the script state. evidence/rl5-c626-mask-filler-callers-20261221.json.
<!-- /re-report -->
