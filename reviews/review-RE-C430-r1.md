# RE-C430 r1 final review — CLOSED PARTIAL; select packaged-reader/lifetime completion

**Decision: `close_partial` → RE-C431 r1/G3/N3.** Keep C430 baseline/review
baseline2497. Canonical partial starts/reports2498–2500 count (3/10), final
interval3/3. No failed, interrupted or unfinished start remains.
`acceptance_met:false`, `gameplay_target_met:false`, G1/G3/G5 and
`project_complete:false`. The seven unused C430 ceiling starts do not transfer.
One C430 reporter is required after verified C431 activation.

## Actual behavior and retained proof

- `test_zzzz_commander_payment` now plays the ordinary production Journey route:
  Commander7807→8390 earns sword532×1, the exact l10_1→l10_2 handoff reaches
  P5437741, a paired-payment preparation fault preserves state, and retry pays
  to7750 with Hero812=995/sword532=1/recipient `MON_1_0_1=5`. The shared window
  opens through `Inventory`/`Recipient owners` and asserts all three rows.
  This is the planned ordinary caller, not the C385 post-8390 sword×2 fixture.
- The unbound `l33_p333_resume` path is wired in `replay/input_play.py`: profile
  detection at748–790 and877–924, and the L3_3 launcher at9151–9155.
- Recorded checks, not rerun: iteration2498 1 OK60.342s, iteration2499
  1 OK60.694s, iteration2500 1 OK60.635s. Evidence2498 also records
  `py_compile`. The final retained directory contains a paid schema5 checkpoint,
  a distinct PID paid-child reader and thirteen Journey-panel screenshots.
- The ordinary test selects the sword and checks `reference=532 amount=1` plus
  packaged weight. It never selects the recipient row, never asserts the exact
  carried-total label, and does not compare checkpoint bytes at the recipient
  fault. One stale recipient-status assertion remains at
  `tests/test_tk_journey_panel.py:8736-8737`: after `Recipient owners`, it still
  expects `no authored non-Hero moves` in Journey status instead of inspecting
  the shared window. The claim that all stale assertions were migrated is
  withdrawn.
- The 2499 fault is not an actual packaged-reader failure. The test patches
  `created[0].print_owners` with a wrapper that raises before calling the real
  method (`tests/test_tk_journey_panel.py:2353-2377`). The real method resolves
  `tech_names.sdb`, item names and descriptions at
  `replay/placed_terminal.py:857-869`; none executes in the failing call. The
  older `ZLATO2RE_TEST_RECIPIENT_READ_FAULT` pre-reader hook also remains at
  `replay/input_play.py:6785-6787`.
- The wrapper fault proves a named recipient-list refusal, absence of stale
  P543 rows, unchanged Journey status/session snapshot and exact same-control
  row retry. It does not prove whole-section reader atomicity. On failure,
  `update_journey_recipients` clears the recipient Listbox but leaves the shared
  detail Text unchanged (`replay/input_play.py:6766-6792`); the ordinary test
  never selects a recipient before the fault, so stale-detail behavior is
  unobserved.
- Restart with the window open clears P543 and x995 rows without a session
  snapshot delta. Held Load restores the same saved paid checkpoint, exact
  Hero/recipient rows and sword detail. The test does not select detail before
  Restart, prove a distinct session identity, isolate recipient-only refresh,
  or show that selections/detail cannot cross sessions. The signature still
  uses Hero owner/current object IDs rather than an explicit session key
  (`replay/input_play.py:6627-6646`).
- Journey-close child destruction and same-launcher ownership re-entry are not
  exercised. The test ends with `panel.destroy(); root.destroy()`. Its separate
  `paid_gui_reader.py` child proves paid checkpoint continuity, not ownership
  child lifetime or same-launcher re-entry.
- The final run directory has no ownership manifest. `08-owners.png` and
  `08a-sword-detail.png` are byte-identical (SHA-256
  `6d3334658c47d24deb6461e044c36cb2d634949aaf9402278668550b3ca1561f`): `shot()`
  captures the Journey panel, not the inventory Toplevel. PID/argv/actions,
  source/test/resource hashes, ownership before/refusal/retry snapshots,
  recipient detail and carried total are not joined in one artifact.

