<!-- re-plan {"cycle_id":"RE-C402","revision":2,"status":"active","type":"Playable onward passage from returned L3_1 to L3_3","global_milestone":"G4","baseline_iteration":2428,"review_baseline":2429,"N":2,"latest_review":"reviews/review-RE-C402-r1.md"} -->
# RE-C402 r2 — Verify recovery on the playable L3_1→L3_3 passage

## Outcome and accounting

Cycle baseline2428; review baseline2429; next2430, review by2431 (N=2,
hard maximum10 unique substantive starts). Preserve partial start/report2429
(1/10); no failed, interrupted or unfinished starts. The r1 review deadline
is unchanged. Verify the specialist and apply the same-cycle revision before
begin2430, subject to STOP/ownership/workflow gates. No report reset or reporter.

From the same viewer that earned p344's `podstrekatel_povtor=3.0` and
returned to `L3_1_e_L3_2 (194,64,3)`, offer one explicit onward action to
`L3_3_e_L3_1 (157,38,5)` with a supported movable Player. Do not make the
player restart the viewer or choose a fresh starting position. This is a new
destination, not another C401 acceptance attempt.

## Dependent work

1. **Reach one real packaged refusal.** Reuse `evidence/product-iteration-2429.json`,
   `exact_l31_l33_handoff`, and the gated production widget in
   `tests/test_c395_destination_context.py`. The successful path already binds
   TDSC asset33 and the movable L3_3 entry. Start with the earned p344/Return
   prefix; use the same onward button, not the install observer as a driver.
   Add a fresh action-local trace of actual packaged reads, keyed by archive,
   full member and consumer. Scope a one-shot fault to the entry reader's
   `levels\single\l3_3\l3_3.sef` read in `travel.entry_point` after the trigger,
   destination `.lvl` and lightmap have been read. Do not fault earlier reads of
   the same SEF by the scene loader. Record whether the read returned bytes or
   refused; hash actual returned bytes, not a second `Pak.read`.
2. **Check preservation and the installed consumer.** Validate admission
   against the live returned scene/Player/named entry and current dialogue
   state without requiring the Player to remain at the entry coordinates.
   Fix only exposed product gaps (including naming the exact edge/member on
   refusal). Sample the live viewer at the refusal and retry boundaries, not
   cached install records. Restore only the read and invoke the same button
   again; verify rendered destination, one adoption and one legal ordinary
   step. Retain a new C402 artifact; don't overwrite the C400 manifest or
   replay the C400 matrix/C401 proof tail. Complete this in one start if the
   acceptance holds; use the second only for an exposed gap. Early review
   follows the documented triggers, not success of an intermediate checkpoint.

## Observable acceptance

- The same viewer earns `3.0`, returns to L3_1 with it, and exposes an
  enabled, labelled onward control only in the supported returned context.
  Bind the visible action to the exact route, trigger resource, destination
  archive/member reads and entry. Observers may sample live state but must
  not drive travel, install a Player or set its coordinates.
  Include the consumed `trigger_33.csx`, `l3_3.lvl`, `layer.jpg` and
  entry-reader `l3_3.sef` reads, exact entry and action identity in the trace.
- One fault is keyed by archive, full member and onward caller, hits a
  required read on that action and produces a named refusal. Compare
  immediate live scene/entry, Player/position, published view/frame and
  committed state (allow only the refusal diagnostic); the same control
  remains usable. Restore only that read; observe the real read succeed
  and exactly one adoption on retry. A whole-helper exception, fixed
  action labels, or hashes from a second unrelated read do not count.
- The new title/status and frame show L3_3 and `L3_3_e_L3_1 (157,38,5)`;
  its distinct supported Player takes a legal ordinary step. L3_1 action
  context is retired, `podstrekatel_povtor=3.0` survives, and evaluated
  `4.0` never becomes committed. Verify only changed travel and its focused
  viewer caller, not the C400 matrix or the remaining C401 proof tail.

PORT_ONLY explicit passage. No general travel, guessed trigger activation,
native launch/UAC, foreground input, native/captured/graphical parity, new
checkpoint schema, quest installation, commerce or combat. Native T38
provider `+0x08` and controlled Client Player stay parked. No user action
or measured optimization. G2/G4 PARTIAL; `project_complete:false`.
