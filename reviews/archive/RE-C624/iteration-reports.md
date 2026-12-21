<!-- re-reports {"cycle_id":"RE-C624","revision":2,"review_baseline":2835,"N":6} -->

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

<!-- re-report {"iteration": 2835, "iteration_id": "Iteration2835", "cycle_id": "RE-C624", "outcome": "completed", "body_sha256": "9dd58ab1652bba2cdb5db943cc1341793e402f33b888574ac716230586c595cd"} -->
## Iteration2835 (RE-C624 r1/G2): AP-max reproduction and the full native/port table

- Port: AP max 28/30/34 with overload terms 8/6/4; capacity_max 40.0/42.0/44.0;
  weight 48.2; zeroing _encumbrance gives 36/36/38 (audit re-run, exact).
- Native retained sheets (d7-sheetA, clean-d8/d9-sheetA): AP 32/36, 34/36,
  38/38; capacity 44.0/46.2/48.4.
- The port's capacity WITH the actor-flag x1.1 branch equals the native
  capacity 3 of 3; the no-flag value matches none. (482 - native cap)//10 =
  4/2/0 = exactly max - current.
- LIFE, ENERGY, AC, weight and effective stats match at all three level-20 loads.
- Level-4 control (re-2801 crafted vs sheet.png): recorded separate
  discrepancies - LIFE 39/45, ENERGY 34/44, AP 32/27, capacity 35.6/36.4,
  AC 12/13 - the known C619 worn-effect divergence, not a new rule.
- Pre-registered next experiment: native runtime actor AP vs the sheet at the
  same load (penalty_on_pool / no_penalty / port_placement predictions).
- Native values here come from retained captures, not a load of this pass.
- evidence/rl5-c624-ap-max-reproduction-20261221.json; runs/re-2835/table.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2836, "iteration_id": "Iteration2836", "cycle_id": "RE-C624", "started_utc": "2026-12-21T09:06:57.473724+00:00"} -->

<!-- re-report {"iteration": 2836, "iteration_id": "Iteration2836", "cycle_id": "RE-C624", "outcome": "completed", "body_sha256": "70df19a8eac1a93a278320c7643d0d582a552237a641beac726148dc02daa1b2"} -->
## Iteration2836 (RE-C624 r2/G2): refused walk followed with no second Go

- The refused-click test now runs at both sizes (1440x1040, 1280x720) and, after
  the refusals, issues NO second Go: it journals every update (motion identity,
  index, after_id, state, pending-callback count) until page 5224 opens.
- Asserted: same motion object throughout; strictly increasing indexes; firing
  advances equal the chunk; final index = step count; each after id in one
  contiguous run only (never re-registered); pending <= 1; the motion's event
  log = step events 1..N once each with no failure event; earned core fields
  equal at farewell and page open.
- Honest corrections while building: chunked steps (not +1), the full-range
  index list, and legitimate non-step events (source, actor_opened).
- Full file green: 7 tests OK. No port code change (no defect reproduced).
- evidence/rl5-c624-refused-walk-exactly-once-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2837, "iteration_id": "Iteration2837", "cycle_id": "RE-C624", "started_utc": "2026-12-21T09:17:05.801770+00:00"} -->

<!-- re-report {"iteration": 2837, "iteration_id": "Iteration2837", "cycle_id": "RE-C624", "outcome": "completed", "body_sha256": "c137cd2a1824f75383d9245bf348f0731e9bf2e60ff6f30419aeacb580e269f7"} -->
## Iteration2837 (RE-C624 r2/G3): AP-max research to a fix and a boundary

- Native loads of crafted-dword7/8/9 (read-only actor chain): positive controls
  hold - LIFE 63/67/71, ENERGY 47/50/50 match the sheets - but +0x1504 reads 38
  in all three and is stable over 60 s. The pre-registered predictions are NOT
  confirmed; that field cannot discriminate the sheet AP in the load context.
- Four native sheets joined: max - current = the overload term (per-load
  capacity: x1.1 at level 20, no-flag at level 4), and the shown max equals the
  port's unpenalized value at the three level-20 points; the level-4 max
  difference is the known worn-effect divergence.
- Port fix: action_points_max is now unpenalized; the term moved to a new
  action_points pool. The capacity x1.1 branch is unchanged (condition unbound).
- Level-4 control discrepancies recorded: LIFE 39/45, ENERGY 34/44, AP 32/27,
  capacity 35.6/36.4, AC 12/13 - not parity.
- Checks: test_hero_card 17 OK; the adjacent viewer sheet-summary test OK.
- evidence/rl5-c624-ap-pool-split-20261221.json.
<!-- /re-report -->
