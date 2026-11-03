<!-- re-reports {"cycle_id":"RE-C133","revision":1,"review_baseline":1582,"N":3} -->

# Active autonomous RE iteration reports

C133 r1/G2/N3 (tag-15 store runtime observation of a traversed node, C128-named method), baseline 1582, review baseline 1582; counted 0/10, interval 0/3, next 1583/review by 1586, hard 10. r1 inputs of C132 archived BEFORE the genuine-cycle close: final r1 plan `reviews/archive/RE-C132/task-plan-r1.md`, all three reports `reviews/archive/RE-C132/iteration-reports-before-close.md`, disposition `reviews/archive/RE-C132/closure.json` (cycle_closed:true). Review: `reviews/review-RE-C132-r1.md` (close_completed, cycle closed). No REPORTS reset by reviewer beyond this next-cycle header; 1580 COMPLETED, 1581 COMPLETED, 1582 COMPLETED preserved verbatim in the archives with their body_sha256/started_utc markers.
C132 CLOSED COMPLETED finalr1 at 3/10, acceptance_met:true (1580 static census plus save falsification with pages 203/15693/9551, suite 761 OK; 1581 executed ledger with seller join 6292 and measured shapes, corpus 348/848, suite 762 OK; 1582 session-input closure with 351 pages and one tag-15 refusal, suite 763 OK; seven ceiling starts unused).
Review: reviews/review-RE-C132-r1.md.
Archives/closure/reporter inputs: reviews/archive/RE-C132/.
Recovery: `reviews/transitions/RE-C132-r1-to-RE-C133.pre-transition.json`.
Ready genuine-cycle receipt LAST: `reviews/transitions/RE-C132-r1-to-RE-C133.json`.
Default verifies authentic completed bridge/verify-transition, aligns sole STATE/NEXT at 1582 preserving 1580-1582/1411/history/lessons/all accounting, activates, then ONE verified existing @task C132 reporter with fresh parent-clock UTC/unique complete result/ack BEFORE 1583. No reviewer activation/dispatch.
C131 CLOSED PARTIAL finalr1 at 3/10 preserved; C130 CLOSED COMPLETED finalr1 at 3/10 preserved; C129 CLOSED COMPLETED finalr1 at 3/10 preserved; C128 CLOSED PARTIAL finalr1 at 2/10 preserved; C127 CLOSED PARTIAL finalr1 preserved; C126 CLOSED PARTIAL finalr1 preserved; C125 CLOSED PARTIAL finalr2 preserved; C124 CLOSED PARTIAL finalr5 preserved; C123 CLOSED PARTIAL finalr1 preserved; C122 CLOSED PARTIAL finalr1 preserved; C121 CLOSED COMPLETED finalr1 preserved; C120 CLOSED COMPLETED finalr1 preserved; C119 CLOSED PARTIAL finalr1 preserved; C118 CLOSED PARTIAL finalr2; C117 CLOSED PARTIAL finalr2; C116 CLOSED COMPLETED finalr1 preserved; C115 CLOSED PARTIAL finalr2 preserved; C114 CLOSED PARTIAL finalr2; C113 CLOSED PARTIAL finalr3; C112 CLOSED PARTIAL finalr3; C111 CLOSED PARTIAL finalr1 preserved; C110 CLOSED PARTIAL finalr2; C109/C108/C107/C106/C105 PARTIAL; C104 COMPLETED; C103 PARTIAL; C102 COMPLETED preserved.

<!-- re-start {"iteration": 1583, "iteration_id": "Iteration1583", "cycle_id": "RE-C133", "started_utc": "2026-11-03T01:50:58.240855+00:00"} -->

<!-- re-report {"iteration": 1583, "iteration_id": "Iteration1583", "cycle_id": "RE-C133", "outcome": "completed", "body_sha256": "2a8ed812146df6153cd17025a42f53ff58935d895c81372aeedd6c2403a495a2"} -->
# Iteration1583 — RE-C133 r1 (arithmetic operator family; tag-15 bound)

Intended: bind the tag-15 store with the C128-named method (packaged anchors, native
binding, port join). The static case body was decisive, so no runtime observation was
needed.

Actual (exact disassembly + product change + measured effect):
- `FUN_1403A010` switches on `[node+0x3C]` with `cmp eax, 0x32` through the absolute
  table at `0x14090580`. The case targets:
  - 0x0E → `0x1403A33E` `faddp` — left + right
  - **0x0F → `0x1403A314` `fsubrp st(1)` (bytes `de e1`) — left − right**
  - 0x10 → `0x1403A2EA` `fmulp` — left * right
  - 0x11 → `0x1403A2A1` evaluates the right child first, compares it with 0.0
    (`0x14090560`) and returns `10000000000.0` (`0x14090550`) on a zero divisor,
    otherwise `fdiv` — left / right
