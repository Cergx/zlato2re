<!-- re-reports {"cycle_id":"RE-C135","revision":1,"review_baseline":1588,"N":3} -->

# Active autonomous RE iteration reports

C135 r1/G6/N3 (placed reply re-entry page joined without Tk focus), baseline 1588, review baseline 1588; counted 0/10, interval 0/3, next 1589/review by 1592, hard 10. r1 inputs of C134 archived BEFORE the genuine-cycle close: final r1 plan `reviews/archive/RE-C134/task-plan-r1.md`, all three reports `reviews/archive/RE-C134/iteration-reports-before-close.md`, disposition `reviews/archive/RE-C134/closure.json` (cycle_closed:true). Review: `reviews/review-RE-C134-r1.md` (close_completed, cycle closed). No REPORTS reset by reviewer beyond this next-cycle header; 1586 COMPLETED, 1587 COMPLETED, 1588 COMPLETED preserved verbatim in the archives with their body_sha256/started_utc markers.
C134 CLOSED COMPLETED finalr1 at 3/10, acceptance_met:true (1586 observed Tk TALK admission of the l93_4 guardian with the lazy phrase loader, suite 766 OK; 1587 observed Tk TALK admission of the named l1_3 row with the fitted-panel font-shrink re-wrap, suite 767 OK; 1588 reply/reentry function pin with the Tk digit/dismiss focus limit controlled, suite 768 OK; seven ceiling starts unused).
Review: reviews/review-RE-C134-r1.md.
Archives/closure/reporter inputs: reviews/archive/RE-C134/.
Recovery: `reviews/transitions/RE-C134-r1-to-RE-C135.pre-transition.json`.
Ready genuine-cycle receipt LAST: `reviews/transitions/RE-C134-r1-to-RE-C135.json`.
Default verifies authentic completed bridge/verify-transition, aligns sole STATE/NEXT at 1588 preserving 1586-1588/1411/history/lessons/all accounting, activates, then ONE verified existing @task C134 reporter with fresh parent-clock UTC/unique complete result/ack BEFORE 1589. No reviewer activation/dispatch.
C133 CLOSED COMPLETED finalr1 at 3/10 preserved; C132 CLOSED COMPLETED finalr1 at 3/10 preserved; C131 CLOSED PARTIAL finalr1 at 3/10 preserved; C130 CLOSED COMPLETED finalr1 at 3/10 preserved; C129 CLOSED COMPLETED finalr1 at 3/10 preserved; C128 CLOSED PARTIAL finalr1 at 2/10 preserved; C127 CLOSED PARTIAL finalr1 preserved; C126 CLOSED PARTIAL finalr1 preserved; C125 CLOSED PARTIAL finalr2 preserved; C124 CLOSED PARTIAL finalr5 preserved; C123 CLOSED PARTIAL finalr1 preserved; C122 CLOSED PARTIAL finalr1 preserved; C121 CLOSED COMPLETED finalr1 preserved; C120 CLOSED COMPLETED finalr1 preserved; C119 CLOSED PARTIAL finalr1 preserved; C118 CLOSED PARTIAL finalr2; C117 CLOSED PARTIAL finalr2; C116 CLOSED COMPLETED finalr1 preserved; C115 CLOSED PARTIAL finalr2 preserved; C114 CLOSED PARTIAL finalr2; C113 CLOSED PARTIAL finalr3; C112 CLOSED PARTIAL finalr3; C111 CLOSED PARTIAL finalr1 preserved; C110 CLOSED PARTIAL finalr2; C109/C108/C107/C106/C105 PARTIAL; C104 COMPLETED; C103 PARTIAL; C102 COMPLETED preserved.

<!-- re-start {"iteration": 1589, "iteration_id": "Iteration1589", "cycle_id": "RE-C135", "started_utc": "2026-11-03T06:42:41.615027+00:00"} -->

<!-- re-report {"iteration": 1589, "iteration_id": "Iteration1589", "cycle_id": "RE-C135", "outcome": "completed", "body_sha256": "15c2f4039c03f948ed4702244a560c2d9723d33d94b14de5f420184756ba8467"} -->
# Iteration1589 — RE-C135 r1 (reply re-entry joined without Tk focus)

Intended: join the reply half that 1588 left at function level, without depending on Tk
focus, and prove the re-entry page (or close) for `l1.p618_svet_1zav` reply 2063.

Actual (exact chain + real outcome + regression):
- the chain is what the viewer's digit handler runs: page 2061 with reply (2063,) →
  `choose_placed_reply` → `native_reentry_state` → the two variables the server writes on
  a reply, `LastPhrase` **2061.0** and `LastAnswer` **2063.0**.
