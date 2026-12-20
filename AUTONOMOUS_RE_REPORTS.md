<!-- re-reports {"cycle_id":"RE-C601","revision":1,"baseline_iteration":2743,"review_baseline":2743,"N":6} -->

# Active autonomous RE iteration reports

<!-- re-start {"iteration": 2744, "iteration_id": "Iteration2744", "cycle_id": "RE-C601", "started_utc": "2026-12-20T12:43:02.247255+00:00"} -->

<!-- re-report {"iteration": 2744, "iteration_id": "Iteration2744", "cycle_id": "RE-C601", "outcome": "completed", "body_sha256": "b6d68eb50149e921222a37fe59477f1eeb3cd78e846ed5077aff7dfde340f1fe"} -->
## Iteration2744 (RE-C601 r1/G4): one known self-spell, one debit, then a move

- In the withdrawn RL_5 viewer at 1280x720 and 1440x1040 (--training-mode full): the Cast control is laid out and reachable in the details pane; the loaded spellbook holds dark_boiling_blood first; one invocation debits exactly the projection's EP and AP ((80,50,30) pools -> LIFE 60, EP 37, AP 18), applies the LIFE effect (80 -> 60, alive true), the installed line names the spell and the new LIFE, and the saved cast mirror equals (LIFE, EP, AP).
- A nearby ground order is accepted and settles on a different cell; at every walk sample the movement AP equals the battle pool and never exceeds the reduced AP (no stale credit).
- Limits: the deterministic projection uses draw 0, not a native draw; the movement combat object is not bound before the first order (recorded), so the AP agreement is measured during the walk.
- tests/test_skirmish_viewer_path.py -k self_cast 1 OK. evidence/rl5-self-cast-then-move-20261220.json.
<!-- /re-report -->
