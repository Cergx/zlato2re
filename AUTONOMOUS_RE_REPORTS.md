<!-- re-reports {"cycle_id":"RE-C371","revision":4,"review_baseline":2312,"N":2} -->

# Active autonomous RE iteration reports

RE-C371 r4/G5/N2 — Final playable native-fixture L1_3 consumer interval.
Cycle baseline 2304; starts/reports 2305–2312 preserved (8/10); next 2313; review/close by 2314.
Superseded C371 r3 plan/reports: `reviews/archive/RE-C371/task-plan-r3.md` and `reviews/archive/RE-C371/iteration-reports-r3.md`; no reset and no reporter.
Superseded C371 r2 plan/reports: `reviews/archive/RE-C371/task-plan-r2.md` and `reviews/archive/RE-C371/iteration-reports-r2.md`; no reset and no reporter.
Superseded C371 r1 plan/reports: `reviews/archive/RE-C371/`; no reset and no reporter.
Closed C370 reports: `reviews/archive/RE-C370/iteration-reports.md`.

<!-- re-start {"iteration": 2305, "iteration_id": "Iteration2305", "cycle_id": "RE-C371", "started_utc": "2026-11-28T01:14:39.786003+00:00"} -->

<!-- re-report {"iteration": 2305, "iteration_id": "Iteration2305", "cycle_id": "RE-C371", "outcome": "partial", "body_sha256": "0b9bee09b9e374025454a821d3c25e1026889f82d0943081afd3032db194bbbb"} -->
RE-C371 r1 reconciled the existing native-save provenance baseline: disposable slot0 SHA 6c838fdb…d3438 unchanged, pinned post-close fixtures 297f9fd8…d784 and 6254d1d5…a6b accepted with weekday-zero headers. tests.test_save_capture_source: 6 tests OK in 0.423s. No native process launched or input sent; earned L1_3 Save/Load still requires a fresh desktop gate. PORT_ONLY.
<!-- /re-report -->

<!-- re-start {"iteration": 2306, "iteration_id": "Iteration2306", "cycle_id": "RE-C371", "started_utc": "2026-11-28T01:17:09.176183+00:00"} -->

<!-- re-report {"iteration": 2306, "iteration_id": "Iteration2306", "cycle_id": "RE-C371", "outcome": "partial", "body_sha256": "2d6b8b2579b3cfbc59cce3b5d8b6895449ec5aeea1976c6726a0d7956681a210"} -->
RE-C371 r2 measured the desktop gates. The operator-away idle gate passed at 1050.56s, but the foreground window is 'Orca' (hwnd 1115264, pid 9880), not a disposable GoldenLand target; input failed closed. No native process launched, no input sent, no capture taken. PORT_ONLY; native L1_3 Save/Load remains unearned.
<!-- /re-report -->

<!-- re-start {"iteration": 2307, "iteration_id": "Iteration2307", "cycle_id": "RE-C371", "started_utc": "2026-11-28T01:21:57.720394+00:00"} -->

<!-- re-report {"iteration": 2307, "iteration_id": "Iteration2307", "cycle_id": "RE-C371", "outcome": "partial", "body_sha256": "6350b7f917f679fec9b3c0d4cf080d2ccf7dfb845d277630e46543e29080ba01"} -->
RE-C371 r3 decoded the pinned 2005 post-close fixture through the existing save_reader: header 2026-11-15 02:05:25, area L1_3, hero life 21, wallet 812x1000 and 1019x1, 878 named vars. These are reader-proven fields from a pinned fixture, not an earned round trip; no ordinary-consumer integration. PORT_ONLY.
<!-- /re-report -->

<!-- re-start {"iteration": 2308, "iteration_id": "Iteration2308", "cycle_id": "RE-C371", "started_utc": "2026-11-28T01:24:57.973330+00:00"} -->

<!-- re-report {"iteration": 2308, "iteration_id": "Iteration2308", "cycle_id": "RE-C371", "outcome": "partial", "body_sha256": "cdac0fefb857180163b68a628496ceb5126aac21a0f0ea10c7f541dc759dc13c"} -->
RE-C371 r1 closes its N interval. Native provenance and a pinned fixture's declared field subset are decoded; the operator-away idle gate passed but the foreground was Orca, so no native input or Save/Load run occurred. No port integration, native parity or graphical proof. PORT_ONLY; review at N.
<!-- /re-report -->

<!-- re-start {"iteration": 2309, "iteration_id": "Iteration2309", "cycle_id": "RE-C371", "started_utc": "2026-11-28T01:40:22.059008+00:00"} -->