- the re-entry evaluation returns **no phrase and no replies**: for this row the reply
  ends the conversation, so the viewer's `next_view is None` branch is the correct
  outcome rather than an empty page. That is now pinned instead of the earlier non-null
  assertion.
- the same page comes out of `placed_view_at_player_pixels` with `configured_session_inputs`,
  so the viewer's entry point and the function-level join agree.
- nothing in this path needs Tk focus, which is exactly the limitation 1588 recorded.
- verification: suite **768 OK**; `--slice` still prints the l93_4 guardian page 10082
  with replies [10086, 568] and writes its placed frame.
<!-- /re-report -->

<!-- re-start {"iteration": 1590, "iteration_id": "Iteration1590", "cycle_id": "RE-C135", "started_utc": "2026-11-03T07:09:36.614561+00:00"} -->

<!-- re-report {"iteration": 1590, "iteration_id": "Iteration1590", "cycle_id": "RE-C135", "outcome": "completed", "body_sha256": "2f1bafe5241ba60839219517ed5651549baa107a98955a5f6d997989d69f20c7"} -->
# Iteration1590 — RE-C135 r1 (reply re-entry over the corpus; diagnostics fixed)

Intended: move the reply half from one row to the whole placed corpus.

Actual (measurement + two real fixes + pins):
- measured: 607 reply re-entries over the 352 placed pages. Before the fixes they split
  into 260 further pages, 309 closes, **37 refusals**, 1 no-page.
- the 37 refusals were mostly a port defect of *reporting*, not of semantics: the generic
  tag-50 arm parsed arguments before deciding whether it models the command, so
  `RS_SetPersonParameterI` (three arguments) reported `command has too many arguments`,
  and an unmodelled no-argument command reported `command has no supported argument`.
  Both hid which command was actually unsupported. `HANDLED_COMMANDS` now refuses an
  unmodelled command by name before any argument parsing.
- `RS_PassToTradePanel` 0x0700000D takes no arguments and only opens the trade window, so
  it is modelled as a recorded effect (`{'command_id':…, 'effect':'trade-panel'}`) with no
  invented trade state. That alone moved 21 re-entries.
- after: **261 further pages, 328 closes, 17 refusals, 1 no-page**. The residual is named:
  `RS_SetPersonParameterI` ×3, `RS_SetTribesRelation` ×3, ten writes to variables the save
  does not carry, and non-numeric item counts.
- pins: the synthetic diagnostics pair and the corpus split (261/328/17/1) so a change of
  coverage cannot pass silently.
- verification: suite **771 OK** (was 768), floors 49/28.
<!-- /re-report -->

<!-- re-start {"iteration": 1591, "iteration_id": "Iteration1591", "cycle_id": "RE-C135", "started_utc": "2026-11-03T07:38:52.476612+00:00"} -->

<!-- re-report {"iteration": 1591, "iteration_id": "Iteration1591", "cycle_id": "RE-C135", "outcome": "completed", "body_sha256": "f09e19142950e6f3811622c5d9d9d644c9ba804c8aac8b6ac8645f908dd116f8"} -->
# Iteration1591 — RE-C135 r1 (script-created variables)

Intended: close the ten reply re-entries that refused with `unsupported state write`.

Actual (packaged evidence + product rule + pins):
- measured: the five names are written **and read inside their own graphs** —
  `L10_ruler_povtor` 2 writes / 2 reads in `l10_ruler`, `L10_smith_povtor` 2/2 in
  `l10_1_smith`, `L11_ruler_povtor` 2/2 in `l11_ruler`, `uznik1` 4/4 in `uznik`,
  `L06_P16_Witch_povtor1` 2/2 in `l0.p473_izergil`. None of them is in slot1's 945
  variables, exact or case-insensitive.
- so the first visit must create the value: the second visit reads the flag the first
  visit wrote. Refusing the write made those dialogues unreachable rather than unknown.
- rule (`_check_write_name`): existing names are written as before, any other
  syntactically valid identifier is created, and a name that is not an identifier still
  refuses with the same message.
- effect: reply re-entries 261/328/**17**/1 -> **263 further pages / 334 closes /
  9 refusals / 1 no-page**; the placed corpus itself stays 352 pages with zero refusals.
- residual named: `RS_SetPersonParameterI` ×3, `RS_SetTribesRelation` ×3, `RS_AddTime` ×1,
  non-numeric item counts ×2.
- verification: one new test class (creation visible to a later read; non-identifier still
  refuses), corpus pin updated with the reason, suite **773 OK** (was 771), floors 49/51.
<!-- /re-report -->
