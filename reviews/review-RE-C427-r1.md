# RE-C427 r1 final review — CLOSED PARTIAL; select recipient detail consumer

**Decision: `close_partial` → RE-C428 r1/G3/N2.** Keep C427 baseline/review
baseline2490. Canonical partial starts/reports2491–2492 count (2/10), final
interval2/2. No failed, interrupted or unfinished start remains.
`acceptance_met:false`, `gameplay_target_met:false`, G1/G3/G5 and
`project_complete:false`. The eight unused C427 ceiling starts do not transfer.
One C427 reporter is required after verified C428 activation.

## Actual behavior and retained proof

- `Recipient owners` now calls `journey_owners`, which opens the existing
  Journey inventory Toplevel and force-refreshes its recipient Listbox. The
  window contains the Hero listing/detail and recipient section; Journey close
  calls `close_journey_inventory`, which clears both sections' retained state.
- The gated C415 consumer invokes `Inventory` and then `Recipient owners`, finds
  one inventory Toplevel, and observes both an `Inventory ` row and
  `Script owners:` with no `refused` row. This is a real-widget,
  programmatic-event, mocked-mainloop PORT_ONLY observation, not native parity.
- Recorded checks, not rerun: C415 1 OK24.092s, C395 1 OK32.769s and C413 1
  OK4.747s; `py_compile` passed. C395/C413 remain their existing P333 consumers.
  The C415 manifest records `current_owner:null` and `script_owners:{}`; it does
  not exercise the paid ownership route.

## First unmet planned predicate

**The two sections do not yet refresh from one complete session signature.**
`journey_inventory_signature` includes only Hero owner/current/item identity;
it omits `script_owners`. `update_journey_recipients` reuses that incomplete
signature, and `prepare_journey_panel` calls only `update_journey_inventory`,
not `update_journey_recipients`. Reopening an existing window likewise checks
only the inventory signature/error. Therefore a recipient-only change, held
Load or Restart can leave recipient rows stale until an explicit forced
`Recipient owners` invocation. The iteration2491 phrase “Session-signature
refresh” is withdrawn as a complete acceptance claim.

The next unmet predicate is the planned paid-route observation: no C427 artifact
asserts Hero812 1000→995, sword532×1 and recipient
`L10.P543_Anarchists_Agent/MON_1_0_1=5` in the same open view. Source-reader
fault/retry, movement readability, Load/Restart identity isolation and
close/re-entry lifetime also remain unproven.

Three directly affected legacy assertions still expect recipient text in
journey status (`tests/test_tk_journey_panel.py:2323-2325`, `2427-2428`,
`8672-8673`), while production now publishes it only in the child window. No
recorded C427 check includes that caller file. This is a static consumer
contract mismatch; no failing run is claimed.

## Distinct successor and operational assessment

C427 used two starts and has no repeated-failure or measured-performance
problem. The operational miss was consumer selection: the new assertion landed
in the ownerless schema28 C415 route rather than the paid ownership route, and
the directly affected paid Journey caller was not run. Optimization remains
UNMEASURED.

**RE-C428 r1/G3/N2** adds a distinct user-facing capability rather than renaming
the C427 existence-proof tail: make the single ownership window selectable for
both Hero and recipient rows, with one shared detail surface and one complete
session signature. It also migrates the stale caller assertions and uses the
accepted paid profile as the actual consumer.

1. **2493 — structured recipient detail and caller cutover.** Reuse the existing
   `print_owners` source resolution to prepare structured recipient rows for
   both terminal and UI consumers; add no owner model. Let Hero and recipient
   selections populate the shared detail pane. Refresh both sections from one
   signature covering session identity, Hero rows and `script_owners`; clear
   selection/detail on identity change. Update the three status-based recipient
   assertions to inspect the shared window.
2. **2494 — paid ownership consumer acceptance.** In a background-safe gated Tk
   child, resume the accepted paid l10 profile through the production Journey
   consumer. In one window assert exact Hero812=995/sword532=1 and recipient
   `L10.P543_Anarchists_Agent/MON_1_0_1=5`; select both a Hero row and the
   recipient row and verify exact packaged detail. Prove no journey-status
   overwrite, held Load/Restart without cross-session rows, one real recipient
   source-reader refusal with whole-section atomicity and same-control retry,
   then Journey close and same-launcher re-entry. Repair only reached defects.

Acceptance requires the real `Inventory`/`Recipient owners` controls to reuse
one window, exact current-session rows/details, no partial recipient output,
unchanged session/checkpoint bytes on refusal, and clean child lifetime. Run
only the paid Journey ownership consumer and directly affected inventory,
owner-reader and lifecycle checks after the final edit.

No equipment, use/drop/transfer action, commerce, new owner semantics, new
route, save schema, P333 continuation, native/captured/physical parity or
optimization claim. C301/C426/C422–C425 proof tails and native parity stay
parked. User assistance is not required.

## Default handoff and reporting

Independently verify the specialist bridge receipt/result and bind its run ID.
Run `python tools/re_workflow.py verify-transition --receipt
reviews/transitions/RE-C427-to-RE-C428.json`, align factual STATE/NEXT without
rewriting owner edits, then `activate`. Dispatch and acknowledge one C427
reporter from `reviews/archive/RE-C427/reporter-inputs.json` with a fresh
parent-clock `recorded_utc` before begin2493. Preserve starts/reports2491–2492,
immutable finish bodies and current fresh manifests.

Keep `Iteration:2492`, mode, STOP, owner, roles and searchable STATE. Record
**RE-C427 final r1 CLOSED PARTIAL at2/10 (PORT_ONLY)**: one shared Toplevel with
both sections is retained and C415/C395/C413 are green, but the recipient
signature omits `script_owners`, recipient refresh is omitted from panel
preparation, the paid ownership rows were not asserted, and source refusal/
retry plus lifetime remain unproven. Sole Current NEXT after verified
transition and acknowledged reporting:
**RE-C428 r1/G3/N2 — next2493, review by2494: make the single Journey ownership
window selectable for Hero and recipient rows with one complete session
signature, then verify exact paid ownership details, atomic source refusal/
retry and clean lifetime through the production consumer. PORT_ONLY.**
