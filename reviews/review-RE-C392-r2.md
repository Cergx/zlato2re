# RE-C392 r2 review — CLOSE PARTIAL; select RE-C393 port-only exact-edge consumer

**Decision: `close_partial`.** RE-C392 final r2 closes at2/10 with canonical partial starts/reports2400–2401 preserved. `acceptance_met:false`, `gameplay_target_met:false`; G4 and `project_complete:false`. Select RE-C393 r1/G4/N2, baseline/review baseline2401, next2402, review by2403. One C392 reporter is required after verified successor activation and before C393 RE continuation.

## Actual behavior and limits

- The exact packaged domain remains bound: `tg_exit_L3_2.scr → L3_1_T38_transfer → TDSC (5,38,2343,490,17)`, rectangle `[2343,490,88,88]`, 4159 active strict-interior pixels and `trigger_38.csx` SHA `1f8f2af1e29313b5e41ab0993b7c9ba499d0fc9e0a876f1dcab5aa997a9ab235`. Parser ordinal29 is not a runtime object ID.
- Production `replay/input_play.py:4525-4543` still performs only a resource-level scene switch and sets `player=None`. `tests/test_travel.py:31-54` observes destination dimensions, entry and lightmap, not an actor handoff. The port arm did not start.
- R2/2401 rechecked owner pid7936, no STOP, operator idle3866s and slot3 base/work SHA `b5aaab2dbc98b54a7a54ad913433cd9c7cfbc80f86f1c35948087504632827c4`. No owned in-tree GoldenLand target was foreground, so no launch, foreground change, pointer movement, input or capture occurred. Live receiver identity, T38 activation and L3_2 arrival remain unobserved.
- **R2 did not correct the pre-launch gate defect.** Evidence2401 still treats absence of an owned foreground target as a reason to withhold the owned launch, although target identity/foreground are post-launch predicates. `tests/test_c392_t38_receiver.py:56-63` encodes the same invalid ordering. This is a repeated local harness defect, not evidence that the native route is unavailable or that operator assistance is required.
- R1's recorded focused result remains one test OK0.491s. R2 was a gate probe only. No product code, native behavior, port behavior, screenshot or graphical acceptance was added. Assignment context: HEAD `921f18021b`; evidence validator0 failures over2730 files. Optimization UNMEASURED.

## Decision and correction

Close at the plan's named native predicate without weakening it. Two starts produced the same zero-effect pre-launch refusal; another native attempt without repairing the harness would repeat an equivalent failure. Preserve the static domain and the refusal, but do not call either a live receiver/handoff result.

The unfinished background port arm is a distinct, independently useful consumer outcome. RE-C393 explicitly accepts PORT_ONLY behavior only; it does not rename the native goal, claim native parity or transfer C392's unused ceiling starts. A future native attempt must first separate pre-launch away/idle/STOP/owner checks from post-launch owned-image/window/foreground/screenshot checks and demonstrate the corrected order.

## RE-C393 executable outcome

1. **2402 — exact source/caller handoff.** Reuse `replay/travel.py`, `native_trigger_domain`, `entry_point`, `walk_admission`'s existing `PERSON_UNIT` entry conversion and the current `replay/input_play.py` scene-switch caller. Implement only `l3_1/tg_exit_L3_2.scr/l3_2/L3_2_e_L3_1`. Use an explicit source-backed active point, resolve the exact destination entry, and publish a non-null supported `Player` at the converted entry. Preserve unrelated session populations. Wrong edge, unknown trigger, stale target and unavailable/blocked entry must refuse before mutation.
2. **2403 — intended-consumer acceptance.** Exercise the real viewer control/caller through L3_1 to the visible L3_2 frame with `L3_2_e_L3_1 (24,154,7)` and supported actor state retained. Observe one meaningful refusal and same-receiver valid retry. Focused tests cover the changed edge and existing caller; no aggregate suite or native launch is required.
3. **Review by2403.** Close COMPLETED only for this bounded PORT_ONLY consumer contract. Native receiver/hit-test/activation/arrival and native actor landing remain explicitly unobserved and parked.

No guessed screen coordinates, generalized travel, new save schema, P55/Vega/Konal, quest/Diary installation, commerce, equipment/combat, native parity claim or speculative optimization. User assistance is not required.

## Default handoff

Keep `Iteration: 2401`, mode, STOP, ownership, role mappings, canonical starts/reports2400–2401 and searchable STATE history. Record **RE-C392 final r2 CLOSED PARTIAL at2/10 (PORT_ONLY)**: exact packaged T38 domain retained; r2 repeated the invalid pre-launch foreground refusal; no launch/input/capture, live receiver, native handoff or port consumer acceptance. Independently verify the strategist bridge receipt/result, run `verify-transition` with `reviews/transitions/RE-C392-to-RE-C393.json`, align factual STATE/NEXT, then `activate` with the same receipt. Dispatch and acknowledge one C392 reporter using `reviews/archive/RE-C392/reporter-inputs.json` and a fresh parent-clock `recorded_utc` before begin2402. Sole NEXT after reporting: **RE-C393 r1/G4/N2 — next2402, review by2403: integrate and verify only the exact PORT_ONLY L3_1→L3_2 consumer with supported actor state and pre-mutation refusals; native T38 parity remains parked.**
