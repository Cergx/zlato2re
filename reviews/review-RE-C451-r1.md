# RE-C451 r1 final review — CLOSED COMPLETED for the narrow inventory lifecycle; select RE-C452

**Decision: `close_completed` → RE-C452 r1/G3/N2.**
`acceptance_met:true` only for the declared production-Tk inventory open/
selector/held-Load/fresh-reader outcome; `strict_harness_acceptance_met:false`,
`full_identity_state_resource_equality_met:false`, `cycle_closed:true`,
`project_complete:false`. Baseline/review baseline2571; starts2572–2574,
3/3 interval and3/10 cycle. Canonical outcomes are `completed`/`completed`/
`completed`; no failed, interrupted or unfinished ID exists. Seven unused
ceiling starts do not transfer. One C451 reporter is required after verified
C452 activation.

## Actual behavior and acceptance

The product change is bounded: the existing-window branch of
`replay/input_play.py:open_journey_inventory` now calls only `deiconify()`;
the new Toplevel path contains no explicit `focus`/`lift` call. Current source
SHA-256 is `d2d12cd7a97290ff6649c8770f7e46da4904cb66e0b83f68cdd07cd9bde46643`.
This removes the prior unconditional lift; it does not prove universal Tk
focus behavior or physical desktop safety.

Parent PID6860 launched held child4492 and distinct fresh child22300 with
matching recorded argv/cwd and observed return0. Both consumed valid schema26
SHA-256 `b1a6eff711f62a5eeb5346a71b4cb57189c78713d106f109ca65ca6800e00d24`;
the held child also consumed altered branch
`2d7b3466af69e970ffe7b003d8c04b5ce3ea0ab2ed3281db1ab8ade2a415191e`.
The four retained streams are empty and their recorded SHA-256 values match.

The held artifact establishes the narrow consumer behavior:

- Exactly one inventory Toplevel is present after the real Inventory control.
  Its complete recorded rows are `1. Деньги  x995` and
  `2. Качественный стальной меч  x2`; the recipient list contains the sole
  `L10.P543_Anarchists_Agent/MON_1_0_1` amount5 row. The total label is
  `Carried total: 40 native units (4 kg) from 2 owned row(s)`.
- Exact selector`2` prints reference532/amount2, packaged sword name,
  description and20-unit per-item weight. Invalid`9:9` produces the named
  one-exact-row refusal; rows/state/file stay equal and the same selector
  retry restores the identical detail.
- With sword selection/detail visible, altered-branch Load is refused by the
  post-8390 branch name. The Toplevel identity, rows, selection, detail, total,
  selector, 21-key session snapshot and both document hashes are preserved;
  only the selected path changes to the invalid file.
- Unchanged valid same-control retry keeps the same Toplevel identity and
  restores exact rows/total/selector/session without duplication. Selection
  and detail clear on this successful reload, so no stale selected-row detail
  survives.

The fresh child restores page-free with the same complete recorded Hero and
recipient rows, repeats the exact sword detail, records zero `choose` calls and
leaves the document hash unchanged. Reviewer JSON comparison confirms held
and fresh rows/recipients/detail are byte-for-byte equal as decoded strings.

Independently recalculated artifact SHA-256 values: `inventory.json`
`89ccf82b308a1f646053410ba63071b7a6edca2abcc7f8017fed0d2d5b70206d`,
`inventory-fresh.json`
`202346a635d501fd697ed4ea599aa9328332265142d9d36c0cff00da12501964`,
and `manifest.json`
`489856f4a4c3c655be398dcbb00f0c18aa8b6726ba6879ee1c6c2f050d65f72e`.
Recorded focused results are2572`1 OK5.026s`,2573`1 OK5.728s` and joined
2574`1 OK11.055s`; this review did not rerun them.

## Verifier and provenance limits

