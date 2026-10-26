# Iteration1260 — RE-C060 r4/G1 — PARTIAL

Resumed the existing begin at `2026-10-26T18:57:45.410562+00:00`; no duplicate start. Read-only Client tracing found the `FUN_1204cb68` branch that queries input-service argument `0x2b`. Exact bytes from the hash-pinned authoritative `Client.dll` show its false arm branches to a return epilogue, while the true arm calls `FUN_12059dac` and `FUN_120501b4` before returning. The separate direct call to GUI event handler `FUN_1205625c` is at `0x1204cf85`, beyond that return. This branch does not directly invoke the handler; its relationship to the delivered scan-code Escape and any deferred/indirect effects remains unjoined. No ordinary control identity for event `[3,0x27]` was recovered.

Server queries confirm the `gv_pause` read in `FUN_1402a2a4` gates `FUN_1402542c`, while the exact GameClock update caller/gate remains unresolved. `CallersOf(0x1405bc84)` found the vtable data reference at `0x14092bb8`, not a code caller; indirect dispatch is not excluded. No calendar-pause independence is claimed.

Authoritative Capstone decoded the pinned Client spans and verified the branch/return; disposable Ghidra queries passed positive controls, source-content checks and cleanup. No game launch, input, runtime sample, process write or product change. No new candidate is justified. Continue source tracing in Iteration1261, then complete the mandatory C060 review; acceptance remains unmet.

Evidence: `evidence/product-iteration-1260.json`.
