<!-- re-reports {"cycle_id":"RE-C602","revision":1,"baseline_iteration":2753,"review_baseline":2753,"N":6} -->

# Active autonomous RE iteration reports

<!-- re-start {"iteration": 2754, "iteration_id": "Iteration2754", "cycle_id": "RE-C602", "started_utc": "2026-12-20T15:57:26.934661+00:00"} -->

<!-- re-report {"iteration": 2754, "iteration_id": "Iteration2754", "cycle_id": "RE-C602", "outcome": "completed", "body_sha256": "383a632deea0057084261d27af07fa2461368221978a5a92395d8543d0ceba30"} -->
## Iteration2754 (RE-C602 r1/G4): the shot result stays readable through the NPC response

- RED first at 1280x720: after the hero shot the first NPC stage details held only the wait text and the wear detail - `hero attack vs ilon: hit 20 (LIFE 79, AP 0)` was gone - and every later stage replaced it too.
- Fix: `SkirmishUI._retain_shot` keeps the last publication carrying a hero attack line; `_show` appends it to later details and `_show_wait` includes it. A new shot replaces it; it is cleared when the response finishes or Training ends.
- GREEN at 1280x720 and 1440x1040 for all eight button/LMB busy/quiet runs: every recorded NPC stage (approach, decide, walking, hit, finish) carries the shot line in the details while the compact line stays the stage's own; the finish status still contains it; the variants' final model, NPC events and transition counts are unchanged.
- turn_feedback 1 OK (145 s), test_skirmish_ui 18 OK, test_training_walk 94 OK. evidence/rl5-shot-retained-through-npc-response-20261220.json.
<!-- /re-report -->
