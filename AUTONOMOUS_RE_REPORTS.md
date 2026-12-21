<!-- re-reports {"cycle_id":"RE-C631","revision":1,"review_baseline":2860,"N":3} -->

# Active autonomous RE iteration reports

<!-- re-start {"iteration": 2861, "iteration_id": "Iteration2861", "cycle_id": "RE-C631", "started_utc": "2026-12-21T13:08:38.900154+00:00"} -->

<!-- re-report {"iteration": 2861, "iteration_id": "Iteration2861", "cycle_id": "RE-C631", "outcome": "partial", "body_sha256": "df096296132a56c63e28411fb099309d9e82b7e8e65af641791853d7fc7b8b83"} -->
An in-fight observer on tick_timed_durations proves the combat consumer forms the whole-list tick (5 calls, elapsed 1 per round, every record decremented) in the gods_ice_blood fight - the structural observability C629 could not get from the per-record demo path. No record expired before the fight ended at round 6 (defeat), so the removal-plus-shift stage still needs a longer fight (max_rounds/truncation stage). The final list only LOOKS like the appended values because each cast appends a higher record while older ones tick down; the observer separates this from 'no tick'. No port change. evidence/rl5-c631-whole-list-tick-observed-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2862, "iteration_id": "Iteration2862", "cycle_id": "RE-C631", "started_utc": "2026-12-21T13:11:02.218574+00:00"} -->

<!-- re-report {"iteration": 2862, "iteration_id": "Iteration2862", "cycle_id": "RE-C631", "outcome": "completed", "body_sha256": "d3af35d74da5412f016066bdfd1a01049237479f826566565a4bdb524ea3b494"} -->
In-fight expiry removal witnessed by the tick observer: 12 admitted hero_spell fights remove a timed record at a round-end whole-list tick; dark_imbecility (seed 1, 7 rounds, victory) is hand-checkable - [(0x450,1 s),(0x450,2 s)] at elapsed 1 becomes [(0x450,1 s)]: index 0 expires and is removed, the shifted record is processed fully to 1 s, matching the model's pinned wrapped-path case. The gods_ice_blood non-removal is explained by its 3 s records and the round-6 end. Next: assert at named truncation stages (max_rounds = tick-1 and tick) in a product test. No port change. evidence/rl5-c631-infight-expiry-removal-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2863, "iteration_id": "Iteration2863", "cycle_id": "RE-C631", "started_utc": "2026-12-21T13:12:13.363986+00:00"} -->

<!-- re-report {"iteration": 2863, "iteration_id": "Iteration2863", "cycle_id": "RE-C631", "outcome": "completed", "body_sha256": "617694fecd49d2cb8fe62e9a1488fa9a33a5ce28d2a326fbd6691b7f22cfa51d"} -->
Named-stage product assertion added: tests/test_combat_sim.py::test_infight_expiry_removal_stage isolates the round-4 end tick of the dark_imbecility fight by max_rounds truncation (round 3: [(73,5,0x450,1 s),(73,5,0x450,2 s)]; round 4: [(73,5,0x450,1 s)]) and asserts the hand walk (index 0 expires and is removed, the shifted record processed fully to 1 s on the wrapped path), cross-checked through the model over the same list. Test OK in 0.027 s. No port change.
<!-- /re-report -->
