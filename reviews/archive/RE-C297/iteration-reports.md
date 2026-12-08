<!-- re-reports {"cycle_id":"RE-C297","revision":8,"review_baseline":2155,"N":1,"latest_review":"reviews/review-RE-C297-r7.md"} -->

# Active autonomous RE iteration reports

RE-C297 r8/G5/N1 — Load during an active selected exit approach;
baseline2148, review baseline2155, first/review by2156 before2157.

<!-- re-start {"iteration": 2149, "iteration_id": "Iteration2149", "cycle_id": "RE-C297", "started_utc": "2026-11-18T14:51:59.919348+00:00"} -->

<!-- re-report {"iteration": 2149, "iteration_id": "Iteration2149", "cycle_id": "RE-C297", "outcome": "completed", "body_sha256": "bc4ba3db8b747701d71f2a99e09bb1fd615e76a85b72bd548458a749ed0b15cc"} -->
# Iteration2149 — Load during an active exit approach

A valid schema16 forward l1_2 file was loaded through the panel; `tg_exit_L1_1.scr` Approach reached MOVING index31 at3954,847 with a live callback. The old Load control refused with `stop the active ground route first` and kept the same token (`c297-prefix.json` SHA `79cd52bb…`).

`journey_load` now allows MOVING only for an `exit` token; other kinds keep the refusal. A one-shot compose failure during Load while MOVING restored the real callable before raising, left the status refusal, same token/index31/`after_id`/XY3954,847 and identical file bytes. The untouched token advanced to index62 on its next callback. The identical retry, still MOVING, installed schema16 entry `L1_2_e_L1_3` at Player3846,583, retired that token once with reason `loaded`, and no further step or l1_1 handoff occurred past the old deadline. Actual priest page5224 reply was consumed; owner812/1000+1019/1, Kotar1/MainQuest1, two requests and diary482 remained. Artifact `c297-exit-load.json` SHA `d3b04b8d…`.

Pre-change run OK96.032s; fixed run OK117.024s. PORT_ONLY; C285 fixture reused; no native or whole-G5 claim. Optimization UNMEASURED.
<!-- /re-report -->

<!-- re-start {"iteration": 2150, "iteration_id": "Iteration2150", "cycle_id": "RE-C297", "started_utc": "2026-11-18T15:19:34.327928+00:00"} -->

<!-- re-report {"iteration": 2150, "iteration_id": "Iteration2150", "cycle_id": "RE-C297", "outcome": "completed", "body_sha256": "ed69d64328ffbfbc37f6ef595a18e7f14b74f2d0e23851124090a244d3ca914f"} -->
# Iteration2150 — Refusal frame and callback retirement joins

The exit-approach Load fault now compares the complete inspect snapshot, the RGBA image bytes and the selected exit choice before/after the refusal, along with the same token, `after_id`, index31 and XY3954,847; all are unchanged and the valid file bytes match. After the token advances to index62, the retry loads `L1_2_e_L1_3` at3846,583 and Tk's `after info` for the old id raises `TclError`, proving the pending callback was removed. There is exactly one `stop` event with reason `loaded`, no further index change and no l1_1 handoff. Diary rows include key482, title `Дорога в Марвию`, and child483; owner/committed/requests and priest5224 reply remain.

Artifact `c297-exit-load.json` SHA `a0440f28…`; fixed run OK116.955s. Test-only r2; PORT_ONLY; C285 fixture reused. Optimization UNMEASURED.
<!-- /re-report -->

<!-- re-start {"iteration": 2151, "iteration_id": "Iteration2151", "cycle_id": "RE-C297", "started_utc": "2026-11-18T15:30:17.347685+00:00"} -->

<!-- re-report {"iteration": 2151, "iteration_id": "Iteration2151", "cycle_id": "RE-C297", "outcome": "completed", "body_sha256": "5bbd9206fda3b91d04a51f6bd9b1a316185f4998cef61ae106641fd75ca73eda"} -->
# Iteration2151 — Retry-boundary timer and immediate progress

The pending `after_id` is now captured at the actual retry while the exit route is still MOVING (after its legitimate callback advance), not the already-fired fault timer. After the successful Load, Tk's `after info` for that exact id raises `TclError`; the token has one `stop` event with reason `loaded`. Immediate loaded progress records diary row482/title, child483, two requests, owner/committed; post-priest progress equals that immediate snapshot. The token index advances31→62 then stops with no further step or l1_1 handoff.

Artifact `c297-exit-load.json` SHA `f84c5e80…`; run OK116.621s. Test-only r3; PORT_ONLY; C285 fixture reused. Optimization UNMEASURED.
<!-- /re-report -->

<!-- re-start {"iteration": 2152, "iteration_id": "Iteration2152", "cycle_id": "RE-C297", "started_utc": "2026-11-18T15:40:45.482424+00:00"} -->

<!-- re-report {"iteration": 2152, "iteration_id": "Iteration2152", "cycle_id": "RE-C297", "outcome": "completed", "body_sha256": "a348e879d0c521beb3629b8da4a332b30236b3a2ad3e41a0002460f6acce1542"} -->
# Iteration2152 — Pre-pump timer cancellation

