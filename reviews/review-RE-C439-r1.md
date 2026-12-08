# RE-C439 r1 review — PARTIAL; revise the non-focusing acceptance method

**Decision: `revise_approach`; same RE-C439 r2/G1/N1.**
`acceptance_met:false`, `cycle_closed:false`, `project_complete:false`.
Baseline2536; r1 review baseline2536; final interval2537–2539,3/3; cycle3/10.
All three canonical starts/reports remain `completed`; no failed, interrupted or
unfinished ID exists. R2 review baseline2539, next2540, review by2540. Seven
ceiling starts remain. No cycle close, REPORTS reset, activation or reporter.

## Actual behavior retained

The selected production `input_play` tests exercise real Tk widgets under a
mocked mainloop. The Commander route earns and displays Hero money995/sword1 and
recipient `L10.P543_Anarchists_Agent/MON_1_0_1=5`; it checks selector`1`, invalid
`9:9`, same-control retry, held Load/Restart identity, failed-Load view/selector/
detail/checkpoint preservation and a one-shot real packaged-description reader
failure with whole-section refusal and exact recovery. C301 loads the pinned
schema16 fixture and checks carried rows/detail/total, movement preservation,
Restart and Kotar continuation. The schema26 consumer checks saved/refused/
restored/reopened/fresh state and recipient-reader recovery. No product change
was needed in C439.

Fresh child14060 with distinct parent23624 returned0. Raw stderr records
`Ran 3 tests in 89.373s` and `OK`; the compact reports say89.414s. The retained
stdout/stderr bytes and all five declared source hashes independently match.
`joined-tk-result.json` has seven true process-level assertions and no gate skip.
The current schema26 manifest names PID14060 and matching source/document
hashes; C301's retained artifact records two loaded rows and its exact total.
These facts support production-widget mechanics, not the full r1 envelope.

## First missing predicate

**The child is not foreground-free.** All three selected methods force Tk focus:

- Commander `gate()` calls `panel.lift()` and `panel.focus_force()` at
  `tests/test_tk_journey_panel.py:2161-2163`; `shot()` calls `ImageGrab.grab()`
  at2252-2258. The run retains13 Commander PNGs, including a nested paid-reader
  screenshot.
- C301's gate calls `panel.focus_force()` at13942-13946.
- Schema26's gate calls `panel.lift()` and `panel.focus_force()` at25166-25171.
- `_choose_exit` additionally calls `panel.focus_force()` and Tcl
  `focus -force` at103-104.

Therefore the2537–2539 evidence and finish/evidence wording “no focus forcing or
desktop capture” are factually wrong for the selected tests. Preserve canonical
reports verbatim; default must append the correction to STATE and affected
evidence. The raw-byte and passing-test observations remain valid.

## Second missing predicate

The r1 plan requires one reread-verified artifact joining actual widget tree/
geometry/actions, exact paid/C301 rows/detail/total, complete state/status and
checkpoint boundaries, source/test/resource hashes and focused caller results.
The joined JSON instead scans every historical `manifest.json`, lists thirteen
schema26 manifests without a declared current-child set, and retains no
Commander/C301 exact row/detail/total payload, actual Toplevel tree/geometry,
C301 fixture digest or before/refusal/retry/after checkpoint join. Its script
writes the JSON but does not reread it against required key/type sets. Seven
true unittest/process assertions do not establish those missing predicates.

## Executable r2 correction

Use start2540 once. Parameterize the existing three consumer entries into an
explicit foreground-free mode; retain their production calls and exact behavioral
assertions while removing `lift`, `focus_force`, Tcl focus, ImageGrab and the
screenshot-producing nested reader path. Fail closed on any focus/foreground/
capture attempt and retain zero-call counters. Publish a fresh, non-overwriting
artifact with declared current-child joins, raw streams, exact widget tree/
geometry/actions, rows/detail/total, full state/status/checkpoint boundaries,
all source/test/resource hashes and focused results; reread it with strict
required-key/type checks. A pre-spawn gate refusal is a skip, not acceptance.

This is a bounded method correction, not another product subsystem or a renamed
cycle. Reusing C436's physical tests caused the envelope defect; no further
verifier-only iteration is justified after2540. If the corrected acceptance is
still incomplete, close honestly and select a different task. Optimization is
UNMEASURED; no user-only action is required. Physical pointer/focus/screenshot,
native/captured parity, equipment/use/combat/commerce, new save schema, C426/P333,
full P251 child55/Diary and native absent-root allocation remain parked.

## Archives and default handoff

Verbatim r1 plan and pre-revision reports are archived as
`reviews/archive/RE-C439/task-plan-r1.md` and
`reviews/archive/RE-C439/iteration-reports-before-r2.md`.
`reviews/archive/RE-C439/revision-r1-to-r2.json` declares `cycle_closed:false`
and preserves starts2537–2539. The recovery preimage is
`reviews/transitions/RE-C439-r1-to-r2.pre-revision.json`. The ready revision
receipt is `reviews/transitions/RE-C439-r1-to-r2.json`, written last.

Default independently verifies the specialist bridge receipt/result and exact
`@slow` invocation, records the pending review, runs `verify-revision`, aligns
factual STATE/NEXT without rewriting owner edits, then runs `revise`. Do not run
`verify-transition`, `activate`, reset REPORTS or dispatch a reporter. Recheck
STOP, ownership and live workflow gates before2540.

Recommended sole Current NEXT: **RE-C439 r2/G1/N1 (baseline2536; review baseline
2539; next2540, review by2540): run the existing paid/C301/schema26 production Tk
consumers with zero focus/foreground/capture and publish one reread-verified
complete widget/state/resource artifact. PORT_ONLY; C439 r1 reviewed PARTIAL at
3/10; verify-revision/revise gate before2540.**
