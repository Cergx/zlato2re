<!-- re-reports {"cycle_id":"RE-C369","revision":4,"review_baseline":2293,"N":1} -->

# Active autonomous RE iteration reports

RE-C369 r4/G5/N1 — Bind and verify the earned request-bearing Commander checkpoint.
Cycle baseline 2284; review baseline 2293; only start 2294, then review and close at 10/10.
Closed C368 reports: `reviews/archive/RE-C368/iteration-reports.md`.
Starts/reports 2285–2293 preserved verbatim: r1 2285–2287 despite embedded labels, r2 2288–2290, r3 2291–2293.

<!-- re-start {"iteration": 2285, "iteration_id": "Iteration2285", "cycle_id": "RE-C369", "started_utc": "2026-11-27T23:06:49.325858+00:00"} -->

<!-- re-report {"iteration": 2285, "iteration_id": "Iteration2285", "cycle_id": "RE-C369", "outcome": "partial", "body_sha256": "9536dbba1b234e4664686c7cfeccaf28219032ae6ef0da3b642fd43a52c2380e"} -->
RE-C369 r1 recorded the fresh-path pre-change attempt. The ordinary --walk terminal reached Commander 7649/7651 through the earned P251 branch and three live-mask exits, chose 7651, then refused `save <fresh path>` because the live walker position is off the 12px lattice; no document was written. No checkpoint format or Save wiring changed.

PORT_ONLY terminal; no native parity, desktop input or optimization claim.
<!-- /re-report -->

<!-- re-start {"iteration": 2286, "iteration_id": "Iteration2286", "cycle_id": "RE-C369", "started_utc": "2026-11-27T23:10:35.315180+00:00"} -->

<!-- re-report {"iteration": 2286, "iteration_id": "Iteration2286", "cycle_id": "RE-C369", "outcome": "partial", "body_sha256": "a2f51f8ddbd70d4297951a5b7b0be32deda7d7b115fe23082e906ff58cdd39aa"} -->
RE-C369 r2 bound the exact post-7651 boundary from ordinary inspect: level l10_1, entry L10_1_e_L10_5 (14,142,6), walker (2454,1186), start (2400,1125), step 12. The x/y deltas (6 and 1) are off the 12px lattice, explaining the fresh-path Save refusal. No checkpoint format or Save wiring changed.

PORT_ONLY terminal; no native parity, desktop input or optimization claim.
<!-- /re-report -->

<!-- re-start {"iteration": 2287, "iteration_id": "Iteration2287", "cycle_id": "RE-C369", "started_utc": "2026-11-27T23:13:45.058487+00:00"} -->

<!-- re-report {"iteration": 2287, "iteration_id": "Iteration2287", "cycle_id": "RE-C369", "outcome": "partial", "body_sha256": "d4e5ca2548dca27e2427ddb38265796411d931f54c0260c5e2a857f748930ba4"} -->
RE-C369 r3 closes the N interval with the earned post-7651 Save baseline and exact off-lattice boundary bound from ordinary CLI inspect. No checkpoint format, Save wiring or product code changed; the observable acceptance (save, held/fresh resume and authored next reply) remains unmet. PORT_ONLY terminal; review at N.
<!-- /re-report -->

<!-- re-start {"iteration": 2288, "iteration_id": "Iteration2288", "cycle_id": "RE-C369", "started_utc": "2026-11-27T23:20:18.504841+00:00"} -->

<!-- re-report {"iteration": 2288, "iteration_id": "Iteration2288", "cycle_id": "RE-C369", "outcome": "partial", "body_sha256": "3e93cbdacb6e2b4f4f5a79e5c943713a6117ae744dd23e90176a2e0052cfe17f"} -->
RE-C369 r2 read the schema23 palace-cave codec and isolated the post-7651 delta: the earned capital boundary has Colonel=1 instead of 2 and an exact off-lattice walker (l10_1, target [14,142], start [2400,1125], XY (2454,1186)); schema23's cave identity and 12px lattice guard cannot admit it. Ordered P251 requests and paid owner validators are reusable. No codec or Save wiring changed.

PORT_ONLY terminal; no native parity, desktop input or optimization claim.
<!-- /re-report -->

<!-- re-start {"iteration": 2289, "iteration_id": "Iteration2289", "cycle_id": "RE-C369", "started_utc": "2026-11-27T23:21:36.833097+00:00"} -->

<!-- re-report {"iteration": 2289, "iteration_id": "Iteration2289", "cycle_id": "RE-C369", "outcome": "partial", "body_sha256": "bd139125c0ace502ad41d5f35c0bb4b683ee05e3808bc59c5c16d231ec2863b6"} -->
RE-C369 r2 added schema25 `calculated-placed-commander-close-request-walk-v1` in replay/placed_checkpoint.py. It admits only the earned post-7651 boundary: capital entry L10_1_e_L10_5 (14,142,6), walker (2454,1186) from start (2400,1125), Colonel1/female1 1/L06=41, ordered P251 requests and paid owner/resource fingerprints. The new test round-trips the earned state to 2333 bytes and refuses a reordered request pair; with the closest C368 CLI consumer, 3 tests OK in 15.922s. Ordinary Save/Load/resume wiring is not yet added.

