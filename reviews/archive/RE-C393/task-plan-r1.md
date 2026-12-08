<!-- re-plan {"cycle_id":"RE-C393","revision":1,"status":"active","type":"Integrate and verify one exact PORT_ONLY L3_1 to L3_2 consumer with supported actor state","global_milestone":"G4","baseline_iteration":2401,"review_baseline":2401,"N":2,"latest_review":"reviews/review-RE-C392-r2.md"} -->
# RE-C393 r1 — Exact PORT_ONLY L3_1→L3_2 consumer

## Outcome and accounting

RE-C392 final r2 is CLOSED PARTIAL at2/10. Canonical partial starts/reports
2400–2401 are preserved in `reviews/archive/RE-C392/iteration-reports-r2.md`;
the final plan, closure, review and reporter inputs are
`reviews/archive/RE-C392/task-plan-r2.md`,
`reviews/archive/RE-C392/closure.json`, `reviews/review-RE-C392-r2.md` and
`reviews/archive/RE-C392/reporter-inputs.json`.

Keep baseline/review baseline2401. **N2: starts2402–2403 maximum; review by2403.**
Cycle accounting is0/10 at activation. Default verifies
`reviews/transitions/RE-C392-to-RE-C393.json`, aligns STATE, then applies
`activate`; one C392 reporter must be verified and acknowledged before begin2402.
Recheck STOP/owner/workflow/reporting gates before substantive work.

## One coherent consumer outcome

The current viewer control loads packaged `l3_2` and sets `player=None`
(`replay/input_play.py:4525-4543`). The exact source domain and destination entry
are already bound:
`l3_1/tg_exit_L3_2.scr → L3_1_T38_transfer → TDSC (5,38,2343,490,17) →
trigger_38.csx` SHA `1f8f2af1e29313b5e41ab0993b7c9ba499d0fc9e0a876f1dcab5aa997a9ab235`;
destination `l3_2/L3_2_e_L3_1 (24,154,7)`.

Deliver one bounded PORT_ONLY consumer that validates that exact tuple, uses a
deterministic strict-interior active source point from the packaged mask, loads
the destination and publishes a non-null supported `Player` at the exact entry.
This is calculated port behavior, not native mouse/player activation or landing
parity. The native T38 receiver/handoff criterion remains unobserved and parked.

1. **2402 — exact source/caller handoff.** Reuse `replay/travel.py`,
   `native_trigger_domain`, `entry_point`, `walk_admission`'s existing
   `PERSON_UNIT` entry conversion and the current `replay/input_play.py`
   scene-switch caller. Implement only the exact source/script/target/entry
   tuple. Select a deterministic active point from `active_points` or
   `representative_point`; do not guess screen coordinates. Validate the
   destination resource, lightmap, entry and supported actor placement before
   mutation. Wrong edge, unknown trigger, stale target and unavailable/blocked
   entry refuse without changing scene, actor or unrelated session state.
   Retain the static C392 domain assertions but remove the invalid pre-launch
   foreground refusal from this cycle's acceptance path.
2. **2403 — intended-consumer acceptance.** Exercise the real viewer
   control/caller from L3_1 to the visible L3_2 frame. Observe the exact entry,
   non-null supported actor state and preserved unrelated session populations.
   Observe one meaningful pre-mutation refusal and a same-receiver valid retry.
   Focused tests cover the changed edge and its existing viewer caller; no
   aggregate suite is required.
3. **Review at 2403 or earlier achieved acceptance.** Close COMPLETED only for
   this bounded PORT_ONLY consumer contract. If the exact consumer or actor
   publication cannot be observed, close PARTIAL at that predicate; do not
   manufacture extra starts or claim native parity.

## Observable acceptance

- Exact packaged edge, TDSC row, trigger resource/hash, active source point and
  destination entry are mechanically pinned; parser ordinal29 is not a runtime
  object ID.
- The production viewer caller loads only `l3_2`, resolves
  `L3_2_e_L3_1 (24,154,7)`, displays the destination and publishes supported
  actor state at the existing port entry conversion.
- Wrong edge, unknown trigger, stale target and unavailable/blocked entry each
  refuse before mutation; scene, actor and unrelated session state remain
  intact. A valid same-receiver retry performs exactly one handoff.
- Focused regression observes the changed edge and existing caller, including
  one meaningful negative/refusal path. No native launch, debugger, foreground,
  pointer input or capture is part of this cycle.

## Necessary reuse and boundaries

Reuse `tests/test_travel.py`, the static domain portion of
`tests/test_c392_t38_receiver.py`, `replay/input_play.py`, `replay/travel.py`,
`replay/walk_admission.py`, current TDSC/CSX/PAK/entry readers and evidence2400/
2401. Protected roots remain immutable; no executable runtime is required.

No native parity claim, native launch/input/capture, guessed screen coordinates,
generalized travel, new save schema, P55/Vega/Konal, quest/Diary installation,
commerce, equipment/combat or speculative optimization. User assistance is not
required. Immediate safety stop remains authoritative. Early review is allowed
for achieved acceptance, decisive source refutation, materially invalidated
scope, necessary protected-file change or repeated equivalent failures with no
useful in-plan alternative.

Latest review: `reviews/review-RE-C392-r2.md`. G4 remains PARTIAL.
