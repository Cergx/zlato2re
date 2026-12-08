# RE-C428 r1 final review — CLOSED PARTIAL; select paid ownership acceptance

**Decision: `close_partial` → RE-C429 r1/G3/N3.** Keep C428 baseline/review
baseline2492. Canonical partial starts/reports2493–2494 count (2/10), final
interval2/2. No failed, interrupted or unfinished start remains.
`acceptance_met:false`, `gameplay_target_met:false`, G1/G3/G5 and
`project_complete:false`. The eight unused C428 ceiling starts do not transfer.
One C428 reporter is required after verified C429 activation.

## Actual behavior and retained proof

- `journey_inventory_signature` now includes `script_owners`, and
  `prepare_journey_panel` calls both `update_journey_inventory` and
  `update_journey_recipients`. Session identity is represented by Hero
  owner/current object identities rather than an explicit session key; no
  cross-session observation establishes that this is sufficient.
- Recipient rows come from the complete `PlacedTerminalSession.print_owners`
  body. Selecting a recipient Listbox row copies that exact formatted line,
  including packaged name/description, into the existing shared detail pane.
  This is a string-row detail surface, not a second owner model.
- The gated C415 consumer opens one inventory Toplevel, observes both sections,
  selects recipient row0 and finds that row in the shared detail. Its manifest
  records `current_owner:null` and `script_owners:{}`; it does not select a Hero
  row or exercise the paid ownership route.
- Recorded checks, not rerun: iteration2493 C415 1 OK24.177s, C395 1 OK32.737s,
  C413 1 OK4.855s and `py_compile`; iteration2494 C415 1 OK24.082s and
  `py_compile`. C395/C413 remain P333 consumers, not paid ownership evidence.
- All behavior is production-Tk/CLI PORT_ONLY with real widgets, programmatic
  events and mocked mainloop. No physical pointer, native/captured parity or
  original-runtime observation is claimed.

## First unmet planned predicate

**The actual paid Journey ownership consumer was not exercised.** No C428
artifact asserts Hero812=995, sword532=1 and recipient
`L10.P543_Anarchists_Agent/MON_1_0_1=5` in one open ownership window, selects
both sections, or verifies their exact packaged details and unchanged journey
status. The C415 artifact's ownerless schema28 state cannot satisfy that
predicate.

The planned caller cutover is also incomplete: `tests/test_tk_journey_panel.py`
still expects recipient text in journey status at lines2324–2325,2428 and8673.
No recorded C428 check runs that paid caller. This is a static contract mismatch,
not a claimed failing run.

The next unmet predicates are one real recipient source-reader refusal with
whole-section atomicity and same-control retry; held Load/Restart identity
isolation; and Journey close/same-launcher re-entry lifetime. Recipient refresh
currently caches its signature before reading and does not clear the shared
detail on a failed refresh, so stale-detail behavior must be observed rather
than assumed safe. The complete PID/argv/action/hash/before-refusal-retry
artifact is absent.

## Operational assessment and coherent successor

C428 used two starts with no repeated failure or measured performance problem.
The operational miss was consumer selection: the new assertion again landed in
the ownerless schema28 route, and the paid Journey caller was omitted.
Optimization remains UNMEASURED. Do not create another detached fixture or
rename the same UI-capability cycle.

**RE-C429 r1/G3/N3** completes acceptance of the existing ownership window
through the already accepted Commander7629→P5437741 paid profile:

1. **2495 — paid consumer and caller cutover.** Migrate all three stale
   recipient-status assertions. In one background-safe gated Tk child, resume
   the accepted paid l10 profile through production Journey, open/reuse one
   window through `Inventory` and `Recipient owners`, assert exact Hero and
   recipient rows, select both, verify packaged detail and unchanged journey
   status/state, and retain a complete current artifact.
2. **2496 — real source refusal/retry.** Fail one actual recipient packaged
   source reader. Require no partial or stale recipient rows/detail, named
   refusal, unchanged journey status/session snapshot/checkpoint bytes, then
   restore and retry the same control to publish the exact complete body once.
   Repair only a defect reached by this consumer.
3. **2497 — identity and lifetime acceptance.** Prove recipient-only refresh,
   held Load and Restart without cross-session rows/selections/detail, Journey
   close destroying the child without unrelated motion, and same-launcher fresh
   re-entry without duplicate/stale state. Run the paid consumer and directly
   affected inventory, owner-reader and lifecycle checks after the final edit.

Acceptance requires the real paid production consumer, exact rows/details,
whole-section refusal atomicity, unchanged unrelated state and checkpoint
bytes, clean identity transitions and child lifetime. No new viewer, owner
model, transfer action, route, save schema, equipment/use/drop/commerce,
P333 continuation, native/captured/physical parity or optimization claim.
C301/C426/C422–C425 proof tails and native parity stay parked. User assistance
is not required.

## Default handoff and reporting

Independently verify the specialist bridge receipt/result and bind its run ID.
Run `python tools/re_workflow.py verify-transition --receipt
reviews/transitions/RE-C428-to-RE-C429.json`, align factual STATE/NEXT without
rewriting owner edits, then `activate`. Dispatch and acknowledge one C428
reporter from `reviews/archive/RE-C428/reporter-inputs.json` with a fresh
parent-clock `recorded_utc` before begin2495. Preserve starts/reports2493–2494,
immutable finish bodies and current fresh manifests.

Keep `Iteration:2494`, mode, STOP, owner, roles and searchable STATE. Record
**RE-C428 final r1 CLOSED PARTIAL at2/10 (PORT_ONLY)**: complete recipient
refresh and selectable shared detail are retained, and C415/C395/C413 are
green, but the paid ownership consumer, stale caller migration, real source
refusal/retry, Load/Restart isolation and child lifetime remain unaccepted.
Sole Current NEXT after verified transition and acknowledged reporting:
**RE-C429 r1/G3/N3 — next2495, review by2497: accept the existing Journey
ownership window on the paid Commander→P543 profile, including exact rows and
details, atomic recipient-source refusal/retry, Load/Restart isolation and
clean close/re-entry. PORT_ONLY.**
