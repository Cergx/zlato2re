# RE-C459 r1 interval review — PARTIAL; same-cycle r2 physical harness correction selected

**Decision: `revise_approach`; keep RE-C459 open as r2/G5/N1.**
`acceptance_met:false`, `gameplay_target_met:false` for the declared physical
consumer outcome, `strict_harness_acceptance_met:false`, `cycle_closed:false`,
`project_complete:false`. Baseline stays2592; review baseline becomes2594;
next2595; review by2595. No cycle close, activation or reporter.

## Accounting and retained behavior

At review entry `python tools/re_workflow.py status` returned `review_due`:
RE-C459 r1/G5/N2, baseline/review baseline2592, cycle2/10, starts2593–2594,
next2595, no unfinished or unreported ID. Canonical outcomes remain2593
`completed` and2594 `partial`; no failed or interrupted start exists. The final
interval is2593–2594,2/2. Eight ceiling starts remain.

Iteration2593 retained the C458/C386 harness extensions: complete held terminal
view, branch7634 fresh inventory detail/total, CLI stdout/stderr as bytes,
prelaunch source/resource hashes, and the shared foreground/owner input gate.
The recorded gate control is `2 OK0.000s`; the enhanced C458 harness is
`1 OK37.197s`. These are recorded results, not reviewer reruns.

Iteration2594 added `tests/c459_physical_reader.py`. Its child artifact
`runs/iteration2594-c459/physical.json` records PID6688, argv/cwd, result
`unfinished`, and empty `events`, `actions` and `shots`. No physical pointer
action, screenshot or `physical-saved.journey` was produced. Recorded
non-physical checks remain gate `2 OK0.000s`, C458 harness `1 OK37.046s`, and
evidence failures0. The C458 harness artifacts retain the exact branch7634
input SHA `c1c67b52...` and bad-terminal SHA `621cbcea...`; they do not prove
physical input.

## Source-backed defect and acceptance corrections

1. **The recorded mainloop diagnosis is too broad.** `input_play.play` calls
   `root.mainloop()` at `replay/input_play.py:9539`. The physical shim replaces
   `tkinter.Tk.mainloop`, but its `fake_mainloop` only registers
   `root.after(200, drive)` at `tests/c459_physical_reader.py:191` and returns.
   It never calls the original mainloop or pumps Tk events. Therefore the sole
   drive callback cannot execute; `STATE['result']` falls back to `unfinished`.
   The artifact does not establish that the shim itself was never entered.
   The bounded fix is to execute `drive()` directly from the shim, or otherwise
   service the callback through the real event loop, without changing the
   production viewer.
2. **The physical sequence is incomplete even after that callback fix.** After
   valid Load it goes directly to Save As. It never closes Inventory, selects
   `L10.P540_Turbernian_Commander`, uses `Go to selected actor` and
   `Open / nearest speaker`, verifies page7644/selectable replies7645/7646, or
   proves no regrant. The existing C386 child at
   `tests/test_c386_schema27_journey.py:1046-1057` supplies the source-backed
   control sequence to reproduce through real pointer/key input.
3. **Focus transitions are not yet inside the shared gate.** The shim calls
   `SetForegroundWindow`, `panel.lift()` and `panel.focus_force()` directly at
   `tests/c459_physical_reader.py:133,141-142`; its first `gate()` call occurs
   later. The unfinished run did not reach those calls, so no unsafe physical
   effect is claimed. Before any rerun, guard every foreground/focus/pointer/key
   transition with the existing control-ready/no-new-input/owner checks and
   prove refusal performs zero delivery and terminates the attempt.
4. **Physical provenance is not joined.** `physical.json` is not referenced by
   the C458 manifest, and no raw physical-child stdout/stderr or return-code
   record is retained there. The gate's `2 OK` is a method-level refusal/latch
   control, not an OS-observed foreground refusal. Fresh graphical and ordinary
   CLI readers were not run against a physical Save because that file is absent.

These are harness/admission defects, not observed failures of strict schema26,
the terminal writer/reader, the exact C457 reward guard, or production Tk.
No native/captured/admitted parity or whole-game completion follows.

## Next coherent outcome — RE-C459 r2/G5/N1

Keep the same branch7634 terminal consumer target and all accounting. In one
bounded iteration2595:

1. Repair only the retained physical harness: service the drive callback and
   place all foreground/focus/input attempts behind the existing shared gate.
   Preserve zero-delivery refusal and terminal-latch evidence; no parallel gate.
2. In a fresh `runs/iteration2595-c459` root, use real gated Win32 pointer/key
   input for launcher, Inventory, wrong-terminal Load, unchanged valid retry,
   Commander7644 reopen/no-regrant, Dismiss and visible Save As. Retain complete
   held view/session/files/attempted path and screenshots/pixel hashes at each
   named boundary. Save As must reproduce the exact strict terminal bytes.
3. Join raw child streams, PID/argv/cwd/return, ordered actions and prelaunch
   source/resource/input/output-document hashes, including the physical reader
   and gate sources. Run a distinct fresh graphical reader and an independent
   ordinary CLI reader against the written document; require page-free restore,
   exact inventory/state/resource joins and no regrant.
4. Run only the focused gate, C458 harness and directly affected schema26/
   Commander checks once after the last edit. A control/gate refusal is retained
   and reviewed at2595 without bypass or identical retry spin.

No new save schema, viewer, owner model, codec shortcut, manual reward/owner
seed, weakened validator, equipment action, P251 child55/Diary, P333, P382/P618,
aggregate suite or optimization claim. Authoritative, legacy and base roots stay
immutable. No user action is required. Optimization is UNMEASURED; the recorded
37-second harness timings are correctness results, not a performance baseline.
The operational bottleneck is the bounded physical-consumer harness, not a
measured product slowdown.

## Archives and default handoff

Verbatim pre-revision archives, copied and `cmp`-verified before replacement:

- `reviews/archive/RE-C459/task-plan-r1.md` —
  `c15525640c3b345c6082d709a6dc04f3f8186d84eba0625f24442962a131f3f2`
- `reviews/archive/RE-C459/iteration-reports-r1-to-r2.md` —
  `8a9b7f52fe2fb88bdbf3b1da45d385134261cc633a80c0f7fb319598f4fe1228`

Revision closure:
`reviews/archive/RE-C459/revision-r1-to-r2.json`. Recovery preimage:
`reviews/transitions/RE-C459-r1-to-r2.pre-revision-ready.json`. Ready revision
receipt LAST: `reviews/transitions/RE-C459-r1-to-r2.json`.

Default independently verifies the authentic specialist bridge receipt/result,
binds its run ID, runs `verify-revision` on the ready receipt, aligns factual
STATE/NEXT without rewriting owner edits, then runs `revise` with that receipt.
Do not run `verify-transition`/`activate`, reset REPORTS, create reporting or
dispatch a reporter. Preserve starts/reports2593–2594, immutable finish/evidence
bytes, r1 artifacts and all recovery preimages.

Recommended sole Current NEXT: **RE-C459 r2/G5/N1 (baseline2592; review
baseline2594; next2595, review by2595): repair the physical harness callback and
complete real gated pointer branch7634 Inventory/wrong-Load/valid-retry/
Commander7644/Save As with complete held-view, raw streams and fresh graphical/
CLI reader joins. PORT_ONLY; r1 PARTIAL at2/10; no reporter or activation.**

This review ran no test, build, formatter, game, debugger, input, capture,
activation, reporter, agent, staging or git mutation.