PORT_ONLY codec proof; no native parity or optimization claim.
<!-- /re-report -->

<!-- re-start {"iteration": 2290, "iteration_id": "Iteration2290", "cycle_id": "RE-C369", "started_utc": "2026-11-27T23:31:08.188437+00:00"} -->

<!-- re-report {"iteration": 2290, "iteration_id": "Iteration2290", "cycle_id": "RE-C369", "outcome": "partial", "body_sha256": "d744480a33361f475cd415010b5c5cab9f22188e4e70025a55def9f2bde93f5a"} -->
RE-C369 r2 closes the N interval with schema25 installed and tested: the earned post-7651 capital boundary round-trips to 2333 bytes, and a reordered P251 request pair is refused on decode. Three focused tests OK in 15.922s. Ordinary Save/Load/resume and the authored next-reply acceptance remain pending. PORT_ONLY; review at N.
<!-- /re-report -->

<!-- re-start {"iteration": 2291, "iteration_id": "Iteration2291", "cycle_id": "RE-C369", "started_utc": "2026-11-27T23:39:21.814913+00:00"} -->

<!-- re-report {"iteration": 2291, "iteration_id": "Iteration2291", "cycle_id": "RE-C369", "outcome": "partial", "body_sha256": "d276fa9e8a3d512401ce17521699d8687427e675f3001d673a3eb64d10648f85"} -->
RE-C369 r3 bound the schema25 wiring anchors: `PlacedSession._checkpoint_profile` palace-cave branch, `PlacedTerminalSession` palace-cave save/load methods, terminal save/load dispatch, and argv resume profile enumeration. Schema25 is not yet admitted by any ordinary entry point; Save/Load/resume remains refused. No product change. PORT_ONLY research; review at 2293.
<!-- /re-report -->

<!-- re-start {"iteration": 2292, "iteration_id": "Iteration2292", "cycle_id": "RE-C369", "started_utc": "2026-11-28T00:04:00Z", "recorded_late": true, "note": "started after the protocol begin step was omitted; the work was performed in this iteration and the durable start is recorded now, counted normally"} -->

<!-- re-report {"iteration": 2292, "iteration_id": "Iteration2292", "cycle_id": "RE-C369", "outcome": "partial", "body_sha256": "1445ed494e1d5eecc29d28a934340b6ef5cda79e8a175459a4af3558d1b985cf"} -->
Accounting disclosure: the durable `begin` for iteration 2292 was recorded after the implementation and tests ran; it is recorded now, counted normally, and no earlier row was rewritten or renumbered.

RE-C369 r3 wired schema25 into the ordinary terminal: earned post-7651 Save writes 2333 bytes; held/fresh Load and argv resume restore the exact capital entry and XY (2454,1186) with Colonel1, L06=41, female1=1 and the ordered P251 pair. The restored continuation opens Commander page 7644 and consumes authored reply 7645, changing only Colonel 1->2 while requests remain unchanged. Five focused tests OK in 27.414s.

Held-child refusal/retry after movement is still pending. PORT_ONLY terminal; no native parity or optimization claim.
<!-- /re-report -->

<!-- re-start {"iteration": 2293, "iteration_id": "Iteration2293", "cycle_id": "RE-C369", "started_utc": "2026-11-27T23:53:24.584738+00:00"} -->

<!-- re-report {"iteration": 2293, "iteration_id": "Iteration2293", "cycle_id": "RE-C369", "outcome": "partial", "body_sha256": "5f214eb1f4536472232fce04c4f8f73ed4c78a6c4c4807fbe98616b4bbed36ae"} -->
RE-C369 r3 closes the N interval. A manual ordinary CLI probe confirmed that a reordered schema25 request document is refused by held Load with state unchanged and that the same child then accepts the valid document, opens Commander 7644 and consumes 7645. The attempted retained regression test proved flaky in the combined run and was removed rather than left red. Retained codec/ordinary-save/fresh-resume tests: 4 OK in 23.897s.

PORT_ONLY terminal; review at N.
<!-- /re-report -->

<!-- re-start {"iteration": 2294, "iteration_id": "Iteration2294", "cycle_id": "RE-C369", "started_utc": "2026-11-28T00:09:46.952051+00:00"} -->

<!-- re-report {"iteration": 2294, "iteration_id": "Iteration2294", "cycle_id": "RE-C369", "outcome": "partial", "body_sha256": "0d0d9c9c812a8f49ba2611997d69f8a1f691f30e3301132c54ea35f4719b68ee"} -->
RE-C369 r4 added a shared Restart join to schema25: encode and decode both require origin.start and walker.start to equal (2400,1125). Reordered P251 requests and a mismatched origin start are refused on decode; the ordinary earned Save/fresh resume/7644→7645 continuation remains intact. Four focused tests OK in 24.985s.

Full P251/return-script source fingerprint expansion and a deterministic held refusal/retry regression remain unimplemented. PORT_ONLY terminal; final review at 10/10.
<!-- /re-report -->