The retry invokes the actual Load button and immediately queries Tk's `after info` for the retry-boundary id before any `panel.update()`. The query raises `TclError`, proving the route timer is gone rather than having fired on a stopped token. Artifact `c297-exit-load.json` SHA `ddcd0871…` records `timer_cancelled_before_pump=true`, one `stop`/`loaded`, index31→62 with no further step past the bound, immediate full diary/owner/committed/request progress and post-priest equality. Run OK116.584s.

Test-only r4; PORT_ONLY; C285 fixture reused. Optimization UNMEASURED.
<!-- /re-report -->

<!-- re-start {"iteration": 2153, "iteration_id": "Iteration2153", "cycle_id": "RE-C297", "started_utc": "2026-11-18T15:55:31.032930+00:00"} -->

<!-- re-report {"iteration": 2153, "iteration_id": "Iteration2153", "cycle_id": "RE-C297", "outcome": "completed", "body_sha256": "edd57e481b085cd64e10e4fd929774f157fff12763f72344807ca2477a290bc6"} -->
# Iteration2153 — Live timer sample and stopped baseline

After gating/pumping, the live route `after_id` is sampled and confirmed pending via `after info`. The actual Load button is then invoked without a pump; the same id is immediately absent (`TclError`), with `timer_cancelled_before_pump=true`. One `stop`/`loaded` remains; index31→62 and no further step past the old bound. The stopped schema16 snapshot equals immediate and post-priest progress for owner/committed/requests/diary/rows. The displaced C296 returned-document control is restored after C297 evidence and reloads `L1_2_e_L1_1`/3750,2722.

Artifact `c297-exit-load.json` SHA `5689c6af…`; run OK116.542s. Test-only r5; PORT_ONLY; C285 fixture reused. Optimization UNMEASURED.
<!-- /re-report -->

<!-- re-start {"iteration": 2154, "iteration_id": "Iteration2154", "cycle_id": "RE-C297", "started_utc": "2026-11-18T16:06:23.682962+00:00"} -->

<!-- re-report {"iteration": 2154, "iteration_id": "Iteration2154", "cycle_id": "RE-C297", "outcome": "completed", "body_sha256": "ce1008ac3195b3c05395c118fc8e231d6b66bff1b4ecaf05cf38e3f98e0ad9bb"} -->
# Iteration2154 — Timer bracket and branch restoration

The route timer is sampled as pending `after#28` after gating, still pending after the injected Load fault, and absent immediately after the actual retry Load button before any pump (`timer_cancelled_before_pump=true`). The installed snapshot is captured immediately after Load before the pump and equals the stopped and post-priest progress; after the pump the same snapshot persists. The misplaced C296 restore in `C294_NORMAL` was removed, and the C296 returned-document control now runs after the C297 artifact, reloading `L1_2_e_L1_1`/3750,2722.

Artifact `c297-exit-load.json` SHA `5689c6af…`; run OK120.459s. Test-only r6; PORT_ONLY; C285 fixture reused. Optimization UNMEASURED.
<!-- /re-report -->

<!-- re-start {"iteration": 2155, "iteration_id": "Iteration2155", "cycle_id": "RE-C297", "started_utc": "2026-11-18T16:16:56.035721+00:00"} -->

<!-- re-report {"iteration": 2155, "iteration_id": "Iteration2155", "cycle_id": "RE-C297", "outcome": "completed", "body_sha256": "959b1efcea31942a03374d95cb2f59b62f4c6aad25d2370ead0fe20817917bd5"} -->
# Iteration2155 — Exact inside-fault state and timer non-entry

The fault callable captures the exact state inside compose after installation: Player3846,583, index31, `after#27`; after the exception the receiver is restored to MOVING3954,847 with the same token/index/after id, pixels and file bytes. On retry, live `after#28` is pending, then absent immediately after the actual Load button before any pump; no index change through the old due bound. Stopped/immediate/post-priest progress remain equal, and the restored C296 direct reader control counts exactly one payload read.

Artifact `c297-exit-load.json` SHA `6f9d8670…`; run OK122.072s. Test-only r7; PORT_ONLY; C285 fixture reused. Optimization UNMEASURED.
<!-- /re-report -->

<!-- re-start {"iteration": 2156, "iteration_id": "Iteration2156", "cycle_id": "RE-C297", "started_utc": "2026-11-18T16:35:46.536158+00:00"} -->

<!-- re-report {"iteration": 2156, "iteration_id": "Iteration2156", "cycle_id": "RE-C297", "outcome": "completed", "body_sha256": "efccfc1cb8ac0c30c6b8b7bc5f43c2c9f34876b68a7f2b867c4d75f732308726"} -->
# Iteration2156 — Restored C296 direct reader sequence

After the C297 evidence, the original C296 direct-reader control runs again: Restart then `walk_load_journey_position(c296_saved)` restores guardian3/Kotar1 at `L1_2_e_L1_1`/3750,2722; after another Restart the direct schema16 loader reads once. The C297 exact inside-fault state (3846,583/index31/`after#27`), restored moving receiver3954,847, pre-pump retry timer absence, no further step through the bound, progress equality and priest reply remain as previously recorded.

Run OK124.209s; artifact `c297-exit-load.json` SHA `6f9d8670…`. Test-only r8; PORT_ONLY; C285 fixture reused. Optimization UNMEASURED.
<!-- /re-report -->
