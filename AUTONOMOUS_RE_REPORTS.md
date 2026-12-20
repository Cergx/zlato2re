<!-- re-reports {"cycle_id":"RE-C600","revision":1,"baseline_iteration":2733,"review_baseline":2733,"N":6} -->

# Active autonomous RE iteration reports

<!-- re-start {"iteration": 2734, "iteration_id": "Iteration2734", "cycle_id": "RE-C600", "started_utc": "2026-12-20T10:26:36.444260+00:00"} -->

<!-- re-report {"iteration": 2734, "iteration_id": "Iteration2734", "cycle_id": "RE-C600", "outcome": "completed", "body_sha256": "5a32e39d615d2d0adfbf1cd0e96cc205c1dcff61592b88db3439dee00dfaad7e"} -->
## Iteration2734 (RE-C600 r1/G4): a refusal no longer erases the shot result

- RED captured first in the installed widgets (withdrawn RL_5 viewer, 1280x720, full Training): after the last-AP shot the label showed the model line and the report 'hero attack vs ilon: hit 20 (LIFE 79, AP 0)'; a refused Attack/End turn/ground order replaced both with the busy wait line and the wear detail.
- Fix: `SkirmishUI._show` records the last compact line and raw details in the shared state (`_skirmish_ui()` re-creates the controller per callback, so instance fields were lost); the ordinary busy refusals use `_show_wait`, which keeps the last status with ' | wait: <reason>' and puts the reason first in the details. No combat rule, cost, turn or RNG change.
- GREEN: at every refusal the label keeps 'turn=hero', 'Ilon LIFE 79', 'AP 0' and the report keeps 'hit 20'; during the NPC response the last NPC line is kept; on return round 2 turn=hero with 'control returned', and the advertised next action really fired (ammo 728->727).
- tests/test_skirmish_viewer_path.py -k turn_feedback 1 OK, test_skirmish_ui 18 OK, test_training_walk 94 OK. evidence/rl5-training-refusal-keeps-result-20261220.json.
- Remaining in r1: both sizes, the visible-body LMB/preview-off route and two full turns.
<!-- /re-report -->
