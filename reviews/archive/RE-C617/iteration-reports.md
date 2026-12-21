<!-- re-reports {"cycle_id":"RE-C617","revision":1,"review_baseline":2795,"N":3} -->

# Active autonomous RE iteration reports

<!-- re-start {"iteration": 2796, "iteration_id": "Iteration2796", "cycle_id": "RE-C617", "started_utc": "2026-12-21T03:58:39.175441+00:00"} -->

<!-- re-report {"iteration": 2796, "iteration_id": "Iteration2796", "cycle_id": "RE-C617", "outcome": "completed", "body_sha256": "5e118de295e79e112ac01c7c3a7cbc68f2b14124707af7f35b3c67f64013dcbe"} -->
## Iteration2796 (RE-C617 r1/G3): the sheet fingerprint cannot discriminate - trigger time closed as a boundary

- Pre-registered the membership control (runs/re-2796/preregistration.json): load the
  retained dword-8 menussave in which 297 is already in the backpack, read the sheet.
  group_follow predicts intelligence 9; independent predicts 11.
- Observed: intelligence 11, dexterity 20, constitution 12, AC 12, LIFE 67, resists
  22/19/17 - frame e5a2e90e differs from the original dword-8 frame (3c13d23a) in
  only 7 corner pixels. The sheet does not read the worn group.
- Therefore the plan's stop rule applies: the fingerprint cannot discriminate
  load-time vs save-pack relocation; trigger time is a named boundary in RE-C617.
  No port change; the load-time model matches both end readouts.
- Recorded consequence for a successor (not fixed per the stop rule): the port's
  sheet on group-relocated records under-reports effects (would show 9 here).
- evidence/rl5-c617-sheet-group-independence-20261221.json.
<!-- /re-report -->
