<!-- re-reports {"cycle_id":"RE-C126","revision":1,"review_baseline":1563,"N":3} -->

# Active autonomous RE iteration reports

C126 r1/G2/N3 (random-range call-result targets — nap_dlg/money), baseline 1563, review baseline 1563; counted 0/10, interval 0/3, next 1564/review by 1566, hard 10. r1 inputs of C125 archived BEFORE the genuine-cycle close: final r2 plan `reviews/archive/RE-C125/task-plan-r2.md`, all four reports `reviews/archive/RE-C125/iteration-reports-before-close.md`, disposition `reviews/archive/RE-C125/closure.json` (cycle_closed:true). Review: `reviews/review-RE-C125-r2.md` (close_partial, cycle closed). No REPORTS reset by reviewer; 1560 COMPLETED, 1561 COMPLETED, 1562 PARTIAL, 1563 COMPLETED preserved verbatim in the archives with their body_sha256/started_utc markers.
C125 CLOSED PARTIAL finalr2 at 4/10, acceptance_met:false (1560 reader + unknown-name 0.0 with regression, suite 736 OK; 1561 13/358 consumer join with pinned l14.p238_volxv, placement 18 OK; 1562 manager +0x18/+0x1C mechanism with 0x14043269/0x14001EF4, tag-50 site open; 1563 33-site scan with loader exclusion and register-carried reason, no VA claimed; six ceiling starts unused).
Review: reviews/review-RE-C125-r2.md.
Archives/closure/reporter inputs: reviews/archive/RE-C125/.
Recovery: `reviews/transitions/RE-C125-to-RE-C126.pre-transition.json`.
Ready genuine-cycle receipt LAST: `reviews/transitions/RE-C125-to-RE-C126.json`.
Default verifies authentic completed bridge/verify-transition, aligns sole STATE/NEXT at 1563 preserving 1560-1563/1411/history/lessons/all accounting, activates, then ONE verified existing @task C125 reporter with fresh parent-clock UTC/unique complete result/ack BEFORE 1564. No reviewer activation/dispatch.
C124 CLOSED PARTIAL finalr5 at 9/10 preserved; C123 CLOSED PARTIAL finalr1 preserved; C122 CLOSED PARTIAL finalr1 preserved; C121 CLOSED COMPLETED finalr1 preserved; C120 CLOSED COMPLETED finalr1 preserved; C119 CLOSED PARTIAL finalr1 preserved; C118 CLOSED PARTIAL finalr2; C117 CLOSED PARTIAL finalr2; C116 CLOSED COMPLETED finalr1 preserved; C115 CLOSED PARTIAL finalr2 preserved; C114 CLOSED PARTIAL finalr2; C113 CLOSED PARTIAL finalr3; C112 CLOSED PARTIAL finalr3; C111 CLOSED PARTIAL finalr1; C110 CLOSED PARTIAL finalr2; C109/C108/C107/C106/C105 PARTIAL; C104 COMPLETED; C103 PARTIAL; C102 COMPLETED; C101 PARTIAL; C100/C099/C098 COMPLETED preserved; C097/C096 PARTIAL; C095/C094/C093 COMPLETED unchanged.

<!-- re-start {"iteration": 1564, "iteration_id": "Iteration1564", "cycle_id": "RE-C126", "started_utc": "2026-11-02T18:28:03.487611+00:00"} -->

<!-- re-report {"iteration": 1564, "iteration_id": "Iteration1564", "cycle_id": "RE-C126", "outcome": "completed", "body_sha256": "4fa6f9840590a55c214d2f74fa119b3402a0e1b4b75255d5a024d91f4eca8e0d"} -->
# Iteration1564 — RE-C126 r1 (random-range reader)

Intended: implement the random-range call-result class with handler addresses,
packaged anchors, and a port join plus an observing regression.

Actual (static RE + product change + tests):
- handler **0x14041BF8** for `RS_GetRandMinMaxI` 0x0700000A: argument gate
  0x14038C6C (failure returns the double at 0x14091510 = 0.0); body pushes
  `[0x14089748]` (high) and `[0x14089740]` (low) and calls **0x140061E4**, which
  returns low when high <= low and otherwise calls the generator **0x1406C09F**:
  `state = state*0x343FD + 0x269EC3`, return `(state>>16) & 0x7FFF`. The result is
  `low + trunc((draw * 2^-15) * ((high - low) + 0.99999))` (0x1408D7B8 =
  3.051850947599719e-05, 0x1408D7B0 = 0.99999).
