<!-- re-plan {"cycle_id":"RE-C400","revision":2,"status":"active","type":"Production p344 re-entry consumes committed dialogue state","global_milestone":"G2","baseline_iteration":2418,"review_baseline":2420,"N":2,"latest_review":"reviews/review-RE-C400-r1.md"} -->
# RE-C400 r2 — Production p344 re-entry with atomic refusal and same-action recovery

## Outcome and accounting

Baseline2418; review baseline2420; next2421; review by2422 (N=2).
Both canonical partial starts/reports2419–2420 remain live (cycle2/10,
r1 interval2/3). No failed, interrupted or unfinished starts. R1 and its
pre-revision REPORTS are preserved verbatim under `reviews/archive/RE-C400/`.
This is an approach revision, not a cycle close or a reporter input.

Same outcome: after the exact T38 load and ordinary p344 interaction,
reply2803 commits only `podstrekatel_povtor=3.0`; ordinary re-entry consumes
that value in the exact authored reply context and publishes the p344
close carrying the evaluator write `4.0`. Today that bounded success route
works through production callbacks; `4.0` is not committed and `item=1.0`
is not an inventory delta. A missing required input still clears a published
page. The wrapper's static action list and split tests are not acceptance.

Default verifies the actual specialist and
`reviews/transitions/RE-C400-r1-to-r2.json`, aligns STATE/NEXT and applies
`revise`. Recheck STOP/owner/workflow/reporting before begin2421. No `activate`,
REPORTS reset or reporter for this revision.

## Dependent work and checkpoints

1. **2421 — close the product refusal boundary.** Stage the current-area
   read, p344/Player selection and evaluation before replacing the published
   view or committed state. Bind the exact T38 entry `L3_2_e_L3_1 (24,154,7)`,
   actual current Player position and p344 `(110,85)` to the selected package
   actor, configured slot3 `BT_INFO` L3_1 source and its text/session inputs.
   Validate the committed `3.0` and `LastPhrase=16871`, `LastAnswer=2803`,
   `item=1.0` against that context before evaluation. Do not mistake cached
   generic approach hints for live session input or require the Player to stand
   at the arrival cell. Preserve an already published page on a required-input
   fault; restore just the failed read and retry the same ordinary action.
   Preserve the unmodified-input control and RL_5 isolation.
2. **2422 — verify the repaired route in one continuous production viewer.**
   Use a distinct, gated mocked-mainloop OS child. Invoke the real exact T38
   load and Run widget or its bound Return/R action, and actual P/digit control
   handlers for open, 2803 selection and re-open. Observe live `Player.step`,
   p344/page16871, the `3.0` commit and re-open close with `4.0` in evaluator
   output and committed state still `3.0`. Drive every named refusal below
   through the control that consumes that input and verify same-action retry.
   Attach actual events/snapshots to the current run; do not layer a fresh
   launcher over the three split tests or write to the old C398 run.

## Observable acceptance

- Entry, current Player, path, target, opening page, selected reply, exact
  commit and re-entry close form one observed sequence in the same viewer.
  The configured unmodified control still produces page16871/reply2803;
  the authored reply context without committed `3.0` yields close write `3.0`.
  No authored graph, synthetic page, route, save, position or seed override
  in the positive arm; no persisted `4.0` or inventory grant.
- Independently fault scene, named entry, actual current Player position
  (blocked/unreachable at the relevant action), target, configured seed, text,
  session identity and missing required input. Prove each reached its named
  refusal, not an earlier sibling check. Restore exactly the injected fault;
  retry the same control. For missing input, the preimage must include a
  non-null published page and its replies; retain that page on refusal.
  Join exact declared pre/refusal/retry and arrival snapshots for live scene,
  Player/position, target, published view, committed/context fields and
  unrelated owner/party/script/quest/Diary populations. Only diagnostics
  may change on refusal. RL_5 remains isolated.
- Retain parent→child identity, actual argv and streams, observed events and
  paired pre/post hashes of the executing product/test code and actual input
  paths: configured slot3 and relevant `levels.pak`, `scripts.pak`, `sdb.pak`
  members/resources. Bind those bytes to the read paths, not a substitute
  slot copy. Gate before root/Toplevel and each pump/wait; no foreground
  activation or physical pointer. Mocked-mainloop remains PORT_ONLY.

## Reuse, review and boundaries

Reuse C395/C396 installed Player and current-area source, C398 path/fault
controls, C399 real bindings and close commit, and C400's exact re-entry
guard. Work in the existing `replay/input_play.py`, `replay/dialogue_entry.py`,
`replay/placed_dialogue.py` and movement path; reuse/repair the focused
`test_c395_destination_context`, `test_c396_l3_2_producer`,
`test_c398_fault_provenance`, `test_c399_control_boundaries` and
`test_c400_os_child_acceptance` observation seams as needed. No second driver,
helper-only proof, whole suite or standalone provenance-only milestone.

Close COMPLETED only on source-bound ordinary consumption and full acceptance.
Review at N or early only on achieved outcome, materially invalidated route,
necessary protected-file change or repeated equivalent failures with no useful
in-plan alternative. No quota starts. Immediate safety stops apply.

No native launch/debugger/UAC wait, native/captured/graphical parity, new
schema, generalized travel, P55/Vega/Konal, quest/Diary installation, commerce,
combat, protected-root mutation or speculative optimization. Native T38
provider `+0x08` and controlled Client Player join stay parked. No user action
required. Latest review: `reviews/review-RE-C400-r1.md`. G2/G4 remain PARTIAL;
`project_complete:false`; optimization UNMEASURED.
