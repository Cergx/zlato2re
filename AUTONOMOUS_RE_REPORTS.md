<!-- re-reports {"cycle_id":"RE-C614","revision":1,"review_baseline":2781,"N":4} -->

# Active autonomous RE iteration reports

<!-- re-start {"iteration": 2782, "iteration_id": "Iteration2782", "cycle_id": "RE-C614", "started_utc": "2026-12-21T01:14:19.283641+00:00"} -->

<!-- re-report {"iteration": 2782, "iteration_id": "Iteration2782", "cycle_id": "RE-C614", "outcome": "completed", "body_sha256": "ae52fbb166eedcb6791ea43d6016da3c4e2375d9c8a022e4f4c8b8959351285e"} -->
## Iteration2782 (RE-C614 r1, research-only): native route blocked, offline residue pre-registered

- The operator's current session instruction limits this work to offline operations and hidden Tk with no game launch, so the plan's native same-load discrimination (load the crafted dword-8 save, read the sheet fingerprint, menu-save, read the groups) could not run. Per the plan's own pivot rule the blocker is recorded rather than launching anyway.
- Offline residue delivered under `runs/re-2782/`: crafted saves at sheet dword 1 = 7/8/9 (`NativeSave.set_sheet_dword` on the admitted slot1 fixture) and `preregistration.json`.
- Pre-registered at dword 8 (level 20, sheet stats [8, 8, 20, 13, 9, 7, 11]): the measured words (297:7, 381:8, offset 5) predict drops [381], displayed int 9, dex 20, effect row 9 = 2; the swapped pair (8/7) predicts drops [297], int 7, dex 22, effect row 10 = 2. The displayed constitution is 12 for both candidates under either hypothesis, so the frame must be read numerically (int/dex/effect rows), not by the paper doll.
- The menu-save group read then names the appended reference ([381] versus [297]); if the frame and the file disagree on the same load, the trigger time inside load is decided instead.
- No product change, no gate change, no Tk test run (nothing in the port changed). The next authorized native session executes the staged measurement.
- evidence/rl5-c614-native-route-blocked-preregistration-20261221.json.
<!-- /re-report -->
