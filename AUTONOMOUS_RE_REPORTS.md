<!-- re-reports {"cycle_id":"RE-C602","revision":3,"baseline_iteration":2753,"review_baseline":2758,"N":5} -->

# Active autonomous RE iteration reports

<!-- re-start {"iteration": 2754, "iteration_id": "Iteration2754", "cycle_id": "RE-C602", "started_utc": "2026-12-20T15:57:26.934661+00:00"} -->

<!-- re-report {"iteration": 2754, "iteration_id": "Iteration2754", "cycle_id": "RE-C602", "outcome": "completed", "body_sha256": "383a632deea0057084261d27af07fa2461368221978a5a92395d8543d0ceba30"} -->
## Iteration2754 (RE-C602 r1/G4): the shot result stays readable through the NPC response

- RED first at 1280x720: after the hero shot the first NPC stage details held only the wait text and the wear detail - `hero attack vs ilon: hit 20 (LIFE 79, AP 0)` was gone - and every later stage replaced it too.
- Fix: `SkirmishUI._retain_shot` keeps the last publication carrying a hero attack line; `_show` appends it to later details and `_show_wait` includes it. A new shot replaces it; it is cleared when the response finishes or Training ends.
- GREEN at 1280x720 and 1440x1040 for all eight button/LMB busy/quiet runs: every recorded NPC stage (approach, decide, walking, hit, finish) carries the shot line in the details while the compact line stays the stage's own; the finish status still contains it; the variants' final model, NPC events and transition counts are unchanged.
- turn_feedback 1 OK (145 s), test_skirmish_ui 18 OK, test_training_walk 94 OK. evidence/rl5-shot-retained-through-npc-response-20261220.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2755, "iteration_id": "Iteration2755", "cycle_id": "RE-C602", "started_utc": "2026-12-20T16:20:05.710743+00:00"} -->

<!-- re-report {"iteration": 2755, "iteration_id": "Iteration2755", "cycle_id": "RE-C602", "outcome": "completed", "body_sha256": "f632636f497ae9af967df543129f5ccfb3c4d9bf450b45fc1eac7a827148f7a5"} -->
## Iteration2755 (RE-C602 r1/G4): the busy NPC label names the possible end

- Start recorded LATE after the work (counted normally, no new number); the repeated late-start process defect is the session's own lesson, not a product defect.
- The busy refusal during an NPC turn now reads `... it may end the battle - control returns to the hero only if it does not` instead of the unconditional promise.
- Non-lethal (both sizes): the conditional label is shown and the response still returns the hero in round 3. Lethal (the clocked death route, both sizes): with hero LIFE 11 before the killing packet the same busy attempt shows it; the held `hero down ... restored` result and the single automatic restore stay.
- The matched busy/quiet cross-variant assertions of the same run (final model incl. positions and both RNG states, ordered NPC events, transition counts) remain equal - plan item 4 at the sample level.
- turn_feedback 1 OK (145 s), hero_death 1 OK (14 s), test_skirmish_ui 18 OK. evidence/rl5-busy-label-conditional-20261220.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2756, "iteration_id": "Iteration2756", "cycle_id": "RE-C602", "started_utc": "2026-12-20T16:33:01.734630+00:00"} -->

<!-- re-report {"iteration": 2756, "iteration_id": "Iteration2756", "cycle_id": "RE-C602", "outcome": "completed", "body_sha256": "73e80a22b604cd1b6081f41a7f15e9105a55cdc9ae9d900c3ffe73db852c0a30"} -->
## Iteration2756 (RE-C602 r2/G4): every reachable spellbook entry checked as itself

- New hidden test `test_training_per_entry_cast_chain` at 1280x720 and 1440x1040: the loaded save's ordered entries `[dark_boiling_blood, dark_control_last, elem_brick_wall]` and no selector rows in the cast control's subtree (recorded absence, not assumed).
- Entry 1 as the first cast of a fresh session executes exactly its own projection (13 EP/20 AP, LIFE 80->60, index 0->1, mirror and line). Entry 2 is an explicit `unaffordable` refusal (53 EP/30 AP) with pools, LIFE, mirror, index, `rng` and `arm_rng` unchanged. Entry 3 is unreachable (the index stays 1) although executable from the initial pools (5 EP/10 AP) - a real boundary because no selector exists.
- Limit: PORT_ONLY draw-0 projection sharing `resolve_entry_cast`; one admitted save fixture; the unreached entry is recorded, not executed.
- per_entry_cast_chain 1 OK (6 s). evidence/rl5-per-entry-cast-chain-20261220.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2757, "iteration_id": "Iteration2757", "cycle_id": "RE-C602", "started_utc": "2026-12-20T16:37:49.341380+00:00"} -->

<!-- re-report {"iteration": 2757, "iteration_id": "Iteration2757", "cycle_id": "RE-C602", "outcome": "completed", "body_sha256": "7d01c036c6dc8cb7fe7c0248f3c6d471402a0ad6c309eef8264537a0802e5771"} -->
## Iteration2757 (RE-C602 r2/G4): the executed entry changes only its projected fields

