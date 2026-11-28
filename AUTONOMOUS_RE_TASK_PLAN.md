<!-- re-plan {"cycle_id":"RE-C373","revision":1,"status":"active","type":"Production Journey Load transaction and panel rollback","global_milestone":"G5","baseline_iteration":2319,"review_baseline":2319,"N":3,"latest_review":"reviews/review-RE-C372.md"} -->
# RE-C373 r1 — Production Journey Load transaction and panel rollback

## Outcome and accounting

Repair one source-inspected production-consumer safety defect: after a Journey
Load installs a validated document, a reached `prepare_journey_panel` refusal can
leave restored model state behind partially published or stale panel state.
`journey_load` currently restores only a listed subset of session attributes and
does not restore/re-render the frame, choices, selectors, markers or child views.

Use the existing C365 distinct-child pattern: real Tk root/panel widgets, a
deterministic `Tk.mainloop`, captured `PlacedTerminalSession`, and invocation of
the actual `Load journey` button. This is window-free production integration,
not pointer/visual/native acceptance. All results remain PORT_ONLY.

Cycle baseline 2319; review baseline 2319; **N3, starts 2320–2322 maximum**.
C372 closes partial at 5/10; none of its starts/reports is reset, renamed or
carried into C373. Default verifies/activates this transition and acknowledges
one C372 reporter before `python tools/re_workflow.py begin --iteration 2320`.

## One integrated outcome

1. **Retained production child and old-boundary RED.** Add a focused child
   harness based on `tests/c365_panel_roundtrip_child.py`. Start from an existing
   ordinary-terminal-earned schema23 or schema24 document, never a hand-built
   codec object. In a fresh child, invoke `input_play.main`, capture the real
   production panel/session, move to a different valid live state, select the
   earned file and invoke the actual `Load journey` widget. Inject a one-shot
   failure inside `prepare_journey_panel` after the loader installs but during
   UI publication. The regression must fail on the current boundary by observing
   a concrete model/panel/file mismatch; a source-only assertion or detached
   callable is not acceptance.
2. **Complete transaction repair.** Repair only the reached defect. Either stage
   the complete candidate session and panel before publication, or retain and
   restore a complete session/panel snapshot and re-render after refusal. The
   snapshot must include the existing declared fields plus walker `x/y/scene`,
   `walk_mode`, `_prepared_walk_geometry`, `_loaded_farewell`, panel mode,
   ground goal/window goal, frame/photo, choices, actor/exit selector rows and
   selection, marker level/boxes, status, and owned Journal/Inventory/Party/
   Trade views. Preserve file bytes and avoid duplicate installs or effects.
3. **Same-button recovery and continuation.** Restore the exact injected
   callable/read binding, then invoke the identical `Load journey` button again.
   It must perform exactly one valid install, publish a coherent panel, and play
   one authored continuation from the restored document with no owner, ledger,
   request, scalar or diary drift. Retain the child result and focused directly
   affected regressions.

## Observable acceptance

- A distinct foreground-free process creates real Tk widgets and invokes the
  production `input_play.main`/`Load journey` path. Tests may replace only
  `Tk.mainloop` and deterministic drivers; they cannot replace the production
  session loader or panel consumer.
- The injected post-install/pre-publication or mid-publication fault produces a
  named visible refusal. Complete pre/refused/post model, panel and file-byte
  comparisons are equal; no stale photo, choices, selectors, markers, child view
  or hidden installed page remains.
- The same visible button retries successfully exactly once and reaches one
  authored continuation with only its declared progression delta.
- The retained regression is RED on the pre-fix boundary and GREEN after repair;
  directly affected checkpoint/panel tests pass. No aggregate suite or
  optimization claim is required.
- No native runtime, foreground/input probe, screenshot, pointer-input or
  native-parity claim is part of this cycle.

## Dependent work and checkpoints

- **2320:** land the distinct-child production widget harness, earn/select the
  existing supported document, reach the post-install panel-publication fault,
  and retain the old-boundary RED plus complete mismatch evidence. Repair only
  if the defect is reached in this start.
- **2321:** implement the complete transaction boundary and focused regression;
  prove exact model/panel/file restoration and callable/read-binding recovery.
- **2322:** run the same-button valid retry and one authored continuation in a
  fresh child, reconcile directly affected tests/evidence, then review and close
  honestly. If the boundary is not reached, 2322 may only repair that same route
  and run its consumer; another gate, anchor or codec-only start is not allowed.

## Necessary reuse and boundaries

Reuse `tests/c365_panel_roundtrip_child.py`, existing C351/C361 earned fixtures,
`replay/input_play.py` Journey Load/panel code, and current checkpoint readers.
Do not add a schema, broaden a codec, repeat schema25/P251/source research,
reopen C371 native-fixture admission, or substitute a direct `session.run` path.

No native GoldenLand launch/debugger, native save parity, real pointer input,
screenshot claim, installed quest/Diary, commerce, generic persistence, Vega,
whole-world restore or optimization claim. Protected roots stay immutable.
Default may repair local harness issues within this outcome without review.
Early review only for achieved outcome, materially invalidated route/scope,
necessary protected-file change, repeated equivalent failures without a useful
in-plan alternative, or immediate safety stop. User assistance is not required.

At N3, close `completed` only if the bounded production Load transaction,
complete preservation and same-button continuation are all observed; otherwise
close `partial` with the exact reached behavior. G5 remains PARTIAL.

Latest review: `reviews/review-RE-C372.md`.