## First unmet planned predicate

**The 2498 ordinary-caller acceptance is incomplete.** Exact paid rows and the
sword detail are supported, but recipient selection/exact packaged detail and
the exact carried total are not asserted, and at least one stale assertion
still reads Journey status. This is a static contract gap, not a claimed failing
run of that separate consumer.

The next unmet predicate is the planned real recipient packaged-reader fault
with rows/detail atomicity and checkpoint-byte preservation. The current fault
stops before `print_owners` reads any packaged source. Distinct Load/Restart
identity, recipient-only refresh, child close/re-entry and the complete joined
artifact remain unaccepted.

## Operational assessment and coherent successor

C430 used three starts with no repeated equivalent failure and no measured
performance regression. Each focused caller run replayed the full route in
about60 seconds; there is no comparative baseline, so optimization remains
UNMEASURED. The operational miss is again seam/artifact selection: the fault
was patched above the real reader, the recipient/detail/total assertions were
omitted, and screenshots captured the wrong window. Do not add another detached
fixture or owner model.

**RE-C431 r1/G3/N3** finishes the existing ordinary paid ownership consumer:

1. **2501 — real packaged-reader transaction and exact caller detail.** Select
   the recipient row, assert its exact packaged line and the exact carried
   total, and finish the stale assertion cutover. Fail one actual packaged read
   used by `print_owners`; require a named whole-section refusal with no partial
   or stale recipient rows/detail, unchanged status/snapshot/checkpoint bytes,
   then restore and retry the same control exactly once. Remove obsolete
   pre-reader/method-boundary-only fault hooks from this consumer.
2. **2502 — identity and lifetime.** Observe recipient-only refresh with Hero
   rows unchanged; prove distinct held Load/Restart identities cannot leak
   rows, selections or detail; close Journey and verify child destruction
   without unrelated motion; re-enter through the same launcher with one fresh
   child and no stale state.
3. **2503 — joined artifact and focused acceptance.** Record parent/child
   PID/argv/return codes, actions, source/test/resource hashes, session identity,
   exact rows/details/total and before/refusal/retry/Load/Restart/re-entry
   snapshots with checkpoint hashes. Capture the actual ownership Toplevel.
   Run the ordinary paid caller and directly affected inventory, owner-reader
   and lifecycle checks after the final edit.

Acceptance remains the existing production-Tk consumer only. No new viewer,
owner model, transfer action, route, save schema, equipment/use/drop/commerce,
P333 continuation, native/captured/physical parity or speculative optimization.
C301/C426/C422–C425 proof tails and native parity stay parked. User assistance
is not required.

## Default handoff and reporting

Independently verify the specialist bridge receipt/result and bind its run ID.
Run `python tools/re_workflow.py verify-transition --receipt
reviews/transitions/RE-C430-to-RE-C431.json`, align factual STATE/NEXT without
rewriting owner edits, then `activate`. Dispatch and acknowledge one C430
reporter from `reviews/archive/RE-C430/reporter-inputs.json` with a fresh
parent-clock `recorded_utc` before begin2501. Preserve starts/reports2498–2500,
immutable finish bodies and current run artifacts.

Keep `Iteration:2500`, mode, STOP, owner, roles and searchable STATE. Record
**RE-C430 final r1 CLOSED PARTIAL at3/10 (PORT_ONLY)**: the ordinary
Commander→P543 caller, exact Hero995/sword1/recipient5 rows, sword detail,
method-boundary refusal/row retry, paid Load and Restart row clearing are
retained. Recipient detail/total, complete stale-assertion migration, an actual
packaged-reader fault with detail/byte atomicity, distinct identity/lifetime
and the joined ownership artifact remain unaccepted. Sole Current NEXT after
verified transition and acknowledged reporting:
**RE-C431 r1/G3/N3 — next2501, review by2503: complete the existing ordinary
paid ownership consumer's real packaged-reader atomicity, exact details/total,
identity/lifetime and joined artifact. PORT_ONLY.**
