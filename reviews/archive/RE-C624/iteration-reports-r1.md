<!-- re-reports {"cycle_id":"RE-C624","revision":1,"review_baseline":2831,"N":4} -->

# Active autonomous RE iteration reports

<!-- re-start {"iteration": 2832, "iteration_id": "Iteration2832", "cycle_id": "RE-C624", "started_utc": "2026-12-21T08:05:19.952347+00:00"} -->

<!-- re-report {"iteration": 2832, "iteration_id": "Iteration2832", "cycle_id": "RE-C624", "outcome": "completed", "body_sha256": "87eabe45d5d492a71d52c21b96930a8a9f42e57183d7b019e0eb0cfcc70d2e41"} -->
## Iteration2832 (RE-C624 r1/G2): Diary continuity across travel

- test_refused_click_preserves_the_scheduled_walk extended: Diary sampled before
  travel, mid-walk (after the refused click), at arrival, at the priest page and
  after close.
- Measured shape: before is EMPTY; from mid on exactly one root (482) and one row
  ("Дорога в Марвию", date_text 11.05.1124), equal at mid/arrival/open/close.
- Page 5224 is asserted closed after invoking 568 (phrase key != 5224).
- The first assertion shape (rows shared before vs arrival) failed honestly
  because before is empty; corrected to the measured shape - not weakened: the
  empty pre-walk diary and the equality from mid on are both required.
- Full file green: 7 tests OK.
- Not yet extended: the left-click Go-no-invocation independent counter and the
  exactly-once step-run assertions.
- evidence/rl5-c624-diary-continuity-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2833, "iteration_id": "Iteration2833", "cycle_id": "RE-C624", "started_utc": "2026-12-21T08:09:03.542727+00:00"} -->

<!-- re-report {"iteration": 2833, "iteration_id": "Iteration2833", "cycle_id": "RE-C624", "outcome": "completed", "body_sha256": "5281587d5a900f08bf59ea5c6b2636928ccf5bc40cffd8cecc66efc07fa3032c"} -->
## Iteration2833 (RE-C624 r1/G2): the left-click Go counter

- test_direct_left_click_route: the Go button's own Tcl command is wrapped with
  a counter before the left click; zero invocations are recorded through the
  whole walk - Go-no-invocation is proven independently, not as a constant.
- The priest page is asserted closed (session.view None, phrase key != 5224) and
  the diary rows equal at arrival, page open and close.
- Full file green: 7 tests OK.
- Not yet exercised: both supported window sizes for these assertions.
- evidence/rl5-c624-left-click-counter-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2834, "iteration_id": "Iteration2834", "cycle_id": "RE-C624", "started_utc": "2026-12-21T08:47:31.450372+00:00"} -->

<!-- re-report {"iteration": 2834, "iteration_id": "Iteration2834", "cycle_id": "RE-C624", "outcome": "completed", "body_sha256": "3895a88bf23795fac832e53ab122e5d8a24b8a593b3cd1a19f60ceac6b47de2d"} -->
## Iteration2834 (RE-C624 r1/G2): the Go counter proof defect fixed

- Audit defect reproduced: with root.after_idle(go_calls.append, 1) after the
  click, the old shape (snapshot before _wait_page) still passed - red control.
- Fixed: the wrapper is the named counted_go; go_calls_late, go_widget_same_late
  and go_command_preserved are read only after arrival, page open and close.
- Sensitivity: the same mutation fails the fixed shape at BOTH sizes ([1] != []).
- Final (mutation removed): both sizes record go_calls_late [], widget same True,
  wrapper preserved True, page_after_close None; full file 7 tests OK.
- Honest correction: cget('command') returns the registered Tcl name, not the
  callable; the wrapper check compares registered names.
- HiddenJourney geometry is parameterized; default is the supported 1440x1040
  (was 1280x1040, neither supported size).
- evidence/rl5-c624-go-counter-late-read-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2835, "iteration_id": "Iteration2835", "cycle_id": "RE-C624", "started_utc": "2026-12-21T08:55:57.578605+00:00"} -->