- packaged anchors: **893** call nodes in **117** members; re-entry examples
  `priest.age.cs` (`priest_povtor = rand(0,7)`), `37_1_soul.age.cs`
  (`soul_povtor`), `bear_1.age.cs` (`bear_1_povtor = rand(0,3)`).
- product: the evaluator advances the same LCG from a caller-supplied
  `random_seed`, one draw per call, and refuses with
  `no random stream source` when absent; `placed_dialogue_page` forwards it.
- observing: `priest.age.cs` with LastPhrase 3950 / LastAnswer 568 writes
  `priest_povtor` **1.0** at seed 12345 and **0.0** at seed 7; without a seed the
  same path raises. Before the arm the class refused as an unsupported call
  result target.
- coverage on the reduced corpus (person parameters only): 290/778 -> **292/782**
  pages; the pinned 334/832 counts are unaffected.
- verification: 52 targeted tests OK, full suite **741 OK** (was 736); floors
  30->33 and 18->19.

Native randomness is reproducible because the generator is a plain LCG whose
state is session state; the seed is the supplied input. Next: the money variant
(`l1_2.p396_tipograf_leader`) if it needs a different handler, or the same arm's
second consumer class.
<!-- /re-report -->

<!-- re-start {"iteration": 1565, "iteration_id": "Iteration1565", "cycle_id": "RE-C126", "started_utc": "2026-11-02T18:40:07.273325+00:00"} -->

<!-- re-report {"iteration": 1565, "iteration_id": "Iteration1565", "cycle_id": "RE-C126", "outcome": "completed", "body_sha256": "66b2c9a9c18d9b4090c5e249fd3ebd1452f475e2d5c1d0a2a68774022b016c53"} -->
# Iteration1565 — RE-C126 r1 (random consumer verification)

Intended: verify the 1564 random arm against the placed corpus and pin its effect.

Actual:
- with the full corpus inputs (person parameters, item counts, level persons) the
  seed moves exactly **three** placed rows: `l8.p633_totalizgmur` (l36 184,120)
  -> page **16950** and `l5_male2` (l5_1 206,149) -> page **2671**, both of which
  stop at `no random stream source` without a seed; `l1_2.p396_tipograf_leader`
  (l1_2 57,229) clears the random arm and then fails on the next named limit,
  `unsupported call result target 'svet_tipmoney_time_now'`.
- corpus pages: 331/358 graphs (829 rows) without a seed -> **333/358 (833 rows)**
  with seed 12345 under these inputs.
- product: one behavioural test pinning the two pages and the two refusals;
  `test_dialogue_placement.py` floor 19 -> 20.
- verification: placement file 20 tests OK, full suite **742 OK** (was 741).
- no new mechanism claimed; the residual `svet_tipmoney_time_now` is the next
  hold-out and is explicitly out of this cycle.

Next (1566, review boundary): review the C126 interval (1564 arm + 1565
verification), then decide extend/close.
<!-- /re-report -->
<!-- re-start {"iteration": 1566, "iteration_id": "Iteration1566", "cycle_id": "RE-C126", "started_utc": "2026-11-02T18:48:38+00:00"} -->

<!-- re-report {"iteration": 1566, "iteration_id": "Iteration1566", "cycle_id": "RE-C126", "outcome": "completed", "body_sha256": "471097b4dedd9cfab20f3c3ce157e12a3bef10a154a95371b6b0135f50f6f9ad"} -->
# Iteration1566 — RE-C126 r1 (random viewer cutover)

Intended: make the random stream source part of the viewer's own placed-dialogue
contract, so the arm is reachable through the real consumer rather than only in
tests.

Actual:
- `placed_dialogue.open_placed_dialogue` and
  `input_play.placed_view_at_player_pixels` now take `random_seed` and forward it
  to `placed_dialogue_page`; the default stays `None`, so nothing is invented and
  graphs that need a draw still fail closed when the caller has no source.
- new test `tests/test_placed_dialogue.py::test_the_viewer_forwards_the_random_stream_source`
  drives `l36 (184,120)` `l8.p633_totalizgmur` through the viewer: page **16950**
  with seed 12345, `no random stream source` without.
- verification: viewer file 7 tests OK, full suite **743 OK** (was 742), floor
  6 -> 7.

Interval state: three starts used (1564 arm, 1565 corpus verification, 1566
consumer cutover); review due at this boundary.

Accounting note: this start was recorded by reconciliation after the work, because `begin` was skipped; the marker carries the real start time 2026-11-02T18:48:38+00:00 and the iteration is counted once.
<!-- /re-report -->
