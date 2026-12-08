<!-- re-plan {"cycle_id":"RE-C373","revision":2,"status":"active","type":"Production Journey Load transaction and panel rollback","global_milestone":"G5","baseline_iteration":2319,"review_baseline":2322,"N":2,"latest_review":"reviews/review-RE-C373-r1.md"} -->
# RE-C373 r2 — Final production Journey Load consumer proof

## Outcome and accounting

Keep RE-C373 open and complete the same production-consumer safety outcome.
R1 added panel snapshot/restore around post-install Journey publication, but
static inspection shows incomplete session/choice/child-view preservation and
no child exercised the boundary. R2 changes execution order: reproduce a
concrete mismatch through the actual production button first, repair only the
reached transaction defect, then prove identical same-button retry and one
authored continuation.

Cycle baseline 2319; starts/reports 2320–2322 remain preserved as three partial
outcomes (3/10). Review baseline 2322; **N2, starts 2323–2324 maximum**. This is
the final bounded interval: review and genuinely close at 2324 whether
acceptance is complete or partial. N is a ceiling, not a quota. This is an
in-cycle `revise_approach`, not a close: no REPORTS reset, activation or
reporter. Default verifies/applies the r1→r2 revision receipt, aligns STATE,
and passes live STOP/owner/workflow gates before
`python tools/re_workflow.py begin --iteration 2323`.

## One integrated outcome

1. **Distinct-child production RED.** Extend the retained
   `tests/c365_panel_roundtrip_child.py` pattern into a focused C373 child.
   Obtain an existing ordinary-terminal-earned schema24 document through
   `tests/c361_debt_panel_child.py`; do not hand-build a codec object. Start
   from a different valid held `l10_2` state, select the earned path and invoke
   the actual `Load journey` widget through production `input_play.main` with
   real Tk widgets and a deterministic mocked mainloop. Inject one named,
   one-shot refusal inside actual `prepare_journey_panel` after the loader
   installs and during UI publication. Assert the install preceded the fault.
   Run this child against unchanged r1 first and retain a concrete model/panel
   mismatch as RED; a source assertion, detached callable or compile result is
   not acceptance.
2. **Complete the reached transaction repair.** Stage the candidate panel
   before replacing published widgets, or snapshot and restore every published
   field. Include the existing session fields plus `walk_mode`,
   `_prepared_walk_geometry`, `_loaded_farewell`, walker `x/y/scene`, panel
   mode, ground/window goals, frame/photo, reply choices, actor/exit selector
   rows and selection, marker level/boxes, status/audio and owned
   Journal/Inventory/Party/Trade views. Do not destroy the old reply frame
   before its replacement is known to be publishable. Preserve file bytes and
   avoid duplicate installs or effects.
3. **Same-button recovery and continuation.** Restore the exact injected
   callable/read binding, then invoke the identical visible `Load journey`
   button. It must install exactly once, publish a coherent restored panel,
   open the earned P552 page16934 and consume reply16935 once with no owner,
   ledger, request, scalar or diary drift. Retain the child result and focused
   directly affected regressions.

## Observable acceptance

- A distinct child process creates real Tk widgets and invokes production
  `input_play.main`/`Load journey`. Tests may replace `Tk.mainloop` and
  deterministic drivers only; they cannot replace the production session
  loader, `journey_load` or panel consumer. No pointer, foreground or screenshot
  claim is involved.
- The injected post-install/mid-publication fault produces a named visible
  refusal. Record the injection site and prove the document installed before
  it. The unchanged-r1 control fails with the expected mismatch.
- The repaired refusal preserves an explicitly declared alias-free projection
  covering level/target/area/seed/entry, walk scene/origin/start, walker and
  prepared geometry, walk mode/loaded farewell, full Hero owner and P543
  ledger, committed map, ordered requests, scalars, view/closed view,
  presentation/delivery/publication, resumed path/invocation identity, panel
  mode/path/goals, frame pixels, choices, actor/exit selectors and selection,
  marker level/boxes, status/audio and owned Journal/Inventory/Party/Trade
  views. File bytes are identical. Status may differ only by the named refusal
  diagnostic; every other published field is equal to the pre-Load state.
- The same visible button retries successfully exactly once and reaches the
  authored continuation with only its declared progression delta. Tk callback
  exceptions are captured and empty after the named refusal is handled.
- Retain unchanged-r1 RED, repaired GREEN, child process identity, before/
  refused/after projections and file hashes. Focused directly affected
  checkpoint/panel tests pass. The broad `tests.test_tk_journey_panel`
  error/skip count is not acceptance and need not be repaired for this outcome.
- No native runtime, native save parity, foreground/input probe, screenshot,
  pointer-input or native-parity claim is part of this cycle.

## Dependent work and checkpoints

- **2323:** land the distinct-child production button regression, reach the
  post-install publication fault on unchanged r1, retain RED mismatch evidence,
  and repair only that reached boundary. If the first fault seam does not reach
  publication, adjust the seam within this same start; do not create an
  anchor-only or fixture-only milestone.
- **2324:** restore the fault binding, prove identical same-button valid retry
  and one authored continuation, reconcile focused tests/evidence, then review
  and genuinely close. This start may only finish that acceptance or repair a
  defect actually reached by it; no new schema, source census, generic
  persistence or renamed continuation.

## Necessary reuse and boundaries

Reuse `tests/c365_panel_roundtrip_child.py`, `tests/c361_debt_panel_child.py`,
existing C351/C361 earned fixtures, `replay/input_play.py` Journey Load/panel
code, and current checkpoint readers. Do not add a schema, broaden a codec,
repeat schema25/P251/source research, reopen C371 native-fixture admission, or
substitute a direct `session.run` path.

No native GoldenLand launch/debugger, native save parity, real pointer input,
screenshot claim, installed quest/Diary, commerce, generic persistence, Vega,
whole-world restore or optimization claim. Protected roots stay immutable.
Default may repair local harness issues within this outcome without review.
Early review only for achieved outcome, materially invalidated route/scope,
necessary protected-file change, repeated equivalent failures without a useful
in-plan alternative, or immediate safety stop. User assistance is not required.

At 2324, close `completed` only if the bounded production Load transaction,
complete preservation and same-button continuation are all observed; otherwise
close `partial` with the exact reached behavior. G5 remains PARTIAL.

Latest review: `reviews/review-RE-C373-r1.md`.