- so tag 15 is arithmetic, not a comparison and not "the second child". That earlier
  reading came from a captured console log and is **withdrawn**; tags 6/8 are the
  comparisons (`fcompp`).
- the port now has `_arithmetic_value` for tags 14..17 used by the operand path and by
  a new `tag-50 (name, arithmetic)` store arm.
- effect: the tipograf leader `l1_2 (57,229)` answers page **5484** (5485, 5487) once
  the day count is supplied, and with the session inputs the placed corpus reaches
  **352 pages / 857 with zero refusals**. Without a seed it stays 348 with the four
  `no random stream source` refusals.
- one pinned expectation moved because the withdrawal was real: `l14.p238_volxv` used a
  `0.0 - 11.0` node, so the predicate is `-11 < slava` (14079 at or below -11, 14078
  above); the test records the withdrawal instead of silently re-pinning.
- verification: `TestArithmeticOperators` covers all four operators and the zero
  divisor; the obsolete `TestTag15StaysRefused` guard was deleted with its class; an
  over-broad deletion also cut the `call_operand_graph` helper (three tests broke) and
  was restored. Suite **763 OK**, floors 46/27.
<!-- /re-report -->

<!-- re-start {"iteration": 1584, "iteration_id": "Iteration1584", "cycle_id": "RE-C133", "started_utc": "2026-11-03T03:56:44.975084+00:00"} -->

<!-- re-report {"iteration": 1584, "iteration_id": "Iteration1584", "cycle_id": "RE-C133", "outcome": "completed", "body_sha256": "6e0e8bcc52cfd722243c76ab2611f0551d1edfa5b5e04e1b59fdadb1b80c9c3e"} -->
# Iteration1584 — RE-C133 r1 (viewer session-input forwarding)

Intended (the plan's ordered alternative): close the gap where the interactive
viewer forwards only a subset of the session inputs the corpus harness supplies.

Actual (product wiring + consumer test + CLI run):
- gap: both viewer entry points passed `person_parameters`, `item_counts`,
  `level_persons`, `dialog_enabled` and optionally `random_seed` — but not the Hero
  sheet, the item-move census, `day_night` or `days_from_beginning`. The concrete
  symptom is `l1.p618_svet_1zav`, which needs
  `RS_GetPersonParameterI('Hero','INTELLIGENCE')` and refused interactively with
  `person parameter 'INTELLIGENCE' is not a finite number` after the corpus solved it.
- fix: `dialogue_entry.configured_session_inputs` assembles everything one configured
  save can supply — the Hero sheet (INTELLIGENCE 9.0 for slot1), the 232-pair item
  census, the level person table, `dialog_enabled {2: 100.0}`, `day_night` and the
  caller's `days_from_beginning`/`random_seed`. The TALK key handler passes it, the
  reply handler passes it via `**session`, and `placed_view_at_player_pixels` accepts
  `session_inputs` while keeping its old defaults for callers that omit it.
- the same pixel path now yields page **2061** (reply 2063) for that person with the
  session inputs and keeps the named refusal without them.
- consumer check: `python replay/input_play.py --slice` still resolves the l93_4
  guardian (page 10082, replies [10086, 568]) and writes its placed frame, so the
  explicit-input consumers are unaffected.
- limit stated honestly: the Tk TALK key was not clicked; the test drives the exact
  function that handler calls, and the CLI slice consumer was run for real.
- verification: 8 placed-dialogue tests OK, full suite **764 OK** (was 763), floor 7 -> 8.
<!-- /re-report -->

<!-- re-start {"iteration": 1585, "iteration_id": "Iteration1585", "cycle_id": "RE-C133", "started_utc": "2026-11-03T04:24:15.837089+00:00"} -->

<!-- re-report {"iteration": 1585, "iteration_id": "Iteration1585", "cycle_id": "RE-C133", "outcome": "completed", "body_sha256": "53bcbcf19a8698f1f0921b1727b68266c86f01a770ff8c39577920313884427d"} -->
# Iteration1585 — RE-C133 r1 (operator surface census)

Intended: make the coverage claim for the new arithmetic family exact instead of
implied by a zero-refusal corpus count.

Actual (census + pin; no product change):
- over all packaged `.cs` members: tag 14 has **157 nodes in 83 members**, tag 15 has
  **344 in 118**, tags 16 and 17 have **one each**, and tags **13 and 18 have no
  packaged node at all** — so the implemented family covers every packaged operator
  and nothing is silently missing.
- reachability is a different fact and it is now recorded: the placed corpus evaluates
  tag 15 **23 times**, tags 16 and 17 **once each**, and tag 14 **never**. The sum arm
  is packaged widely but has no placed page that observes it, which is why it is
  covered by a synthetic test rather than by a placed acceptance.
- pinned in `TestArithmeticCensus` (node counts, member counts, absence of 13/18) so a
  repack or a member change becomes visible.
- verification: census test OK, full suite **765 OK** (was 764), floor 46 -> 47.
<!-- /re-report -->
