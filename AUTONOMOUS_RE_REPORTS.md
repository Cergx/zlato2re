<!-- re-reports {"cycle_id":"RE-C637","revision":1,"review_baseline":2890,"N":6} -->

# Active autonomous RE iteration reports

<!-- re-start {"iteration": 2891, "iteration_id": "Iteration2891", "cycle_id": "RE-C637", "started_utc": "2026-12-21T14:44:08.127458+00:00"} -->

<!-- re-report {"iteration": 2891, "iteration_id": "Iteration2891", "cycle_id": "RE-C637", "outcome": "partial", "body_sha256": "1c6656b23c71de8ea2220eda9deef0bc74b0f28c41641278d9694d360dc33555"} -->
Live attempt, self-cleaned twice: the orchestration (runs/re-2891/live_capture.py: launch via tools/_native_menu_input.py, wait GAME_WINDOW_READY, stage the save, attach runs/re-2886/capture.py, finally taskkill of the launcher tree) runs end-to-end, but the launcher's step dialect rejected both 'KEY:I' and a bare 'I' (KeyError from its step table). No capture was made and no game was left running (both runs ended in the finally block). Limits: v0/v40 uncaptured; the step dialect must be read from the parser before the next run; the 30->20 drop remains unexplained. No port change. evidence/rl5-c637-live-attempt-step-dialect-20261221.json.
<!-- /re-report -->
