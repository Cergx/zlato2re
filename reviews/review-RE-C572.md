# RE-C572 r1/G3 — Partial; RE-C573 stays paused

**Close partial, 1/1 (2672).** Zero game sessions by design; no launch, input or save/settings/HKCU writes. No playable, admitted or PORT_ONLY behavior added. G3/G4 stay partial; RL_24/P55/Diary remain parked.

**Game-confirmed, retained C530 only:** A manual shot consumed one bolt (50→49) in the flags-2114 combat window. Space followed; combat ended at flags 66. That is not a matched in-combat off-turn sample or a numeric shot-cost observation. [C530 review](review-RE-C530.md).

**Offline only:** At Server `0x140177cb` and `0x14017afc`, signed `jg` refuses when the `FUN_1400a014` result exceeds actor `+0x1504`; equality passes this comparison, not the whole request. C552's AP digits and a separate actor-field sample support, but do not prove, the remaining-AP interpretation. The ordinary-shot arm is not bound. [Iteration evidence](../evidence/product-iteration-2672.json).

**First gap:** No independent managed-hero turn predicate or same-request numeric cost/AP join. One proposed observation, not authorized: in one session compare the independently identified active actor before/after a pass while combat remains active, and read the managed hero's available AP and actual cost at one admitted ordinary shot. Do not retry the unchanged gate.

**Timing:** Work/accounting 44.02 s (durable start to canonical report write; search alone untimed). Closing is timed separately in the [ready receipt](transitions/RE-C572-to-RE-C573.json). After verification and accounting-only activation, one C572 result, then pause. C571 has no reporter; prior acknowledgements stand.
