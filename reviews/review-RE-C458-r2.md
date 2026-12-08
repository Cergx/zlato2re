# RE-C458 final r2 interval review — PARTIAL; RE-C459 physical terminal consumer acceptance selected

**Decision: `close_partial`; close RE-C458 final r2 and select RE-C459 r1/G5/N2.**
`acceptance_met:false`, `gameplay_target_met:true` only for the narrow strict
post-terminal writer/reader and no-regrant continuation,
`strict_harness_acceptance_met:false`,
`full_identity_state_resource_equality_met:false`, `cycle_closed:true`,
`project_complete:false`. This is a genuine outcome close, not a budget rename.
Six unused C458 ceiling starts do not transfer.

## Accounting and reached behavior

At review entry `python tools/re_workflow.py status` returned `review_due`:
RE-C458 r2/G5/N1, baseline2588, review baseline2591, cycle4/10, starts2589–2592,
next2593, no unfinished or unreported ID. Canonical outcomes remain2589
`completed`,2590 `completed`,2591 `partial`,2592 `completed`; no failed or
interrupted start exists. The final interval is2592,1/1.

The product now has a strict schema26 `terminal_closed` document with
`POST_8390_TERMINAL={7637:7634,4526:7635}`. The writer rejects a terminal reply
that disagrees with its branch; the reader validates the same mapping before
installation. `journey_dismiss` retains7637/4526 for ordinary Save.

The new output root preserves both C457 inputs and contains distinct terminal
documents: branch7634 SHA-256
`c1c67b5225a6867d7d97b07082d362bbe1cce90c56bc0b99dca853e4e52c066e`
and branch7635
`12051980a2761717cbbd547e018e156299613edd7f733ca48edd393c9cf523b5`.
Each bad document differs only in `terminal_reply` and has a distinct hash
(`621cbcea...`, `99a4c4d6...`). Both production-Tk child artifacts record the
exact terminal routes, Save, wrong-terminal refusal, valid retry, Commander7644
reopen and final Dismiss. The recorded owner rows812=995/532=2, committed
L06=41/L11=2/L12=1/L13=1, ordered P251 request pair, sole P543 MON5=5 ledger,
walker and source-snapshot identity are conserved at the named stable-state
boundaries. Dynamic actor/target/delivery fields are not claimed equal.

Distinct fresh graphical children restored page-free with zero choose calls and
reopened Commander7644 without regrant. Branch7635 also records exact inventory
rows, P543 recipient, packaged sword detail and carried total40. Recorded checks,
not rerun by this review: focused `1 OK36.868s`, shared C458+C457
`3 OK19.626s`, evidence failures0.

## Acceptance corrections

The assignment/evidence wording overstates the retained proof. The narrow
product result stands, but the declared r2 acceptance is not met:

1. **Branch7634 fresh inventory is absent.** `reward_fresh_child` never invokes
   Inventory; its artifact contains only `restored` and `no-regrant`. The claimed
   fresh rows/recipients/detail/total exist only for branch7635.
2. **Raw CLI evidence is absent.** The CLI subprocess uses `text=True`, parses
   two owner-row snapshots, then discards stdout/stderr. No CLI stream files,
   PID/argv/cwd/return or ordered-command record exist. Manifest `streams` are
   the empty held/fresh Tk-child logs, not CLI output.
3. **Prelaunch provenance is absent.** The manifest has no changed-source,
   packaged-resource or input/output-document hash set. In-state
   `source_snapshot.identity` is not a prelaunch file-hash manifest.
4. **Complete held-view preservation is not retained.** The green child asserts
   full session-snapshot equality and unchanged inventory rows, plus both file
   hashes. It does not retain or compare Toplevel identity, selection,
   recipients, detail, total, selector and attempted path as one complete view.
   `terminal-refused` stores only the session snapshot.
5. **CLI equality is narrow.** Two owner-row comparisons do not establish exact
   committed/request/ledger/walker/resource equality.

These are proof-scope corrections, not observed product failures. No physical
pointer/screenshot, native/captured/admitted parity or whole-game completion is
claimed. Production Tk uses real widgets with programmatic events and mocked
mainloop; CLI is PORT_ONLY.

## Next coherent outcome — RE-C459 r1/G5/N2

Close the remaining consumer gap through actual visible production-Tk use,
not another fixture-only cycle. Baseline/review baseline2592; next2593; review
by2594; N2.

1. Extend the retained C458/C386 harness for one bounded branch7634 physical
   consumer: complete held-view capture, fresh inventory rows/recipients/detail/
   total, raw CLI bytes and process/command metadata, full named CLI state, and
   prelaunch source/resource/document hashes. Reuse the existing strict codec,
   viewer, shared foreground/owner/idle gates and refusal transactions; no new
   schema, viewer, owner model or reward path.
2. In a fresh output root, drive the owned production Tk with real gated Win32
   pointer input from the exact C458 branch7634 terminal document: open the
   real inventory, attempt the mutated wrong-terminal Load, retry unchanged
   valid Load through the same control, reopen Commander7644 without regrant,
   and invoke visible Save As. Retain screenshots/pixel hashes and exact widget
   state at each named boundary. Prove zero-delivery foreground/owner refusal
   controls and the terminal input latch; an independent ordinary CLI reader
   must match the written state. If the operator-away gate refuses, preserve the
   run and review without bypass or retry spin.

Acceptance remains PORT_ONLY physical-Tk/CLI, not native parity. No user action
is required. Optimization is UNMEASURED; the recorded timings are correctness
results. There is no repeated equivalent product failure or measured performance
bottleneck. The operational gap is consumer/provenance capture.

## Archives and default handoff

Verbatim final r2 plan and active reports are archived at
`reviews/archive/RE-C458/task-plan-r2.md` and
`reviews/archive/RE-C458/iteration-reports-r2.md`. Closure:
`reviews/archive/RE-C458/closure.json`. Reporter inputs:
`reviews/archive/RE-C458/reporter-inputs.json`. Ready transition receipt LAST:
`reviews/transitions/RE-C458-to-RE-C459.json`.

Default independently verifies the authentic specialist bridge receipt/result,
binds its run ID, runs `verify-transition`, aligns sole STATE/NEXT without
rewriting owner edits, then runs `activate`. Dispatch and acknowledge one C458
reporter before beginning2593. Preserve starts/reports2589–2592, immutable
finish/evidence bytes and all archives.

Recommended sole Current NEXT: **RE-C459 r1/G5/N2 (baseline/review baseline2592;
next2593, review by2594): real gated pointer acceptance of the C458 branch7634
terminal Load/inventory/refusal/retry/Commander/Save As lifecycle with complete
held-view, raw CLI and prelaunch provenance. PORT_ONLY; C458 CLOSED PARTIAL at4/10;
C458 reporter pending after activation.**

This review ran no test, build, formatter, game, debugger, input, capture,
activation, reporter, agent, staging or git mutation.
