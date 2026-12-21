<!-- re-reports {"cycle_id":"RE-C638","revision":2,"review_baseline":2903,"N":4} -->

# Active autonomous RE iteration reports

<!-- re-start {"iteration": 2897, "iteration_id": "Iteration2897", "cycle_id": "RE-C638", "started_utc": "2026-12-21T15:05:18.368687+00:00"} -->

<!-- re-report {"iteration": 2897, "iteration_id": "Iteration2897", "cycle_id": "RE-C638", "outcome": "partial", "body_sha256": "25f81805f52a68876a6bd9062c9acc7ca1a8e91325b918885f4c48453a19589a"} -->
In-band click PROVES the picker route: clicking the row at (175,230) inside the text band, then the load button, produced real frame changes (index 3: 2533 colors/ratio 1.0 - load started; 4-5: 2793/2804), unlike the x=768 attempts (byte-identical). The observer still logged zero PUMP hits because the I steps landed during the loading screen (settle 6 s) - the sheet was never open at attach. A second attempt with I,I,I and settle 10 s failed to reach GAME_WINDOW_READY (launch hiccup, recorded). Limits: zero hits without control = inconclusive; v0/v40 uncaptured; 30->20 drop unexplained. No port change. evidence/rl5-c638-inband-click-proves-route-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2898, "iteration_id": "Iteration2898", "cycle_id": "RE-C638", "started_utc": "2026-12-21T15:09:51.297235+00:00"} -->

<!-- re-report {"iteration": 2898, "iteration_id": "Iteration2898", "cycle_id": "RE-C638", "outcome": "partial", "body_sha256": "f3c93209a041fdb569a85973fb54d23f29fb50fa8f96c95cf7ccd53c74e864cc"} -->
Launch blocked by foreground ownership: the launcher's next attempts fail before GAME_WINDOW_READY with "RuntimeError: could not focus GX-Class HWND 13960666; foreground is HWND 131822" - the game window exists but cannot be focused while another window owns the foreground (the 2897 first attempt had launched fine). A process check after the run shows no game/DXWnd process left (the finally cleaned up). Per AGENTS.md the recovery is to request focus for the verified disposable game window and retry at short intervals; no input was delivered, so nothing is replayed. Limits: the sheet-timing fix (I after loading) is still untried; v0/v40 uncaptured; 30->20 drop unexplained. No port change. evidence/rl5-c638-launch-focus-blocked-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2899, "iteration_id": "Iteration2899", "cycle_id": "RE-C638", "started_utc": "2026-12-21T15:11:59.149763+00:00"} -->

<!-- re-report {"iteration": 2899, "iteration_id": "Iteration2899", "cycle_id": "RE-C638", "outcome": "partial", "body_sha256": "f628512731c236bda381270756e1c599d8e08cf62989620abc8ad8a0ac9a1586"} -->
Launch retry succeeded but the capture did not run: runs/20261221T151159.507154Z-input-21e190b9 executed all seven steps (row click 2018, load 2533/1.0, three I presses with changes 2790/2781/2786/2772 - the game loaded and I was pressed after loading), but live_capture.py raised "TypeError: can only concatenate str (not NoneType) to str" after the launch, so the observer never executed and capture.out stayed stale from 2897 (pid 8648). Orchestration bug, not a game result. Fix plan: launcher stdout to a log FILE (no drain thread, no pipe-blocking), poll the file for GAME_WINDOW_READY, run the capture synchronously. Limits: v0/v40 not read; 30->20 drop unexplained. No port change. evidence/rl5-c638-orchestration-typeerror-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2900, "iteration_id": "Iteration2900", "cycle_id": "RE-C638", "started_utc": "2026-12-21T15:16:34.842641+00:00"} -->

<!-- re-report {"iteration": 2900, "iteration_id": "Iteration2900", "cycle_id": "RE-C638", "outcome": "partial", "body_sha256": "c82b0084fdff25290bcb43969bc96e793cbe54939172a8c15b96f71c538f7c58"} -->
Orchestration v2 ran and self-cleaned but detected no GAME_WINDOW_READY within 90 s: with the launcher stdout redirected to a FILE, Python buffers it, so the readiness line may not reach the log while the process runs - the fix needs an unbuffered launcher (-u). Whether the launch itself also failed is not separated. No capture; no PUMP lines. Limits: v0/v40 not read; 30->20 drop unexplained. No port change. evidence/rl5-c638-orchestration-buffering-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2901, "iteration_id": "Iteration2901", "cycle_id": "RE-C638", "started_utc": "2026-12-21T15:19:08.847947+00:00"} -->

<!-- re-report {"iteration": 2901, "iteration_id": "Iteration2901", "cycle_id": "RE-C638", "outcome": "partial", "body_sha256": "1a643e855e8d2be6982810188c28f2dc3661ed4cbdcdb896d962c161d2a0b02c"} -->
Orchestration v3 with -u: the launcher runs (log shows steps 1 and 2) but NO GAME_WINDOW_READY line reaches the redirected log (grep finds none), so the pid cannot be taken from stdout in this path; the 90 s poll deadline expired and the finally killed the tree. Alternatives: read the pid from the run manifest or the game process list. Limits: no capture; v0/v40 not read; event-print conditions unexamined (context budget); 30->20 drop unexplained. No port change. evidence/rl5-c638-readiness-line-absent-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2902, "iteration_id": "Iteration2902", "cycle_id": "RE-C638", "started_utc": "2026-12-21T15:22:03.831387+00:00"} -->