- New hidden test `test_training_entry_cast_isolation` at 1280x720 and 1440x1040: ten idle ticks leave the full sample unchanged; the executed `dark_boiling_blood` cast changes exactly pools [50,38]->[37,18], LIFE 80->60, mirror (60,37,18) and index 0->1, with owner, round, positions, hero cell, pending work, alive, `rng` and `arm_rng` equal.
- During the following NPC turn a Cast attempt on the still-admitted entry is refused with the choice kept and the complete sample unchanged; the NPC turn completes normally (5 ordered events, not cancelled, hero back in round 2) and the busy run's returned sample, ordered events and turn summary equal the quiet run.
- Limit: PORT_ONLY value-level sampling; the matched control omits only the busy attempt - a run without the executed cast diverges in AP/turn structure, so it is not a valid control and the cast's isolation is proven by the consecutive samples around it.
- entry_cast_isolation 1 OK (22 s). evidence/rl5-entry-cast-isolation-20261220.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2758, "iteration_id": "Iteration2758", "cycle_id": "RE-C602", "started_utc": "2026-12-20T16:41:15.452428+00:00"} -->

<!-- re-report {"iteration": 2758, "iteration_id": "Iteration2758", "cycle_id": "RE-C602", "outcome": "completed", "body_sha256": "316498176ea49e063199ce8da52aac0d1b2ed95a865ae374af4615a88af996f7"} -->
## Iteration2758 (RE-C602 r2/G4): the busy cast on the admitted entry changes nothing

- Correction of 2757: its busy attempt ran at index 1 (the refused entry). Here the attempt runs during an NPC turn at index 0, while the first entry's own projection is admitted.
- At 1280x720 and 1440x1040 the callback-entry label is `Demo cast refused: NPC turn in progress - no cast was made, the spellbook choice is kept`, and the full sample (pools, LIFE, alive, mirror, index, round, current, positions, cell, pending, `rng`, `arm_rng`) is equal before and after the synchronous refusal. The NPC turn completes normally (5 ordered events, not cancelled, hero back in round 2) and the busy run's returned sample, ordered events and turn summary equal the quiet run.
- A tick after the callback can repaint the NPC stage over the refusal (observed at 1280x720, not at 1440x1040), so the refusal is read at callback entry. After the return the executed cast still changes only pools/LIFE/mirror/index.
- entry_cast_isolation 1 OK (22 s). evidence/rl5-admitted-entry-busy-isolation-20261220.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2759, "iteration_id": "Iteration2759", "cycle_id": "RE-C602", "started_utc": "2026-12-20T16:55:41.942116+00:00"} -->

<!-- re-report {"iteration": 2759, "iteration_id": "Iteration2759", "cycle_id": "RE-C602", "outcome": "completed", "body_sha256": "94c5752c8c040f0631a75168a30b0ceabf0b0daf4fca2272ca3c688847de6438"} -->
## Iteration2759 (RE-C602 r3/G4): a real spellbook selector

- Product: the cast control gains a Listbox listing the loaded save's ordered known entries; its bound `<<ListboxSelect>>` sets the pending cast index, and the selection re-syncs at construction, after a save load, on a Training toggle and after every cast attempt. A refused cast does not move it; an admitted one advances it.
- At 1280x720 and 1440x1040: one selector with values equal to the three entries, initial selection [0]. Entry 1 executes ([50,38]->[37,18], LIFE 80->60, selection [1]); entry 2 is refused `unaffordable` with the full sample unchanged and selection [1]; entry 3 selected directly executes ([37,18]->[32,8], LIFE delta 0, selection wraps to [0]); Training off/on restarts at [0].
- The 2756 assertion of selector absence is replaced by the actual values - new behavior, not a weakened check.
- per_entry_cast_chain 1 OK (6 s), 6 cast tests OK (79 s), 2 feedback tests OK (159 s), test_skirmish_ui 18 OK. evidence/rl5-spellbook-selector-20261220.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2760, "iteration_id": "Iteration2760", "cycle_id": "RE-C602", "started_utc": "2026-12-20T17:07:31.848902+00:00"} -->

<!-- re-report {"iteration": 2760, "iteration_id": "Iteration2760", "cycle_id": "RE-C602", "outcome": "completed", "body_sha256": "8ab7774f2bb19d2ee0633d29385f91ac461fe8159cbb48d781e0db86526ea0c3"} -->
## Iteration2760 (RE-C602 r3/G4): selected-entry busy refusal and isolation

- Start recorded LATE after the work (counted normally); third late start in the session (2753, 2755, 2760) - a repeated process defect.
- During an NPC turn entry 3 (`elem_brick_wall`) is selected through the selector's registered event while its projection admits a cast: the Cast refusal at callback entry keeps the selection on [2] and leaves the complete sample unchanged; the NPC turn completes normally (5 ordered events, not cancelled, hero round 2) and the busy run's returned sample, ordered events and turn summary equal the quiet run.
- Afterwards entry 1 is selected and cast: idle ticks are inert, and the cast changes only pools [50,38]->[37,18], LIFE 35->26, mirror and index, with owner, round, positions, cell, pending, alive, `rng` and `arm_rng` equal.
- Limit: no valid no-cast control exists (a run without the executed cast diverges in AP/turn structure); recorded instead of forcing one. PORT_ONLY value-level sampling.
- entry_cast_isolation 1 OK (22 s). evidence/rl5-selected-busy-and-isolation-20261220.json.
<!-- /re-report -->
