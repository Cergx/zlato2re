<!-- re-reports {"cycle_id":"RE-C365","revision":3,"review_baseline":2274,"N":1} -->

# Active autonomous RE iteration reports

RE-C365 r1/G4/N3 — Continue the schema24-restored graphical debt Journey.
Baseline/review2269; next2270 after verified C364 closure, C365 activation
and acknowledged C364 reporting. Review by2272/before2273.
Closed C364 reports: `reviews/archive/RE-C364/iteration-reports.md`.

<!-- re-start {"iteration": 2270, "iteration_id": "Iteration2270", "cycle_id": "RE-C365", "started_utc": "2026-11-27T11:44:33.898994+00:00"} -->

<!-- re-report {"iteration": 2270, "iteration_id": "Iteration2270", "cycle_id": "RE-C365", "outcome": "partial", "body_sha256": "d8abab5d2c873db402c46af679f911ae1c969a8456c64874ed14c6ad45736657"} -->
RE-C365 r1 completed the source-bound schema24 round-trip route and added a focused test. From the verified a4b3372a… schema24 document, the session closes P552 16934/16935, takes the exact SEF exit to l10_1_4(52,60), closes P551 5175/8036, returns to l10_2, reopens P552 16934/16935, and reopens P551 5175 without a second grant. Open-page exit refusal is asserted; owner, committed overrides, requests and script owners are byte-equivalent before and after. No walker is created.

Focused test result: 1 test OK in 18.573s. No product code changed. Graphical panel assertion, fault-retry proof and native/captured parity remain for the next interval. Validator failures 0.
<!-- /re-report -->

<!-- re-start {"iteration": 2271, "iteration_id": "Iteration2271", "cycle_id": "RE-C365", "started_utc": "2026-11-27T12:43:07.200527+00:00"} -->

<!-- re-report {"iteration": 2271, "iteration_id": "Iteration2271", "cycle_id": "RE-C365", "outcome": "partial", "body_sha256": "adc66fb68059a8db8ac059a76f38089ad7a52ee917c220f1b52a79c6b56843e5"} -->
RE-C365 r2 implemented the production-panel gate for restored schema24: after `session.resume`, the panel keeps its nonwalking debt mode so exact exits travel without installing a walker, while walker-only controls still refuse. The graphical child drives P552 16934/16935, open-page exit refusal, the exact SEF exit to l10_1_4(52,60), P551 5175/8036, return to l10_2, P552 16934/16935, SEF return and P551 5175 without a second grant; owner, committed overrides, requests and script owners are unchanged.

Verification: four focused debt panel tests OK in 70.852s. PORT_ONLY with mocked Tk mainloop; no native/captured parity, real pointer input or fault-retry proof yet. Review by 2272.
<!-- /re-report -->

<!-- re-start {"iteration": 2272, "iteration_id": "Iteration2272", "cycle_id": "RE-C365", "started_utc": "2026-11-27T12:53:19.792721+00:00"} -->

<!-- re-report {"iteration": 2272, "iteration_id": "Iteration2272", "cycle_id": "RE-C365", "outcome": "partial", "body_sha256": "dcc6d08b2d3a92bc011400cc9f666dae9f34e56eb7efdb338cac6fd052a457f1"} -->
RE-C365 r3 added a reached destination-preparation fault to the production-panel child: one injected OSError on the exact SEF exit refuses without moving, preserves the closed source frame and selected exit row, and the same row succeeds once on retry. The complete P552/P551 nonwalking round trip then holds with unchanged owner, committed overrides, requests and script owners.

Verification: four focused debt panel tests OK in 71.150s. Real foreground-gated pointer proof was not attempted without a measured operator-away idle/foreground gate; no native/captured parity is claimed. Review at N.
<!-- /re-report -->

<!-- re-start {"iteration": 2273, "iteration_id": "Iteration2273", "cycle_id": "RE-C365", "started_utc": "2026-11-27T13:09:12.605077+00:00"} -->

<!-- re-report {"iteration": 2273, "iteration_id": "Iteration2273", "cycle_id": "RE-C365", "outcome": "partial", "body_sha256": "c1f6309fdec6d4a44a29547a060bd669116c211422204a8bb1ceaf54670fd907"} -->
RE-C365 r2 repaired the visible held Load boundary: after an accepted schema24 document the panel sets its nonwalking debt gate and publishes the Admit selected speaker control. `placed_session._snapshot_transition` now carries level, so the reached preparation fault (injected after real travel adoption and before new frame publication) restores the source level, frame and selected exit; the same row succeeds once on retry. The complete P552/P551 route then holds with unchanged owner, committed overrides, requests and script owners.

Verification: five focused debt panel tests OK in 100.033s. PORT_ONLY mocked-mainloop child; real foreground pointer proof and native/captured parity remain unverified.
<!-- /re-report -->

<!-- re-start {"iteration": 2274, "iteration_id": "Iteration2274", "cycle_id": "RE-C365", "started_utc": "2026-11-27T13:41:35.981610+00:00"} -->

<!-- re-report {"iteration": 2274, "iteration_id": "Iteration2274", "cycle_id": "RE-C365", "outcome": "partial", "body_sha256": "bbacfc14f8599d72f25b0a2c490367b609d2d17729470f08f0c43e788c501391"} -->
RE-C365 r2 measured the live-desktop safety gate and refused: last input idle was 34109 ms, below the required 120000 ms, and the foreground window was the operator's Orca client (pid 23500), not a target Tk panel. No cursor move, click, key or window activation was performed; real pointer proof stays unverified.

PORT_ONLY acceptance from iterations 2270–2273 remains committed: fresh startup and visible held Load both complete the exact P552/P551 nonwalking round trip, with open-page and reached post-adoption faults refusing and retrying; five focused tests OK in 100.033s. Review requested at the N boundary.
<!-- /re-report -->

<!-- re-start {"iteration": 2275, "iteration_id": "Iteration2275", "cycle_id": "RE-C365", "started_utc": "2026-11-27T13:48:46.811675+00:00"} -->

<!-- re-report {"iteration": 2275, "iteration_id": "Iteration2275", "cycle_id": "RE-C365", "outcome": "partial", "body_sha256": "36a7d1011a03bdad1e912bea9d88d97457d84f2343c58c7312bcdf59b875d786"} -->
RE-C365 r3 repaired the refused held-Load control defect: when a Load fails on a panel that was not in nonwalking mode, the unusable Admit selected speaker control is removed; a valid schema24 Load still publishes it and completes the exact P552/P551 round trip. The held-mode child now checks the missing-path refusal, unchanged view and absent control before the valid retry.

Scope correction: the r2 injected fault fires after travel adoption but before frame preparation; it proved level/selection rollback, not identical-frame retention. Five focused tests OK in 99.190s. Real pointer input, identical-frame photo-preparation proof and native parity remain unverified. Review at N1.
<!-- /re-report -->