The checked-in child assertions are weaker than the plan: row checks use
substrings, do not compare the complete row set to the decoded document, and
do not assert the numeric total. The fresh child does not capture its total
label, and the manifest contains no run-time source/resource hash set. Exact
held/fresh equality and the held total above are reviewer findings from the
retained JSON, not strong checked-in regression predicates. The successful
valid retry intentionally clears selection/detail; only refusal preservation
includes them.

These gaps prevent claiming strict harness acceptance, a full resource-read
census or universal all-state equality. They do not erase the observed narrow
lifecycle behavior. All behavior remains production-Tk PORT_ONLY with real
widgets, programmatic events and mocked mainloop. No physical pointer/
screenshot, native/captured/admitted parity, equipment/use/drop/transfer,
P251 child55/Diary, P333, P382/P618 or whole-game completion is claimed.
No repeated equivalent failure or measured performance bottleneck occurred;
optimization is UNMEASURED and focused timings are correctness results.

## RE-C452 r1/G3/N2 — earned inventory Restart/Load lifecycle

Close the remaining bounded C436 lifecycle seam using the now-accepted C451
method, not another physical/focus campaign. Baseline/review baseline2574;
next2575; review by2576; N2:

1. **2575 — Restart with the earned view open.** Resume the exact C451
   schema26 in a distinct gated child, open the sole inventory Toplevel, select
   the sword and invoke the real Restart control. Require the same Toplevel
   identity, explicit no-owner/unavailable Hero and recipient state, no stale
   earned rows/selection/detail/total, and the existing restart session
   semantics. Preserve both document byte hashes. Repair only a reached stale
   view or rollback defect; retain exact before/restarted captures.
2. **2576 — valid Load and fresh continuity.** Through the same real Entry/Load
   control, restore the unchanged valid schema26 into that same Toplevel.
   Require exact Hero995/sword2/P543 MON5 rows, packaged sword detail,40-unit
   total and session without duplication. Recheck altered-branch refusal after
   Restart, close/reopen identity, and a distinct fresh child. Strengthen the
   retained assertions to compare complete rows, total and cross-child
   equality, and record current source/resource/document hashes before launch.

No new save schema, launcher/viewer/owner model, equipment/transfer, native
producer, physical pointer/screenshot, full selector matrix, P251/P333/P382/
P618, aggregate suite or optimization claim. Authoritative, legacy and base
roots remain immutable. No user action is required. G3/G5 and
`project_complete:false` remain PARTIAL/incomplete.

## Archives and default handoff

Verbatim final plan and pre-reset reports are
`reviews/archive/RE-C451/task-plan-r1.md` SHA-256
`35f9ca3de01de8f4532d3791d5bb07cc44a9b00543ba8d7f199988c2ca1ea277`
and `reviews/archive/RE-C451/iteration-reports.md` SHA-256
`eba3d927e41d66a9a9e82b5998097e6386d6bd442bba29519a79cf159904b868`.
`reviews/archive/RE-C451/closure.json` records the completed narrow outcome,
range2572–2574 and count3/10. Recovery preimage:
`reviews/transitions/RE-C451-to-RE-C452.pre-transition.json`. Reporter inputs:
`reviews/archive/RE-C451/reporter-inputs.json`. Ready close receipt LAST:
`reviews/transitions/RE-C451-to-RE-C452.json`.

Default independently verifies the authentic specialist bridge receipt/result,
binds its run ID, runs`verify-transition`, aligns sole STATE/NEXT without
rewriting owner edits, then runs`activate`. Dispatch and acknowledge one C451
reporter before begin2575. Preserve all three starts/reports, immutable
finish/evidence bytes and C450/C451 archives. This review ran no test, build,
formatter, game, debugger, input, capture, activation, reporter, agent or git
mutation.

Recommended sole Current NEXT: **RE-C452 r1/G3/N2 (baseline/review baseline2574;
next2575, review by2576): prove the earned schema26 inventory Toplevel through
Restart and valid same-control Load, then strengthen exact fresh rows/detail/
total and provenance joins. PORT_ONLY. RE-C451 CLOSED COMPLETED at3/10 for the
narrow inventory lifecycle; activation/reporter gate before2575.**
