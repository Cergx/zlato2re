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

<!-- re-start {"iteration": 2783, "iteration_id": "Iteration2783", "cycle_id": "RE-C614", "started_utc": "2026-12-21T01:26:12.275148+00:00"} -->

<!-- re-report {"iteration": 2783, "iteration_id": "Iteration2783", "cycle_id": "RE-C614", "outcome": "completed", "body_sha256": "6948231c3cc45598cb07bc3aba8568c1aa221de70fb5e4d838d3c5291f18bb22"} -->
## Iteration2783 (RE-C614 r1/G3): two native wear checks on one dword-8 load

- Native session (disposable runtime, standing operator authorization): loaded
  runs/re-2782/crafted-dword8.sav and crafted-dword9.sav, captured the character
  sheet, then menu-saved each load and read the written save back as RAW ordered
  groups.
- dword 8 sheet: con 12, dex 20, int 11, AC 12, LIFE 67, resists 22/19/17,
  weight 48.2/46.2 - pixel-identical (3c13d23a) to the retained
  ac_con_remeasure con8 frame. dword 9: con 13, dex 22, int 11, AC 13, LIFE 71,
  resists 28/25/25 - identical to the con9 frame (f84d8753).
- dword 8 written save (raw groups): 297 in the backpack, 381 worn, 9/125
  (runs/re-2783/resave-dword8.sav 68a0f74f), reproduced in two loads and equal to
  the retained 5516-slot16 record. dword 9: none relocated, 10/124
  (resave-dword9.sav 02999343).
- Conclusion: one load carries two different native checks. Sheet effects use
  tail[10] + level//4 (297 kept, 381 dropped at displayed 12); the group packer
  uses the explicit template constitution requirement (297 needs 13 -> dropped,
  381 needs 12 -> kept). The requirement rule also fits the dword-7 and dword-9
  file readouts.
- Port: hero_card._group_gated_worn_mods implemented and used by
  save_reader._relocate_wear_gate (previously the effect rule). The sheet-effect
  gate is unchanged. The saved owner-item view now says "effect rows excluded at
  load" instead of the disproven "not worn at load". ac_con's worn_297/worn_381
  fields carry an in-place correction as effect inferences.
- Checks: test_save_corpus 25 OK (floor raised 23 -> 25), saved_gate exclusion
  1 OK, test_hero_card 17 OK, test_effect_rows, test_wear_resource_contract,
  test_training_tryon OK, validator 3849 files / 0 failures. Two pre-existing red
  tests in test_save_editor fail identically with the old relocation logic and
  are unrelated.
- Open: exact trigger times of both checks inside load; whether the group check
  tests requirement stats other than constitution; the dword-8 weight is over
  capacity (48.2/46.2) - unproven correlation.
- evidence/rl5-c614-same-load-two-checks-20261221.json,
  tests/fixtures/dword8_same_load_wear.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2784, "iteration_id": "Iteration2784", "cycle_id": "RE-C614", "started_utc": "2026-12-21T01:59:40.025386+00:00"} -->

<!-- re-report {"iteration": 2784, "iteration_id": "Iteration2784", "cycle_id": "RE-C614", "outcome": "completed", "body_sha256": "f2b9adc1ee4167fd62104b457dacce87bc58e854608beb2b37f3a71c104a83b0"} -->
## Iteration2784 (RE-C614 r1/G3): dword-7 control and attention scope

- Native session: loaded runs/re-2782/crafted-dword7.sav, captured the sheet,
  menu-saved and read the written save as RAW groups; then loaded a dword-9 save
  with sheet attention 0 and repeated the readout.
- dword 7 sheet: con 11, dex 20, int 9, AC 12, LIFE 63, resists 12/12/11; the
  retained con7 frame differs only in 7 corner pixels. Written save: both
  297/381 in the backpack, 8/126 (ef704a71) - equal to the retained 5516
  dword-7 capture.
- With Iteration2783 this completes the triple for both readouts. Effects keep an
  item iff displayed con >= tail[10] + level//4; groups keep it iff displayed con
  >= template constitution requirement (297: 13, 381: 12). Both rules fit all
  three loads exactly.
- Attention probe: displayed attention 1 (below 297's attention requirement 10),
  con 13 - nothing relocated (10/124, f1fd5577). The group check did not act on
  attention in this measured case.
- Fixture extended (dword7, attention_probe); the test pins dword-7 for both
  checks and the attention boundary. test_save_corpus 25 OK.
- Open: other requirement stats unmeasured; trigger time inside load still
  unestablished.
- evidence/rl5-c614-d7-and-attention-scope-20261221.json.
<!-- /re-report -->
