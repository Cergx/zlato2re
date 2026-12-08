# RE-C431 r1 final review — CLOSED PARTIAL; select ownership atomicity/identity evidence

**Decision: `close_partial` → RE-C432 r1/G3/N2.** Keep C431 baseline/review
baseline2500. Canonical partial starts/reports2501–2503 count (3/10), final
interval3/3. No failed, interrupted or unfinished start remains.
`acceptance_met:false`, `gameplay_target_met:false`, G1/G2/G3/G5 and
`project_complete:false`. The seven unused C431 ceiling starts do not transfer.
One C431 reporter is required after verified C432 activation.

## Actual behavior and retained proof

- `test_zzzz_commander_payment` remains the ordinary production Journey caller:
  Commander7807→8390 earns sword532×1, the exact l10_1→l10_2 handoff reaches
  P5437741, and retry pays to7750. One shared window asserts Hero812=995,
  sword532×1 and recipient `L10.P543_Anarchists_Agent/MON_1_0_1=5`.
- The test selects the recipient Listbox row and observes that same formatted
  row in the shared detail pane. It checks that the carried-total label contains
  the numeric value returned by `_carried_total_with_contributions`, and retains
  the exact sword detail/reference/weight assertions.
- Iteration2501 fails the actual `packaged_item_description` callable once.
  `print_owners` prepares its complete body before publication; the recipient
  section shows the named refusal, no P543 row remains, and the same
  `Recipient owners` control calls the real reader again and restores the exact
  prior rows. Journey status and `print_inspect` state remain equal.
- `update_journey_recipients` now clears the shared detail before attempting the
  read. The test does not assert that cleared refusal-time detail.
- Journey close destroys the single ownership Toplevel. The same launcher opens
  one fresh Journey with no ownership child, selection or stale rows. This is
  the planned lifetime predicate, narrowly accepted.
- Recorded checks, not rerun: iteration2501 1 OK60.367s, iteration2502
  1 OK62.576s, iteration2503 wrapper 1 OK63.180s; the wrapper's child reports
  1 OK62.764s. `runs/iteration2503-c431/manifest.json` records child PID5844,
  argv, returncode0, stdout/stderr and four source/test hashes. Those four
  hashes match the current files at review time. The separate paid reader
  records PID6004 and checkpoint continuity; it is not ownership lifetime.

## First unmet planned predicate

**Exact recipient detail/total acceptance is not independently established.**
The recipient-detail assertion compares the shared Text against the very
Listbox string that `recipient_select` copies there; it does not independently
resolve and compare the packaged person/item/reference/amount/name/description
line. The total assertion is substring membership, not equality of the complete
`Carried total` label. The evidence2501 phrase “Exact recipient detail and
carried total asserted” is therefore withdrawn as full acceptance.

The next unmet predicate is refusal-time detail/checkpoint atomicity. The test
asserts recipient rows, status and session snapshot, but never reads the shared
detail after the fault and never compares checkpoint bytes at that boundary.
The product clears detail, but the planned consumer observation is absent.

Further acceptance remains open:

- `tests/test_tk_journey_panel.py:8794` still expects `no authored non-Hero moves`
  in Journey status after `Recipient owners`; the stale caller migration is
  incomplete. The obsolete `ZLATO2RE_TEST_RECIPIENT_READ_FAULT` pre-reader hook
  remains in `replay/input_play.py:6790-6792` and the schema26 consumer.
- Every ordinary-caller `Recipient owners` action force-refreshes. No controlled
  recipient-only change proves automatic signature refresh with Hero rows
  unchanged.
- Held Load restores the same paid checkpoint and Restart clears rows, but no
  distinct Load/Restart identity is recorded and no selected recipient detail
  is proven unable to cross those transitions.
- `tests/test_c431_joined_artifact.py:53` asserts `digest(path) == digest(path)`,
  a tautology. The manifest has no required action sequence, before/refusal/
  retry/Load/Restart/re-entry snapshots, ownership rows/details/total,
  checkpoint hashes, resource hashes, parent PID or nested paid-child join.
- `08-owners.png`, `08a-sword-detail.png` and `13-paid-child.png` capture the
  Journey panel/context menu, not the ownership Toplevel. The complete required
  ownership artifact and actual Toplevel screenshots remain absent.

## Operational assessment and coherent successor

C431 used three starts with no repeated equivalent failure and no measured
performance regression. Each focused caller run replayed the full route in
about60 seconds; no comparative baseline exists, so optimization remains
UNMEASURED. The operational miss is again verifier/artifact selection: a real
reader fault landed, but exact independent detail, refusal-time detail/bytes,
identity observations and artifact keys were omitted. Do not add another owner
model, viewer or detached fixture.

**RE-C432 r1/G3/N2** closes the remaining contract on the existing ordinary
paid consumer:

1. **2504 — exact atomicity and session identity.** Independently resolve the
   expected recipient packaged line and compare the exact Listbox/detail body;
   assert the complete carried-total label. Migrate the remaining stale
   recipient-status assertion and retire the obsolete pre-reader hook if no
   consumer uses it. At the real reader fault, assert empty shared detail,
   named recipient-section refusal, unchanged Hero rows/status/session and
   exact checkpoint bytes, then same-control retry publishing the complete
   body once. Observe a controlled recipient-only refresh with Hero rows
   unchanged, and distinct held Load/Restart identities with no row, selection
   or detail leakage.
2. **2505 — self-verifying joined ownership artifact.** Replace the tautological
   wrapper check with named required-key and current-hash assertions. Join
   parent/child/nested PID/argv/return/streams, control actions, current
   source/test/resource hashes, session identities, exact rows/details/total,
   checkpoint hashes and before/refusal/retry/Load/Restart/re-entry snapshots.
   Capture the actual ownership Toplevel. Run the ordinary paid caller and
   directly affected inventory, owner-reader and lifecycle checks after the
   final edit; no aggregate suite is required.

Acceptance remains the existing production-Tk consumer only. No new viewer,
owner model, transfer action, route, save schema, equipment/use/drop/commerce,
P333 continuation, native/captured/physical parity or speculative optimization.
C301/C426/C422–C425 proof tails and native parity stay parked. User assistance
is not required.

## Default handoff and reporting

Independently verify the specialist bridge receipt/result and bind its run ID.
Run `python tools/re_workflow.py verify-transition --receipt
reviews/transitions/RE-C431-to-RE-C432.json`, align factual STATE/NEXT without
rewriting owner edits, then `activate`. Dispatch and acknowledge one C431
reporter from `reviews/archive/RE-C431/reporter-inputs.json` with a fresh
parent-clock `recorded_utc` before begin2504. Preserve starts/reports2501–2503,
immutable finish bodies and current run artifacts.

Keep `Iteration:2503`, mode, STOP, owner, roles and searchable STATE. Record
**RE-C431 final r1 CLOSED PARTIAL at3/10 (PORT_ONLY)**: ordinary paid rows,
recipient row selection, real packaged-reader refusal/row retry, close/re-entry
and a four-hash child manifest are retained. Independent exact recipient
line/total, refusal-time detail/checkpoint bytes, complete stale-assertion
migration, recipient-only refresh, distinct identity isolation and the complete
joined Toplevel artifact remain unaccepted. Sole Current NEXT after verified
transition and acknowledged reporting:
**RE-C432 r1/G3/N2 — next2504, review by2505: close exact ownership atomicity,
session identity and the self-verifying joined Toplevel artifact on the existing
ordinary paid consumer. PORT_ONLY.**
