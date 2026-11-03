<!-- re-reports {"cycle_id":"RE-C134","revision":1,"review_baseline":1585,"N":3} -->

# Active autonomous RE iteration reports

C134 r1/G6/N3 (observed Tk TALK-key admission of the session-input join), baseline 1585, review baseline 1585; counted 0/10, interval 0/3, next 1586/review by 1589, hard 10. r1 inputs of C133 archived BEFORE the genuine-cycle close: final r1 plan `reviews/archive/RE-C133/task-plan-r1.md`, all three reports `reviews/archive/RE-C133/iteration-reports-before-close.md`, disposition `reviews/archive/RE-C133/closure.json` (cycle_closed:true). Review: `reviews/review-RE-C133-r1.md` (close_completed, cycle closed). No REPORTS reset by reviewer beyond this next-cycle header; 1583 COMPLETED, 1584 COMPLETED, 1585 COMPLETED preserved verbatim in the archives with their body_sha256/started_utc markers.
C133 CLOSED COMPLETED finalr1 at 3/10, acceptance_met:true (1583 arithmetic family plus tag-15 store join with tipograf 5484 and corpus 352/857 zero refusals, suite 763 OK; 1584 viewer session forwarding with svet_1zav 2061/2063 and slice 10082 intact, suite 764 OK; 1585 operator surface census with 13/18 absent and 14x0 placed reachability, suite 765 OK; seven ceiling starts unused).
Review: reviews/review-RE-C133-r1.md.
Archives/closure/reporter inputs: reviews/archive/RE-C133/.
Recovery: `reviews/transitions/RE-C133-r1-to-RE-C134.pre-transition.json`.
Ready genuine-cycle receipt LAST: `reviews/transitions/RE-C133-r1-to-RE-C134.json`.
Default verifies authentic completed bridge/verify-transition, aligns sole STATE/NEXT at 1585 preserving 1583-1585/1411/history/lessons/all accounting, activates, then ONE verified existing @task C133 reporter with fresh parent-clock UTC/unique complete result/ack BEFORE 1586. No reviewer activation/dispatch.
C132 CLOSED COMPLETED finalr1 at 3/10 preserved; C131 CLOSED PARTIAL finalr1 at 3/10 preserved; C130 CLOSED COMPLETED finalr1 at 3/10 preserved; C129 CLOSED COMPLETED finalr1 at 3/10 preserved; C128 CLOSED PARTIAL finalr1 at 2/10 preserved; C127 CLOSED PARTIAL finalr1 preserved; C126 CLOSED PARTIAL finalr1 preserved; C125 CLOSED PARTIAL finalr2 preserved; C124 CLOSED PARTIAL finalr5 preserved; C123 CLOSED PARTIAL finalr1 preserved; C122 CLOSED PARTIAL finalr1 preserved; C121 CLOSED COMPLETED finalr1 preserved; C120 CLOSED COMPLETED finalr1 preserved; C119 CLOSED PARTIAL finalr1 preserved; C118 CLOSED PARTIAL finalr2; C117 CLOSED PARTIAL finalr2; C116 CLOSED COMPLETED finalr1 preserved; C115 CLOSED PARTIAL finalr2 preserved; C114 CLOSED PARTIAL finalr2; C113 CLOSED PARTIAL finalr3; C112 CLOSED PARTIAL finalr3; C111 CLOSED PARTIAL finalr1 preserved; C110 CLOSED PARTIAL finalr2; C109/C108/C107/C106/C105 PARTIAL; C104 COMPLETED; C103 PARTIAL; C102 COMPLETED preserved.

<!-- re-start {"iteration": 1586, "iteration_id": "Iteration1586", "cycle_id": "RE-C134", "started_utc": "2026-11-03T05:02:33.335785+00:00"} -->

<!-- re-report {"iteration": 1586, "iteration_id": "Iteration1586", "cycle_id": "RE-C134", "outcome": "completed", "body_sha256": "0d487aa616ded763a6022ff21900bca8e8d186fa121cac8d33fa2e8af9940ff2"} -->
# Iteration1586 — RE-C134 r1 (observed Tk placed-dialogue admission)

Intended: admit the placed-dialogue key through the just-landed session-input wiring in
the REAL viewer window, with capture proof and cleanup — or state the anchor-scoped
reason it cannot be observed that way.

Actual (real Tk run + a real defect fixed + a stated boundary):
- driver `runs/iteration1586-c134/tk_talk_admission.py` builds the viewer through
  `input_play.play` with `port_only_seed` placed beside cell (131,115) of l93_4, records
  the status label, sends a real Tk `<Key>` event for `p` to the focused widget, records
  the label again and captures the window.
- first attempt exposed a genuine defect: `AttributeError: 'NoneType' object has no
  attribute 'read'` in `phrase_texts`, because `main` builds the sdb pak only for the
  non-l93_4 branch while the placed overlay needs it. That is exactly the kind of break
  a function-level test cannot see.
- fixed by extracting `input_play.dialogue_phrase_texts(sdb_pak=None)`, which opens the
  configured `sdb.pak` lazily and returns both the pak and the keyed table; a test pins
  it (None -> opened pak, explicit pak -> used as given).
