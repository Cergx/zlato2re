<!-- re-plan {"cycle_id":"RE-C459","revision":2,"status":"active","type":"Physical production-Tk post-terminal checkpoint consumer acceptance","global_milestone":"G5","baseline_iteration":2592,"review_baseline":2594,"N":1,"latest_review":"reviews/review-RE-C459-r1.md"} -->
# RE-C459 r2 — Physical post-terminal checkpoint consumer acceptance

## Outcome and accounting
RE-C458 final r2 remains CLOSED PARTIAL at4/10. Its narrow strict schema26
`terminal_closed` writer/reader and no-regrant continuation are retained;
canonical C458 outcomes remain2589 completed,2590 completed,2591 partial and
2592 completed. Six unused C458 ceiling starts do not transfer.

RE-C459 r1 is reviewed PARTIAL at2/10. Canonical outcomes remain2593
`completed` and2594 `partial`; no failed, interrupted or unfinished ID exists.
Baseline stays2592; review baseline2594; **N1: start2595; review by2595**.
Cycle2/10, hard maximum10; eight ceiling starts remain. This is a same-cycle
method revision, not a close, reset or reporter trigger.

## Retained behavior and exact input
Reuse the C458 branch7634 terminal document:
`runs/iteration2592-c458/branch7634/saved-as-terminal.journey`, SHA-256
`c1c67b5225a6867d7d97b07082d362bbe1cce90c56bc0b99dca853e4e52c066e`.
It is strict schema26, `boundary=terminal_closed`, branch7634,
`terminal_reply=7637`, Hero812=995/532=2, committed
L06=41/L11=2/L12=1/L13=1, ordered P251 requests and sole P543 MON5=5 ledger.
The discriminating negative is
`runs/iteration2592-c458/branch7634/bad-terminal.journey`, SHA-256
`621cbcea227c60adce0784565fdf97ee89546fa1fbcff9d9e3c18e541d986a98`;
it differs only in `terminal_reply=4526`. Preserve both inputs.

Iteration2593 retained complete held-view capture, branch7634 fresh inventory
detail/total, raw CLI bytes/process metadata and prelaunch source/resource
hashes. Iteration2594's physical child returned `unfinished` with no events,
actions or screenshots. Its shim schedules `drive` with `root.after` but never
services Tk events; the sequence also omits Commander7644 reopen and calls
foreground/focus methods before the shared gate. Non-physical checks stayed
green; they are not physical acceptance.

## 2595 — bounded physical harness correction and consumer run
1. Repair only `tests/c459_physical_reader.py`: execute the drive callback
   directly or service it through the real Tk event loop. Guard every
   foreground/focus/pointer/key transition with the existing control-ready,
   no-new-input and owner checks. Retain explicit zero-delivery refusal and
   terminal-latch controls; do not create a parallel gate or change the
   production viewer merely to accommodate the harness.
2. Use a new `runs/iteration2595-c459` root. In one fresh owned production-Tk
   child, use real gated Win32 pointer/key input for the earned post-8390
   launcher, Inventory, wrong-terminal Load, unchanged valid Load retry,
   Commander7644 reopen/no-regrant, Dismiss and visible Save As. Close Inventory,
   select `L10.P540_Turbernian_Commander`, use `Go to selected actor` and
   `Open / nearest speaker`, then verify page7644 and selectable7645/7646.
   No manual reward, owner seed, codec shortcut or programmatic widget
   substitution for the accepted pointer/key actions.
3. At restored/inventory/refused/retried/Commander/dismissed/saved boundaries
   retain exact widget state, session state, both-file hashes and screenshots
   with pixel hashes. Wrong Load must preserve Toplevel identity, rows,
   selection, recipients, detail, total, selector, attempted path, session and
   both files; the same valid control must succeed. Commander reopen must make
   no owner/scalar/request/ledger delta. Save As must reproduce the exact strict
   terminal bytes without regrant.
4. Join raw physical-child stdout/stderr bytes, PID/argv/cwd/return, ordered
   actions and prelaunch hashes for changed sources (including the physical
   reader and gates), relevant packaged resources and every input/output
   document. Publish child artifacts only after successful exit and join
   `physical.json` to the manifest. Run a distinct fresh graphical reader and an
   independent ordinary CLI reader against the written document; require
   page-free zero-choose restore, exact branch7634 inventory, Commander7644
   no-regrant and full named state/resource joins.
5. After the last edit run only the C459 gate, C458 harness and directly
   affected schema26/Commander checks once under the existing operator-away
   gate. If the gate refuses, preserve zero-delivery/latch evidence and review
   at2595 without bypass or identical retry spin. Fix only a demonstrated defect
   inside the existing checkpoint/consumer boundary.

## Observable acceptance
- Real Win32 pointer/key input operates the owned production-Tk controls under
  the shared fail-closed foreground/owner/idle gate; every focus/input attempt
  is gated, refusal delivers zero input and the attempt terminates.
- Complete held view/session and both files survive wrong-terminal Load;
  unchanged valid retry succeeds through the same control.
- Fresh graphical inventory proves exact rows, P543 recipient, packaged sword
  detail and total40; Commander7644 reopens with selectable7645/7646 and no
  regrant.
- Visible Save As writes deterministic strict terminal bytes; independent CLI
  and fresh graphical readers match the written named state.
- Raw streams, PID/argv/cwd/return, ordered actions, screenshots and prelaunch
  source/resource/document hashes are retained and joined to named boundaries.

## Necessary reuse and boundaries
Reuse `tests/c459_physical_reader.py`,
`tests/test_c459_real_input_gate.py`, `tests/test_c458_terminal_checkpoint.py`,
`tests/test_c386_schema27_journey.py`, `tests/test_c457_reward_guard.py`,
strict schema26 codec/dispatch, production `input_play` controls, existing
refusal transactions and shared input gates. Preserve C457's exact reward guard
and all strict owner/branch/request/identity/session/resource checks.

No new save schema, direct codec shortcut, manual reward/owner seed, weakened
validator, generic save fallback, equipment/use/drop/transfer, new
launcher/viewer/owner model, full-route travel substitute, P251 child55/Diary,
P333, P382/P618, aggregate suite or optimization claim. Authoritative, legacy
and base roots remain immutable. No user action; optimization UNMEASURED.
G1/G3/G5 and `project_complete:false` remain PARTIAL/incomplete. Physical Tk is
still PORT_ONLY; no native/captured/admitted parity is claimed.

## Review and default handoff
Review by2595; N is a maximum, not a quota. Default independently verifies the
specialist bridge receipt/result, binds its run ID, runs `verify-revision` on
`reviews/transitions/RE-C459-r1-to-r2.json`, aligns sole STATE/NEXT without
rewriting owner edits, then runs `revise` with the same receipt. Do not run
`verify-transition`/`activate`, reset REPORTS or dispatch a reporter. Preserve
starts/reports2593–2594, immutable finish/evidence bytes, r1 archives and all
recovery preimages. Latest review: `reviews/review-RE-C459-r1.md`.
