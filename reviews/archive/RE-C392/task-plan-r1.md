<!-- re-plan {"cycle_id":"RE-C392","revision":1,"status":"active","type":"Recover native L3_1 to L3_2 trigger/handoff and consume the exact edge in the port","global_milestone":"G4","baseline_iteration":2399,"review_baseline":2399,"N":3,"latest_review":"reviews/review-RE-C391-r1.md"} -->
# RE-C392 r1 — Native L3_1→L3_2 handoff and exact port entry

## Outcome and accounting

RE-C391 final r1 is CLOSED PARTIAL at1/10. Its canonical partial start/report
2399 is preserved verbatim in `reviews/archive/RE-C391/iteration-reports-r1.md`;
final plan, closure and review are `reviews/archive/RE-C391/task-plan-r1.md`,
`reviews/archive/RE-C391/closure.json` and `reviews/review-RE-C391-r1.md`.
The nine unused C391 ceiling starts do not transfer.

Keep baseline/review baseline2399. **N3: starts2400–2402 maximum; review by2402.**
Cycle accounting starts0/10. Default verifies
`reviews/transitions/RE-C391-to-RE-C392.json`, aligns STATE, activates, then
dispatches and acknowledges one C391 reporter. Recheck STOP/owner/workflow
gates before `python tools/re_workflow.py begin --iteration 2400`.

## One integrated outcome

The existing port exposes an exact resource-level `l3_1→l3_2` scene switch, but
not a native-backed trigger/actor handoff. Configured slot3 is a supported
L3_1 native fixture. The packaged edge is already uniquely joined:
`tg_exit_L3_2.scr → L3_1_T38_transfer → TDSC ordinal29/36 → trigger_38.csx`
SHA `1f8f2af1e29313b5e41ab0993b7c9ba499d0fc9e0a876f1dcab5aa997a9ab235`.
Recover that one native contract and consume only this edge.

1. **2400 — bind the exact native receiver.** Reuse evidence915/917,
   `native-client-tdsc-consumers-20260916.json` and the current packaged
   resolver. Trace `L3_1_T38_transfer` from the TDSC/resource descriptor to the
   live Client hit-test object and `WD_LoadArea` handoff. Use static dataflow
   plus read-only runtime identity from exact slot3; retain source/resource
   hashes and a positive control. No click until object and rectangle are
   associated; no guessed cell-to-screen projection.
2. **2401 — execute one native handoff.** Under the operator-away, foreground,
   idle and screenshot/state gates, load exact slot3, verify the target object
   immediately before one state-gated gesture, and retain pre/post area key,
   entry `L3_2_e_L3_1 (24,154,7)`, actor identity/position and visible L3_2
   frame. A gate refusal performs no launch/foreground/pointer/input and closes
   partial at that exact predicate.
3. **2402 — consume only the proven edge.** Integrate the exact native-backed
   edge into the existing L3_1 viewer/ordinary consumer with exact entry and
   supported actor-state retention. Add wrong-edge/unknown-trigger refusals
   and focused consumer tests. If native handoff is not obtained, do not
   speculate; review early.

## Observable acceptance

- Exact packaged edge, TDSC row, trigger resource and native live receiver are
  bound with hashes and a positive control; parser ordinal29 is not treated as
  a runtime object ID.
- One native slot3 run observes the actual `L3_1_T38_transfer` activation and
  L3_2 arrival, or stops before input at a named gate/unbound receiver. Actual
  process identity, argv/actions, screenshots, pre/post area/entry/actor state
  and source/resource hashes are retained.
- The port consumer uses only the proven edge and exact entry; wrong edge,
  unknown trigger and stale target refuse before mutation. Supported actor
  state and unrelated session state remain intact.
- Focused tests observe the changed edge and its existing viewer caller. No
  aggregate suite is required. Native parity is limited to this one edge.

## Necessary reuse and boundaries

Reuse `tests/test_travel.py`, `replay/input_play.py`'s existing L3_1/L3_2 scene
switch, `replay/travel.py`, current TDSC/CSX/PAK readers, evidence915/917 and
the existing disposable slot-load/cleanup harness. Protected roots remain
immutable; executable runtime only `runtime/disposable/work`.

No guessed screen coordinates, broad world-map build, generalized travel,
new save schema, native parity beyond this edge, P55/Vega/Konal, quest/Diary
installation, commerce, equipment/combat or speculative optimization. User
assistance is not required. Immediate safety stop remains authoritative. Early
review is allowed for achieved acceptance, a decisive source refutation,
materially invalidated scope, necessary protected-file change or repeated
equivalent failures with no useful in-plan alternative.

Latest review: `reviews/review-RE-C391-r1.md`. G4 remains PARTIAL.