- observed admission after the fix: the status line becomes
  `PORT_ONLY placed dialogue: Слуга Чернобога (L93_2.P292_Chernobogs_Guardian2),
  page 10082, 2 replies.` The two captures (550x663) differ by **93,647 pixels** inside
  bbox (71,132)-(479,478) — the panel and its text. The window was destroyed and no
  viewer process remains.
- `--slice` regression: still page 10082 with replies [10086, 568] and its placed frame.
- boundary, stated plainly: the row the plan names for the session-input join,
  `l1.p618_svet_1zav`, cannot be admitted through this key — `p` exists only in
  PORT_ONLY mode, which the viewer enables only for the l93_4 seed bootstrap, while
  l1_3 runs the Kotar path. The three l93_4 persons also answer the same page with and
  without the new inputs (10082, 10082, 12841), so l93_4 cannot demonstrate a page that
  the session inputs change; that join is exercised through the reply handler and the
  1584 test instead.
- verification: suite **766 OK** (was 765), floor 8 -> 9.
<!-- /re-report -->

<!-- re-start {"iteration": 1587, "iteration_id": "Iteration1587", "cycle_id": "RE-C134", "started_utc": "2026-11-03T05:33:43.124261+00:00"} -->

<!-- re-report {"iteration": 1587, "iteration_id": "Iteration1587", "cycle_id": "RE-C134", "outcome": "completed", "body_sha256": "64ab2104e55cab439d3fa4a64287432b9268560d12df86fd505fbd5c9c3767c3"} -->
# Iteration1587 — RE-C134 r1 (l1_3 placed page admitted in the real viewer)

Intended: the row the cycle named, `l1.p618_svet_1zav`, could not be admitted through the
placed key in 1586 because that key only exists in PORT_ONLY mode, which the viewer
enabled only for l93_4. This iteration ran the real viewer on l1_3 in PORT_ONLY mode.

Actual (observed admission + two drawing defects fixed + test):
- driver `runs/iteration1587-c134/tk_talk_l13.py`: real viewer on l1_3, `port_only_seed`
  placed so the player stands beside cell (276,114), a real Tk `<Key>` event for `p`,
  label capture before/after and a window grab.
- observed: `PORT_ONLY placed dialogue: Заведующий складом (L1.P618_Svet_1Zav),
  page 2061, 1 replies.` — the session-input join (Hero sheet) reaching the real window;
  the captures (1920x1009) differ by **21,195 pixels** in bbox (660,78)-(1243,220).
- first defect: drawing raised `fitted dialogue content exceeds displayed frame: 206px
  required, 109px available` — the l1_3 fitted frame is 109px tall. A blunt clamp then
  tripped the layout's own `fitted dialogue layout clipped wrapped text` assertion, so the
  panel may not clip.
- fix: `overlay_dialogue` tries the UI font downwards (18 → 10), re-wrapping with each
  candidate until every line fits; it still refuses when even the smallest font cannot
  fit. Follow-up: the drawing loop advanced a fixed 24px while the fit measured
  `line_height`, so a fitted layout could still fail its own assertion — both now use the
  same value.
- test: 600x109 frame draws the whole panel (>500 changed pixels); a 600x10 frame still
  refuses.
- verification: suite **767 OK** (was 766), floor 9 → 10; `--slice` unchanged; no viewer
  process left behind.
<!-- /re-report -->

<!-- re-start {"iteration": 1588, "iteration_id": "Iteration1588", "cycle_id": "RE-C134", "started_utc": "2026-11-03T06:01:52.789497+00:00"} -->

<!-- re-report {"iteration": 1588, "iteration_id": "Iteration1588", "cycle_id": "RE-C134", "outcome": "completed", "body_sha256": "d17dad1cd1254582ae4d045a017fbe7b7a032f393463fbe1387d7009718212c3"} -->
# Iteration1588 — RE-C134 r1 (reply/reentry with the session inputs; Tk reply step not observed)

Intended: extend the observed admission to the reply and dismissal steps of the placed
dialogue key.

Actual:
- the reply half is now pinned at the function level, which is what the digit handler
  runs: `configured_session_inputs('RL_5')` through `placed_view_at_player_pixels` gives
  page **2061** with reply **2063**, and `choose_placed_reply` accepts that key
  (`test_the_reply_path_reenters_with_the_session_inputs`).
- the Tk reply step was NOT observed, and that is stated plainly. A second driver
  (`runs/iteration1588-c134/tk_reply_l13.py`) sends `p`, then `1`, then `Escape`, but the
  page no longer opens at all; the unchanged 1587 driver now fails the same way, and the
  scheduled probes report no key delivery. A five-line isolated Tk program on the same
  host DOES deliver `<Key>` through both `event_generate` and
  `tk.call('event','generate',…)`, so the mechanism works and the failure is specific to
  the viewer window's focus/visibility in a non-foreground process.
- conclusion: the 1587 admission remains the cycle's observed evidence; the reply and
  dismissal steps are function-level only, and no window-level claim is made for them.
- verification: suite **768 OK** (was 767), floor 10 -> 11; no viewer process left behind.
<!-- /re-report -->
