<!-- re-plan {"cycle_id":"RE-C460","revision":1,"status":"active","type":"Production Journey speaker-control visibility and interaction","global_milestone":"G6","baseline_iteration":2598,"review_baseline":2598,"N":3,"latest_review":"reviews/review-RE-C459.md"} -->
# RE-C460 r1 — Restore visible Journey speaker controls

## Outcome and accounting

Make the existing calculated Journey speaker row usable in the ordinary
production panel, without changing what actors can be approached or opened.
PORT_ONLY/G6. Baseline/review baseline 2598, **N3: next 2599, review by
2601**, ten-start cycle ceiling. C459 is closed partial, not carried forward:
its broad held-checkpoint/independent-reader and safety-proof tails are not
C460 acceptance. Wait for C459 activation/report acknowledgement and a durable
begin before implementation.

## Inputs and repair

- `replay/input_play.py` creates the speaker `controls` frame (8994–8995
  at review); Open, readonly actor selector, Go and List are packed inside
  it but the frame itself has no geometry manager. C459 `retried.png` shows
  the missing row; the child exists with actual options but fails the hit
  test. Reference trace: `runs/iteration2598-c459/physical.json`.
- Already-supported consumer: exact `L10.P540_Turbernian_Commander` at
  `(210,125)` in `l10_1`; programmatic fresh run reaches 7644 with only
  7645/7646 and no reward call. Reuse the immutable earned branch7634 schema26
  `runs/iteration2592-c458/branch7634/saved-as-terminal.journey`
  (`c1c67b5225a6867d7d97b07082d362bbe1cce90c56bc0b99dca853e4e52c066e`).
- Map the existing frame in the normal layout. Keep the path/exit/action/
  motion/reply controls reachable. Do not add a second actor selector, a
  forced placement, journal/reward logic or a harness-only geometry change.
  Preserve scoped `Admit selected speaker` behavior in the nonwalking debt
  profile; mapping the frame must not broaden admission.

## Dependent checkpoints and acceptance

1. Bind the frame and controls in the actual production layout; implement the
   minimal repair. Exercise production widget mapping and nonzero geometry at
   the recorded 1000×990 window and a constrained supported viewport. No
   forced test-only mapping. Prove the geometry oracle detects the original
   unmapped row. Check that visibility did not change existing Load/movement
   guards and that the conditional debt control is not exposed in walking mode.
2. Before automated desktop effects, qualify only the path needed by this UI
   acceptance. Explicit opt-in, current mode/away, idle, STOP/active owner/
   exact session, live physical-activity classification and monitor health,
   expected foreground HWND/PID/hit/focus at each effect and handoff, and a
   terminal refusal latch (including capture/focus). Prove these through the
   actual effect ingress with non-desktop sinks: admitted control, wrong
   session, foreground or owner mismatch, STOP and operator activity, plus
   restored eligibility with no subsequent effect in the refused attempt.
   Do not use C459's direct `gate(0)` probe, `GetLastInputInfo` resampling
   after injection or forced foreground recovery as qualification.
3. If qualified and admitted, one real-mainloop production attempt from the
   retained checkpoint, with no held Inventory overlay. Show the row in the
   ordinary panel; physically select the exact readonly row, click Go, wait
   for settlement and click Open only if still page-free. Require rendered
   Commander page 7644 with exactly 7645/7646, zero reply selections, then
   visible Dismiss to page-free. Compare owner 812×995/532×2, committed
   L06/L11/L12/L13, ordered requests, sole P543 MON5 ledger and terminal_reply
   7637 at the relevant stable boundaries. Record actual player position
   rather than forcing or requiring saved XY to remain fixed after a walk.
   Retain mapped hit/selector/window/page observations, screenshots, action
   order, input hash and distinct answer/choose count. No map-click
   substitute, programmatic button invocation, forced event or manual pump
   for physical acceptance. Run only focused affected UI and guard tests.

If the desktop path refuses, cease effects, retain the named boundary and
finish reachable background-safe product checks; report physical acceptance
as unmet. No retry until an observed cause changes. Do not replay C459's
Save As, held refusal or CLI proof tail. Source, native/captured and port
claims remain separate; no new schema, authored content, reward effect,
protected-root changes or user requirement. Optimization unmeasured.
G1/G3/G5/G6 remain PARTIAL; `project_complete:false`.

## Handoff

Default verifies the specialist execution/result; records pending C459 and
binds that completed run; verifies `reviews/transitions/RE-C459-to-RE-C460.json`,
aligns STATE/NEXT at 2598 and activates. Complete and acknowledge the single
C459 reporter before begin2599. Review: `reviews/review-RE-C459.md`.
