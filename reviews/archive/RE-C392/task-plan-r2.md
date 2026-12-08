<!-- re-plan {"cycle_id":"RE-C392","revision":2,"status":"active","type":"Recover one native L3_1 to L3_2 handoff and consume the exact edge in the port","global_milestone":"G4","baseline_iteration":2399,"review_baseline":2400,"N":2,"latest_review":"reviews/review-RE-C392-r1.md"} -->
# RE-C392 r2 — Exact native T38 handoff and bounded port consumer

## Outcome and accounting

RE-C392 r1 is superseded, not closed. Its canonical partial start/report2400
remains preserved verbatim in `reviews/archive/RE-C392/iteration-reports-r1.md`;
the prior plan is `reviews/archive/RE-C392/task-plan-r1.md` and the revision
disposition is `reviews/archive/RE-C392/revision-r1-to-r2.json`.

Keep baseline2399 and set review baseline2400. **N2: starts2401–2402 maximum;
review by2402.** Cycle accounting is1/10. Default verifies
`reviews/transitions/RE-C392-r1-to-r2.json`, aligns STATE, then applies
`revise`; no cycle activation, REPORTS reset or reporter. Recheck
STOP/owner/workflow gates before `python tools/re_workflow.py begin --iteration 2401`.

## One integrated outcome

The port currently exposes only a resource-level `l3_1→l3_2` scene switch and
drops the player. The exact packaged edge is bound:
`tg_exit_L3_2.scr → L3_1_T38_transfer → TDSC ordinal29/36 → trigger_38.csx`
SHA `1f8f2af1e29313b5e41ab0993b7c9ba499d0fc9e0a876f1dcab5aa997a9ab235`.
R1 verifies that domain; the Client receiver bridge remains retained static
evidence, not a live object identity. Preserve the original two-part
acceptance: one native-observed handoff plus one bounded PORT_ONLY consumer.

1. **2401 — acquire one exact native handoff.** Recheck mode, STOP, ownership,
   pending gates and operator-away idle before launch. Use the existing
   disposable slot3 loader; verify the owned GoldenLand image path, exact
   slot3 SHA and loaded L3_1 screenshot. Only then foreground the owned target
   and recheck user activity. Bind the live receiver to `L3_1_T38_transfer`
   through the retained static bridge plus read-only runtime identity and a
   positive control. No click until resource, object and rectangle are
   associated; no cell-to-screen projection. Retain PID/argv/actions,
   screenshots, pre/post area key, `L3_2_e_L3_1 (24,154,7)`, actor
   identity/position and visible L3_2 frame. A refusal performs no unauthorized
   input, cleans only verified owned runtime, records the exact predicate and
   does not block the background port arm.
2. **2402 — consume only the exact edge.** Reuse `replay/travel.py`, the
   active-mask/entry readers and the existing L3_1 viewer/terminal consumer.
   Implement only `l3_1/tg_exit_L3_2.scr/l3_2/L3_2_e_L3_1`. An explicit
   PORT_ONLY active-point handoff may use the source mask, but must not claim
   native mouse/player activation parity. Retain supported actor state at the
   exact entry and preserve unrelated session state. Wrong edge, unknown
   trigger, stale target and unavailable/blocked entry refuse before mutation.
   Focused tests exercise the changed edge and its existing viewer caller,
   including a meaningful negative/refusal path.
3. **Review at 2402 or earlier achieved acceptance.** Close COMPLETED only when
   both native activation/arrival and port consumer acceptance are observed.
   If native identity/handoff remains unobserved, retain any source-backed
   port behavior but close PARTIAL at that exact native predicate. Do not
   manufacture a third start or weaken the native criterion.

## Observable acceptance

- Exact packaged edge, TDSC row, trigger resource and current Client static
  evidence are hash-pinned; parser ordinal29 is not a runtime object ID.
- One native slot3 run associates the live receiver and observes actual
  `L3_1_T38_transfer` activation and L3_2 arrival, with process identity,
  argv/actions, screenshots, pre/post area/entry/actor state and cleanup.
- The port consumer uses only the exact edge and entry. Wrong edge, unknown
  trigger, stale target and unavailable/blocked entry refuse before mutation;
  supported actor state and unrelated session state remain intact.
- Focused tests observe the changed edge and its existing viewer caller. No
  aggregate suite is required. Native parity remains limited to this one edge.

## Necessary reuse and boundaries

Reuse `tests/test_travel.py`, `tests/test_c392_t38_receiver.py`,
`replay/input_play.py`, `replay/placed_terminal.py`, `replay/travel.py`,
current TDSC/CSX/PAK readers, evidence915/917 and the existing disposable
slot-load/cleanup harness. Protected roots remain immutable; executable runtime
only `runtime/disposable/work`.

No guessed screen coordinates, broad world-map build, generalized travel,
new save schema, native parity beyond this edge, P55/Vega/Konal, quest/Diary
installation, commerce, equipment/combat or speculative optimization. User
assistance is not required. Immediate safety stop remains authoritative. Early
review is allowed for achieved acceptance, a decisive source refutation,
materially invalidated scope, necessary protected-file change or repeated
equivalent failures with no useful in-plan alternative.

Latest review: `reviews/review-RE-C392-r1.md`. G4 remains PARTIAL.
