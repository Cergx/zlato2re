<!-- re-reports {"cycle_id":"RE-C637","revision":1,"review_baseline":2890,"N":6} -->

# Active autonomous RE iteration reports

<!-- re-start {"iteration": 2891, "iteration_id": "Iteration2891", "cycle_id": "RE-C637", "started_utc": "2026-12-21T14:44:08.127458+00:00"} -->

<!-- re-report {"iteration": 2891, "iteration_id": "Iteration2891", "cycle_id": "RE-C637", "outcome": "partial", "body_sha256": "1c6656b23c71de8ea2220eda9deef0bc74b0f28c41641278d9694d360dc33555"} -->
Live attempt, self-cleaned twice: the orchestration (runs/re-2891/live_capture.py: launch via tools/_native_menu_input.py, wait GAME_WINDOW_READY, stage the save, attach runs/re-2886/capture.py, finally taskkill of the launcher tree) runs end-to-end, but the launcher's step dialect rejected both 'KEY:I' and a bare 'I' (KeyError from its step table). No capture was made and no game was left running (both runs ended in the finally block). Limits: v0/v40 uncaptured; the step dialect must be read from the parser before the next run; the 30->20 drop remains unexplained. No port change. evidence/rl5-c637-live-attempt-step-dialect-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2892, "iteration_id": "Iteration2892", "cycle_id": "RE-C637", "started_utc": "2026-12-21T14:48:47.105788+00:00"} -->

<!-- re-report {"iteration": 2892, "iteration_id": "Iteration2892", "cycle_id": "RE-C637", "outcome": "partial", "body_sha256": "73dc013c723e11b95224a6b72a4391f0bbd79d51b688039ed9d0493ddf64f497"} -->
Live retry after adding the I key to the launcher (tools/_native_menu_input.py: VK I=0x49, SCANCODE I=0x17; py_compile passes): the launcher delivered all steps (GAME_WINDOW_READY pid 17960, six actions, held-I included) and the observer attached to the right pid, but ObservePump exited early 0 with ZERO PUMP hits. With no positive control (count-30) this is INCONCLUSIVE - it cannot discriminate a timing miss from a wrong assumption (sheet not open at attach after the 18 s sleep, held I too short, or the picker row not loading). v0/v40 uncaptured; the 30->20 drop remains unexplained. No port change. evidence/rl5-c637-live-retry-inconclusive-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2893, "iteration_id": "Iteration2893", "cycle_id": "RE-C637", "started_utc": "2026-12-21T14:52:20.063493+00:00"} -->

<!-- re-report {"iteration": 2893, "iteration_id": "Iteration2893", "cycle_id": "RE-C637", "outcome": "partial", "body_sha256": "5976bc4921d295010e59b30a5234e2f59160fa9839aca5060f3a4a32b64ff688"} -->
Live-run diagnosis from the launcher manifest (runs/20261221T144930.367345Z-input-f3928d60): the LOAD step never happened - the frame after the load-button click (index 3) is IDENTICAL to the row click (index 2), both distinct_colors 2018 / content_ratio 0.823893. So the session never entered gameplay and the observer's zero PUMP hits are explained by the session state, not by the attach timing. Fix candidates: verify the row highlight before load, check the picker page (recipe rows are page II), re-measure the load button. Limits: no image inspected - the conclusion rests on identical frame statistics; v0/v40 uncaptured; 30->20 drop unexplained. No port change. evidence/rl5-c637-live-run-diagnosis-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2894, "iteration_id": "Iteration2894", "cycle_id": "RE-C637", "started_utc": "2026-12-21T14:53:24.049734+00:00"} -->

<!-- re-report {"iteration": 2894, "iteration_id": "Iteration2894", "cycle_id": "RE-C637", "outcome": "partial", "body_sha256": "019c6f6bc40468c6fdbe0446c7f28f0afbd18eebdeadcab710027542df88933e"} -->
Pixel-level confirmation of the live-run failure: step-002 and step-003 screenshots are BYTE-IDENTICAL (md5 e817ae2c...), so the load-button click (618,693) changed nothing on screen, while step-001 (picker opened) differs from step-002 (row clicked) - the row click did change the picker. The failing element is the load button in this runtime; alternatives: ENTER on the highlighted row, or re-measuring the button from the retained picker frame. Limits: does not say whether the row was actually selected; v0/v40 uncaptured; 30->20 drop unexplained. No port change. evidence/rl5-c637-load-click-noop-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2895, "iteration_id": "Iteration2895", "cycle_id": "RE-C637", "started_utc": "2026-12-21T14:54:29.214063+00:00"} -->

<!-- re-report {"iteration": 2895, "iteration_id": "Iteration2895", "cycle_id": "RE-C637", "outcome": "partial", "body_sha256": "8a9c09e22b06ee38565b23b7d8ccbfc0b026080aa9d40079c6e555f42d6d2930"} -->
ENTER attempt: switching the load step to ENTER changed nothing - the frames after the row click stay IDENTICAL (2018 colors, 0.823893) through ENTER and I, so neither the load button nor ENTER acts on the clicked row; the row selection itself is in doubt. Coarse comparison with the retained C622 picker reference (both 1024x768, downscaled grayscale): mean abs diff 6.41, 78% of pixels within 12 - same screen family, not an identical layout. Next ideas: click the row twice, check a page switch, locate the rows in this runtime. Limits: zero hits without a positive control = inconclusive; v0/v40 uncaptured; 30->20 drop unexplained. No port change. evidence/rl5-c637-enter-attempt-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2896, "iteration_id": "Iteration2896", "cycle_id": "RE-C637", "started_utc": "2026-12-21T14:58:09.608358+00:00"} -->

<!-- re-report {"iteration": 2896, "iteration_id": "Iteration2896", "cycle_id": "RE-C637", "outcome": "partial", "body_sha256": "9e22319f7daab4d9f51d891e12f55e99edca991e343a389ae4b9647e0372479c"} -->
Row-geometry check: the bright-text profile (x 45..330) of the live picker frame gives centers 143/231/319/405/493/580 vs the skill's 142/230/318/406/494/582 - within 1 px. So the row click at y=230 hit row 2 and geometry is not the failure; the select/load mechanics are, with the click x=768 (outside the text band) as prime suspect - clicking inside the band (175,230) is the next materially different attempt. Limits: does not prove the row was not selected; v0/v40 uncaptured; 30->20 drop unexplained. No port change. evidence/rl5-c637-row-geometry-check-20261221.json.
<!-- /re-report -->