<!-- re-report {"iteration": 2902, "iteration_id": "Iteration2902", "cycle_id": "RE-C638", "outcome": "partial", "body_sha256": "c6825d5a7969382468021a88a0bc199fa22c795faf36edf829d0af7029eb9682"} -->
Observer attached to the right pid (18208 from the process list) but the point never fired: the hit log holds 53 ARM, 27 MASKWATCH_DEFERRED, DETACHED, END and PUMP_BOUNDED_END - ZERO PUMP hits, no MASKWATCH_BOUND - so the modifier-manager path did not execute: the sheet was not open despite three I presses after loading (likely still loading or an intro/dialogue consumed the input). The orchestration now reaches the observer correctly. Limits: zero hits without a control - inconclusive as to why; v0/v40 not read; 30->20 drop unexplained. No port change. evidence/rl5-c638-observer-attached-no-pump-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2904, "iteration_id": "Iteration2904", "cycle_id": "RE-C638", "started_utc": "2026-12-21T15:32:44.893631+00:00"} -->

<!-- re-report {"iteration": 2904, "iteration_id": "Iteration2904", "cycle_id": "RE-C638", "outcome": "partial", "body_sha256": "2dcb1018f549b2bfd543b53811f7cef1fabfd87d5537e81cb65e9227f1652f5c"} -->
Slot-0x10 decompile: FUN_14050dd0 (owner vtable 0x140928c0 slot 0x10, body [14050dd0, 14050f9a]) does NOT touch the inline container fields +0x40/+0x44/+0x48/+0x4c at all - the dispatch FUN_14007e20 makes with this+0x40 is not the container's method (consistent with [this+0x40] holding a string pointer). The appender that fills base/count/table stays unbound; no named candidate from this leg. Limits: L4 divergence shown but unbound; 30->20 drop unexplained. No port change. evidence/rl5-c638-slot10-no-container-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2905, "iteration_id": "Iteration2905", "cycle_id": "RE-C638", "started_utc": "2026-12-21T15:34:04.314343+00:00"} -->

<!-- re-report {"iteration": 2905, "iteration_id": "Iteration2905", "cycle_id": "RE-C638", "outcome": "partial", "body_sha256": "946ab7f23cf7e371df3d37081806c39fc1bdcd757a119d6cf171fc9381d0f56f"} -->
Owner-vtable census: none of the first 40 dwords of 0x140928c0 is one of the 35 triple-field container writers (the table ends in non-code data before 0x9c, last value 0x2e304c5f) - the container filler is not a virtual method of the owner. With the C622 writer-watch completed-negative (no write while the sheet was open), the filler must run at LOAD time: the next session must arm the writer-watch BEFORE the save loads. Limits: no named appender yet; L4 divergence unbound; 30->20 drop unexplained. No port change. evidence/rl5-c638-owner-vtable-census-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2906, "iteration_id": "Iteration2906", "cycle_id": "RE-C638", "started_utc": "2026-12-21T15:35:18.901355+00:00"} -->

<!-- re-report {"iteration": 2906, "iteration_id": "Iteration2906", "cycle_id": "RE-C638", "outcome": "partial", "body_sha256": "517d1a43c36e4b27ca7daa92776ccf35c9984a48425ac68d53b9018d9574244c"} -->
Boundary: the plan's conditional legs are exhausted without binding the appender - the slot-0x10 decompile named no rival (FUN_14050dd0 never touches the container), the owner vtable holds no container writer, and the filler is a load-time direct writer catchable only by a writer-watch armed BEFORE a load, while the observer arms at the first PUMP hit (after the sheet opens) - a new session design beyond the named legs (e.g. F9 reload with the sheet open and the watch armed). The gate PARKS per the r2 review rule; reopen only on a writer named by other runtime evidence or a firing population writer-watch. Limits: no appender named; L4 divergence unbound; 30->20 drop unexplained. No port change. evidence/rl5-c638-boundary-park-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2907, "iteration_id": "Iteration2907", "cycle_id": "RE-C638", "started_utc": "2026-12-21T15:36:28.264627+00:00"} -->

<!-- re-report {"iteration": 2907, "iteration_id": "Iteration2907", "cycle_id": "RE-C638", "outcome": "partial", "body_sha256": "8a4fae032aa0b384b84fedbcb9b1e1f1b9d06a26d2312a7412221be248bda674"} -->
Runtime discriminator from the captured L4 list (count 20): row 15:50 (ref 76) IS present in the container at level 4 yet the native sheet excludes its effect - for ref 76 the exclusion is applied DOWNSTREAM of population (predicate/consumer), refuting the population rival that C622's L19 297-absence had suggested for a different ref. Limits: one save, one list; the predicate not located; the 30->20 drop unexplained (count 20 at both L4 and L19 with different compositions). No port change. evidence/rl5-c638-ref76-row-present-20261221.json.
<!-- /re-report -->
