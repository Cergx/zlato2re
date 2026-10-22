# Iteration 1118 — RL_5 checkpoint reader admission corrected (RE-C042 r2)

**Outcome: partial.** The checkpoint reader now rejects duplicate roster members, Boolean/floating schema values, and non-integer camera/world/cell coordinates. The writer applies the same strict integer-pair validation before serialization. This corrects the Iteration 1117 admission summary: duplicate roster uniqueness had only been checked on write, not decode; schema equality had accepted `true` and `1.0` as schema 1.

The viewer CLI help and `replay/README.md` now document Kotar and RL_5 checkpoint profiles and the PORT_ONLY/resource-bound limits. Thirteen focused checkpoint tests passed, including decoded duplicate-roster refusal, exact schema type, and writer/reader coordinate type boundaries. `python -m replay.input_play --help` exposes both profiles. The complete suite passed: 502 tests, `TOTAL OK`.

The attempted retained-harness arms for an unconfigured writer/resume and restore ablation did not produce an accepted checkpoint or resume. Their outputs under the older Iteration 1114 run tree are failed harness diagnostics, not new acceptance evidence. This iteration does not claim the r2 matrix, restore ablation/recovery, source refusal/retry, or previous-good-file preservation. The original C042 acceptance remains open; continue the bounded matrix and review by Iteration 1119.
