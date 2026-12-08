# RE-C458 r1 interval review — PARTIAL; same-cycle r2/G5/N1 final consumer acceptance

**Decision: `extend_budget`; RE-C458 remains open as r2/G5/N1.**
`acceptance_met:false`, `gameplay_target_met:true` only for the strict terminal
writer/reader, `strict_harness_acceptance_met:false`,
`full_identity_state_resource_equality_met:false`, `cycle_closed:false`,
`project_complete:false`. Baseline remains2588; r2 review baseline is2591.
This is an interval extension, not a cycle close, rename, activation, REPORTS
reset or reporter event.

## Accounting and reached behavior

At review entry `python tools/re_workflow.py status` reported `review_due`:
cycle3/10, starts2589–2591, no unfinished or unreported ID, next2592.
Canonical outcomes remain2589 `completed`,2590 `completed`,2591 `partial`;
no failed or interrupted ID exists. R2 budgets one start,2592, with review by
2592. Seven ceiling starts remain after2591 and six after r2.

Iteration2589 bound both post-terminal boundaries and retained the ordinary
Save refusal with state/document preservation. Iteration2590 extended strict
schema26 with `boundary=terminal_closed` and the source-backed mapping
7637→7634,4526→7635. The codec rejects a terminal reply that disagrees with its
branch before installation. Recorded non-Tk results are2589 `1 OK3.892s`,
2590 focused `1 OK11.964s`, shared `3 OK19.943s`, and2591 final non-Tk
`3 OK19.545s`; evidence failures0. This review did not rerun them.

Iteration2591 changed `journey_dismiss` to retain terminal replies7637/4526
for production Save. The retained branch7634 Tk artifact records the real
route7646→7634→10433→7637→7640→Dismiss, visible terminal Save, held refusal,
valid retry, Commander7644 reopen and a distinct fresh page-free no-regrant
reader. It retains complete recorded owner/committed/request/ledger/walker
snapshots and zero fresh choose calls. Those observations support the product
seam, but are not final acceptance: the final rerun after the last test-only
mutation fix was refused by the operator-away idle gate with
`operator activity latched, idle 0.0s`.

The retained artifacts are also internally insufficient for a strict green
claim. Both current `bad-terminal.journey` files are byte-identical to their
valid counterparts and still carry the valid terminal reply, so the historical
refusal event cannot be independently rejoined to a discriminating current
input. Branch7635 has no retained `repeat-choice.json` or fresh-reader artifact.
The C458 method still captures CLI output as text rather than raw streams,
omits CLI PID/argv/cwd/return and prelaunch source/resource/document hashes,
and its branch7634 fresh reader does not capture inventory recipients, detail
and total. An unchanged green rerun would therefore still miss the declared
acceptance.

## R2 executable interval

Baseline2588; review baseline2591; **N1: start2592; review by2592**.
Cycle3/10, hard maximum10. No reporter is required.

1. Use a new `runs/iteration2592-c458` output root; preserve2591 artifacts.
   Make the wrong-terminal mutation explicit and assert that valid/invalid
   documents differ in exactly `terminal_reply` and have different hashes before
   Load. Publish child artifacts only after successful child completion.
2. Through the existing production-Tk controls, repeat both exact terminal
   branches, visible Save, held wrong-terminal Load with complete
   session/view/selector/path/both-file preservation, and unchanged valid
   retry. Require exact owner fields, committed map, ordered requests, P543
   ledger, walker and resource/source identity.
3. In distinct fresh graphical children, restore each terminal document
   page-free, open the real inventory and Commander, and compare exact rows,
   recipients, packaged detail, carried total and no-regrant state. Extend the
   branch7634 fresh reader to the same inventory evidence already used by the
   branch7635 reader.
4. Repeat the bounded route in an ordinary CLI child. Retain raw stdout/stderr
   bytes, PID/argv/cwd/return, ordered commands, prelaunch hashes for changed
   sources/relevant packaged resources/every input-output document, and a
   manifest joining those values to the named Tk/CLI boundaries.
5. Run only C458 and directly affected C457/schema26/Commander checks once after
   the last edit, under the existing foreground/idle gate. Do not bypass the
   gate or require user action. If the gate blocks again, preserve the evidence
   and review at2592; do not retry-spin. Fix a product defect only if the run
   exposes one, within the existing strict checkpoint/consumer boundaries.

## Observable acceptance and limits

The r1 acceptance is not narrowed: both terminal documents must be produced by
the ordinary production consumer; held invalid Load must preserve the complete
named state/view/path and both files; valid retry must succeed; distinct fresh
Tk and ordinary CLI readers must restore page-free with exact
owner/inventory/committed/request/ledger/walker/resource equality and Commander
reopen without regrant; raw process/stream/source/resource/document joins must
be retained.

All claims remain production-Tk/ordinary-CLI PORT_ONLY with real widgets,
programmatic events and mocked mainloop. No new save schema, direct codec
shortcut, manual reward/owner seed, equipment/use/drop/transfer, new
launcher/viewer/owner model, full-route substitute, P251 child55/Diary, P333,
P382/P618, native/captured/physical parity, aggregate suite or optimization
claim. The idle gate is a safety control, not a product defect. Optimization
is UNMEASURED; test timings are correctness results.

## Archives and default handoff

Verbatim r1 plan and pre-edit reports are
`reviews/archive/RE-C458/task-plan-r1.md` SHA-256
`0a1894e307e90a23c8ae40b8f3b21b5c824be4e682fc7418509c0ce85e52e35d`
and `reviews/archive/RE-C458/iteration-reports-r1-to-r2.md` SHA-256
`dbbf3b334e5e305b4504c91b19fd61480f603953e8d47c3b833e71d1f76c1bf2`.
Revision closure:
`reviews/archive/RE-C458/revision-r1-to-r2.json`, with `cycle_closed:false`.
Recovery preimage:
`reviews/transitions/RE-C458-r1-to-r2.pre-revision-ready.json`. Ready revision
receipt LAST: `reviews/transitions/RE-C458-r1-to-r2.json`.

Default independently verifies the authentic specialist bridge receipt/result
and exact role/identity/success/usage/result evidence, binds its run ID, runs
`verify-revision` on the ready receipt, aligns sole STATE/NEXT without
rewriting owner edits, then runs `revise`. Do not run `verify-transition`/
`activate`, reset REPORTS or dispatch a reporter. Preserve starts/reports
2589–2591, immutable finish/evidence bytes and every archive.

Recommended sole Current NEXT: **RE-C458 r2/G5/N1 (baseline2588; review
baseline2591; next2592, review by2592): complete both post-terminal Commander
consumers in a fresh output root with discriminating invalid documents, exact
held/fresh Tk inventory and CLI state, no regrant, and raw
process/stream/source/resource/document joins. PORT_ONLY. RE-C458 remains OPEN
at3/10; no reporter.**

This review ran no test, build, formatter, game, debugger, input, capture,
activation, reporter, agent or git mutation.
