<!-- re-reports {"cycle_id":"RE-C297","revision":1,"review_baseline":2148,"N":3,"latest_review":"reviews/review-RE-C296-r9-close.md"} -->

# Active autonomous RE iteration reports

RE-C297 r1/G5/N3 — Load during an active selected exit approach;
baseline/review baseline2148, first2149, review by2151 before2152.

<!-- re-start {"iteration": 2149, "iteration_id": "Iteration2149", "cycle_id": "RE-C297", "started_utc": "2026-11-18T14:51:59.919348+00:00"} -->

<!-- re-report {"iteration": 2149, "iteration_id": "Iteration2149", "cycle_id": "RE-C297", "outcome": "completed", "body_sha256": "bc4ba3db8b747701d71f2a99e09bb1fd615e76a85b72bd548458a749ed0b15cc"} -->
# Iteration2149 — Load during an active exit approach

A valid schema16 forward l1_2 file was loaded through the panel; `tg_exit_L1_1.scr` Approach reached MOVING index31 at3954,847 with a live callback. The old Load control refused with `stop the active ground route first` and kept the same token (`c297-prefix.json` SHA `79cd52bb…`).

`journey_load` now allows MOVING only for an `exit` token; other kinds keep the refusal. A one-shot compose failure during Load while MOVING restored the real callable before raising, left the status refusal, same token/index31/`after_id`/XY3954,847 and identical file bytes. The untouched token advanced to index62 on its next callback. The identical retry, still MOVING, installed schema16 entry `L1_2_e_L1_3` at Player3846,583, retired that token once with reason `loaded`, and no further step or l1_1 handoff occurred past the old deadline. Actual priest page5224 reply was consumed; owner812/1000+1019/1, Kotar1/MainQuest1, two requests and diary482 remained. Artifact `c297-exit-load.json` SHA `d3b04b8d…`.

Pre-change run OK96.032s; fixed run OK117.024s. PORT_ONLY; C285 fixture reused; no native or whole-G5 claim. Optimization UNMEASURED.
<!-- /re-report -->
