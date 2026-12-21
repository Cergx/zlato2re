<!-- re-reports {"cycle_id":"RE-C635","revision":2,"review_baseline":2879,"N":3} -->

# Active autonomous RE iteration reports

<!-- re-start {"iteration": 2877, "iteration_id": "Iteration2877", "cycle_id": "RE-C635", "started_utc": "2026-12-21T14:10:05.758769+00:00"} -->

<!-- re-report {"iteration": 2877, "iteration_id": "Iteration2877", "cycle_id": "RE-C635", "outcome": "partial", "body_sha256": "c6d8379cd1f127234602ee332f8a40df3e6e5bf7c8efd9c1920fa14a318263ee"} -->
Caller-writer intersection (leg 1): the modifier manager FUN_14007fb0 has 51 call SITES in 42 distinct caller FUNCTIONS; intersected with the 35 triple-field container writers the result is EMPTY - no caller of the manager writes its container. Correction: the 2876 report's "51 callers" counted call sites. Implication: the population site belongs to the container's owner, not the manager's callers, so the sheet anchor must come from that owner. Limits: a negative over the caller set only, it does not name the appender; the 30->20 drop stays unexplained. No port change. evidence/rl5-c635-caller-writer-intersection-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2878, "iteration_id": "Iteration2878", "cycle_id": "RE-C635", "started_utc": "2026-12-21T14:11:21.268302+00:00"} -->

<!-- re-report {"iteration": 2878, "iteration_id": "Iteration2878", "cycle_id": "RE-C635", "outcome": "partial", "body_sha256": "fe616202337ca8bff70861753368d83aea9760265ab7da44629de490eec7d524"} -->
Container-owner leg (bounded): the 42 callers of FUN_14007fb0 are one dense family of small methods (0x14009598-0x1400d6e0). The sampled caller FUN_14009598 (body [14009598, 1400967c]) calls the manager with only (float expression, 0x19) visible; the container pointer arrives as a hidden this/stack value (in_stack_00002c78) whose provenance the decompilation does not establish. Note: FUN_14007e20 was decompiled first by mistake - it is not a caller. Limits: appender still unnamed; next step is the entry asm of FUN_14007fb0 to see what fills in_stack_00002c78; the 30->20 drop is unexplained. No port change. evidence/rl5-c635-container-owner-leg-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2879, "iteration_id": "Iteration2879", "cycle_id": "RE-C635", "started_utc": "2026-12-21T14:12:57.680021+00:00"} -->

<!-- re-report {"iteration": 2879, "iteration_id": "Iteration2879", "cycle_id": "RE-C635", "outcome": "partial", "body_sha256": "f667588655138d16352ad7d790723ba2dd48a7bbddffdaa9b8587846bc54ba32"} -->
Container-pointer provenance: FUN_14007fb0's prologue (capstone via pe_map) is a thiscall - push ecx; stack probe 0x2c8c; mov ecx,[esp+0x2c8c] restores this. The decompiler's in_stack_00002c78 sits at frame offset 0x2c78, below the saved slot at 0x2c8c, so it is a frame LOCAL derived from this, not an extra stack argument: the container belongs to the caller-class object. Limits: appender still unnamed; the 30->20 drop unexplained. No port change. evidence/rl5-c635-container-provenance-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2880, "iteration_id": "Iteration2880", "cycle_id": "RE-C635", "started_utc": "2026-12-21T14:17:31.040671+00:00"} -->

<!-- re-report {"iteration": 2880, "iteration_id": "Iteration2880", "cycle_id": "RE-C635", "outcome": "partial", "body_sha256": "63ba110e1551b7deace22c3487b6ad1c39d69267577fab50a312067fe5825ccc"} -->
Owner-class enumeration step 1 (structural, from the retained FUN_14007e20 decompile): the dispatches are vtable+4(param_1) returning a record pointer, vtable+0xc(), and vtable+0x10(this + 0x40). So the container triple [0x11]/[0x12]/[0x13] = this+0x44/+0x48/+0x4c is the body of a SUB-OBJECT at this+0x40 with its own vtable: [this+0x40] vtable, +0x44 base, +0x48 count, +0x4c byte table. The appender is a method of that sub-object's class, reached through vtable+0x10. Named step-2 candidates: the +0x40 vtable's slot 0x10 target and its other slots as append candidates. Limits: the vtable ADDRESS is unknown so no target is named yet; the 30->20 drop is unexplained. No port change. evidence/rl5-c635-owner-subobject-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2881, "iteration_id": "Iteration2881", "cycle_id": "RE-C635", "started_utc": "2026-12-21T14:18:33.202864+00:00"} -->

<!-- re-report {"iteration": 2881, "iteration_id": "Iteration2881", "cycle_id": "RE-C635", "outcome": "partial", "body_sha256": "350e34bc9295a1af18e7f4e90381c28c8320e236bf230c31c49ed5dc6cfed6c6"} -->
Vtable-address scan (bounded negative): over Server.dll .text, no store of a .rdata pointer to [reg+0x40] exists in either the immediate form or a register-flow window (0 hits each), while the positive control - the same scan at disp 0 - finds 7 immediate stores, so the decoder works and the +0x40 zero is meaningful. The sub-object vtable is thus not set by those forms in .text; the module also has a .text1 section that was NOT scanned (named next step). Other forms (memcpy/struct copy, computed-pointer ctor) are not excluded. Limits: vtable address unknown, no slot target named, 30->20 drop unexplained. No port change. evidence/rl5-c635-vtable-scan-negative-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2882, "iteration_id": "Iteration2882", "cycle_id": "RE-C635", "started_utc": "2026-12-21T14:20:04.870032+00:00"} -->

<!-- re-report {"iteration": 2882, "iteration_id": "Iteration2882", "cycle_id": "RE-C635", "outcome": "partial", "body_sha256": "ecc07d4b30e7ce74b362f0fe1ef9288915ce0c232e2aa14e9550e84da5453d69"} -->
Corrected vtable scan (supersedes 2881): pe_map sections are (name, vsize, sva, rsize, raw) with sva an RVA - the 2881 scan had sliced the wrong bytes at the wrong address, so its negative and control are invalid. Re-scanning BOTH code sections (.text, .text1): positive control 686 disp-0 immediate stores; 9 stores of a data pointer to [reg+0x40]; NONE of those tables has a code pointer at slot 0x10 - no sub-object vtable among them. Limits: struct-copy/computed-pointer forms not excluded; vtable address still unknown; 30->20 drop unexplained. No port change. evidence/rl5-c635-vtable-scan-corrected-20261221.json.
<!-- /re-report -->