<!-- re-report {"iteration": 2309, "iteration_id": "Iteration2309", "cycle_id": "RE-C371", "outcome": "partial", "body_sha256": "7b24142d6d4c6f51dc0b2259104f659a949ab5368648d46f4935836da016dd96"} -->
RE-C371 r2 added an explicit --native-save validation-only path to the ordinary L1_3 terminal. It validates BT_SCRN, L1_3 area, three declared graph variables, post-close repeat phase and saved wallet from the pinned 2005 fixture, prints named omissions, and publishes no session. CLI proof and 55 affected tests OK in 52.736s.

Playable native startup and an earned native round trip remain unmet. PORT_ONLY.
<!-- /re-report -->

<!-- re-start {"iteration": 2310, "iteration_id": "Iteration2310", "cycle_id": "RE-C371", "started_utc": "2026-11-28T02:00:15.252972+00:00"} -->

<!-- re-report {"iteration": 2310, "iteration_id": "Iteration2310", "cycle_id": "RE-C371", "outcome": "partial", "body_sha256": "1cec4a48f86705d81de16bf8e9fd74ca886acdc412f7cc5678f178000f8fb390"} -->
RE-C371 r2 closes its N interval. The ordinary L1_3 terminal now has an explicit validation-only --native-save path for the pinned post-close fixture, with named refusals for truncated bytes, provenance mismatch, and a missing required variable, followed by a valid retry. No session is published; the earned native Save/Load round trip remains blocked on a valid game foreground. 50 affected tests OK in 52.831s. PORT_ONLY.
<!-- /re-report -->

<!-- re-start {"iteration": 2311, "iteration_id": "Iteration2311", "cycle_id": "RE-C371", "started_utc": "2026-11-28T02:28:04.327941+00:00"} -->

<!-- re-report {"iteration": 2311, "iteration_id": "Iteration2311", "cycle_id": "RE-C371", "outcome": "partial", "body_sha256": "ff5ec8d9f25f89d9221581a570b53ac1244252b184cd62b435bc5c7f917b1fa2"} -->
RE-C371 r3 corrected the native L1_3 phase semantics: Kotar_povtor=1.0 now reports closed_initial, L1_Svetlograd_s1_MainQuest is required, and repeat_supported is reported separately rather than equated with the initial-close flag. Validation-only; no session published. 50 affected tests OK in 51.276s. PORT_ONLY.
<!-- /re-report -->

<!-- re-start {"iteration": 2312, "iteration_id": "Iteration2312", "cycle_id": "RE-C371", "started_utc": "2026-11-28T02:33:47.263549+00:00"} -->

<!-- re-report {"iteration": 2312, "iteration_id": "Iteration2312", "cycle_id": "RE-C371", "outcome": "partial", "body_sha256": "d00de0fcff642d3445d6f59ef6be4b1da3f4e4d2a54964aa29df85d4ab2ce530"} -->
RE-C371 r3 closes its N interval. Native L1_3 phase semantics are corrected to closed_initial with required MainQuest and separately reported repeat support; the explicit validation-only terminal path retains named refusals and a valid retry. No playable native session or earned Save/Load exists; 50 affected tests OK in 51.276s. PORT_ONLY.
<!-- /re-report -->

<!-- re-start {"iteration": 2313, "iteration_id": "Iteration2313", "cycle_id": "RE-C371", "started_utc": "2026-11-28T02:49:54.492860+00:00"} -->

<!-- re-report {"iteration": 2313, "iteration_id": "Iteration2313", "cycle_id": "RE-C371", "outcome": "partial", "body_sha256": "914aef6aa86c01546ca6997c33007cafaaf87eb65d5245405def84b9fa4b816c"} -->
RE-C371 r4 added --play-native-save: the pinned 2005 fixture is projected into a bounded closed-initial ordinary L1_3 session using packaged wallet templates and only declared variables; omitted native fields are named. The authored repeat opens a source-backed page with reply 0x321A and item 1019 count 1. 50 affected tests OK in 52.956s.

No earned native Save/Load round trip, graphical proof or native parity. PORT_ONLY.
<!-- /re-report -->

<!-- re-start {"iteration": 2314, "iteration_id": "Iteration2314", "cycle_id": "RE-C371", "started_utc": "2026-11-28T03:00:46.671462+00:00"} -->

<!-- re-report {"iteration": 2314, "iteration_id": "Iteration2314", "cycle_id": "RE-C371", "outcome": "partial", "body_sha256": "14a0988f7bdbbe4e0154cd40a956548f3b9eea0f6eb91439a4ce1d5d8718ae90"} -->
RE-C371 r4 reaches the ten-start ceiling. A distinct window-free CLI process publishes a bounded closed-initial L1_3 session from the pinned native fixture, plays the authored repeat with reply 0x321A, preserves item 1019 count 1, and leaves the fixture byte-identical. 51 affected tests OK in 53.280s.

No earned native Save/Load round trip, graphical proof, or native parity. PORT_ONLY; honest close requested.
<!-- /re-report -->
