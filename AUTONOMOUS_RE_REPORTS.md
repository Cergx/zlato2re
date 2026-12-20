<!-- re-reports {"cycle_id":"RE-C600","revision":4,"baseline_iteration":2733,"review_baseline":2742,"N":1} -->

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

<!-- re-start {"iteration": 2735, "iteration_id": "Iteration2735", "cycle_id": "RE-C600", "started_utc": "2026-12-20T10:47:57.994381+00:00"} -->

<!-- re-report {"iteration": 2735, "iteration_id": "Iteration2735", "cycle_id": "RE-C600", "outcome": "completed", "body_sha256": "4374a90255198dde5292e8d9540a8cfe47da6df4015c466dd0e185f0da7a7799"} -->
## Iteration2735 (RE-C600 r1/G4): two turns of feedback at both sizes

- The joined viewer test now runs at 1280x720 and 1440x1040: last-AP shot, refusals during the presentation (the label keeps turn=hero, Ilon LIFE, AP 0 and the details keep the shot outcome, each with a wait reason), the stepped NPC response with refusals naming the NPC side, the return to round 2, a second Attack-button shot with AP left (AP 38->26, ammo 728->727) and an explicit End turn through the next response.
- In this seeded run the second NPC response is lethal: the held result names the hero down and the automatic pre-training restore, Training is off, and a fresh Training accepts and executes an order - the defeat branch is asserted distinctly, not treated as a normal handover.
- Boundary recorded honestly: the visible-body left-click/preview-off route is not in this longer sequence (its body point has no settled camera snapshot, `_lmb_available` asserts camera None); the dedicated last-AP test already covers that shot at both sizes.
- tests/test_skirmish_viewer_path.py full 70 OK (541 s). Test-only change; evidence/rl5-turn-feedback-two-sizes-20261220.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2736, "iteration_id": "Iteration2736", "cycle_id": "RE-C600", "started_utc": "2026-12-20T11:00:55.529244+00:00"} -->

<!-- re-report {"iteration": 2736, "iteration_id": "Iteration2736", "cycle_id": "RE-C600", "outcome": "completed", "body_sha256": "7dcbc70ef93cf71ea0d44a9378ce3e047d0823c6d2c9f75c1b51179b0e6af082"} -->
## Iteration2736 (RE-C600 r1/G4): a refusal changes only the feedback

- The joined viewer test now runs the same sequence twice per size (1280x720, 1440x1040): once with refused Attack/End turn/order attempts during the shot presentation and the NPC response, once quiet. The outcomes are asserted equal: the final model (round, current, AP, both LIFE, ammo, positions, both RNG getstates), the NPC turn's executed events and the transition counts (one NPC turn, two hero attacks).
- So a refusal adds no roll, no debit, no turn and no duplicate presentation - it changes the feedback text only. The earlier preservation checks stay.
- tests/test_skirmish_viewer_path.py full 70 OK (568 s). Test-only; evidence/rl5-busy-refusal-feedback-only-20261220.json.
- Limit kept: the seeded run reaches the lethal second response in both variants; the surviving-hero second return is still not exercised.
<!-- /re-report -->

<!-- re-start {"iteration": 2737, "iteration_id": "Iteration2737", "cycle_id": "RE-C600", "started_utc": "2026-12-20T11:22:57.337291+00:00"} -->

<!-- re-report {"iteration": 2737, "iteration_id": "Iteration2737", "cycle_id": "RE-C600", "outcome": "completed", "body_sha256": "79f635b7151c4456b7dbd2b1113a8f845757f1338c1ce6fe78b886259c976aea"} -->
## Iteration2737 (RE-C600 r2/G4): the joined sequence on both input routes

- The joined viewer test runs the Attack-button route at 1280x720 and 1440x1040 and the visible-body left-click route at 1280x720 (the dedicated last-AP test's proven case), each busy and quiet.
- The LMB route works once the driver initializes the camera observer (`ctx['movement']`): the harness records a compose snapshot's camera only for a known movement object - the cause the review named for the earlier omission.
- Across all four variants the final model (round/current/AP/LIFE/ammo/positions/both RNG states), the NPC executed events and the transition counts (one NPC turn, two hero attacks) equal the busy button run: the input route and the refusals change nothing in the model.
- Limits kept: the second shot stays the Attack button in both routes; the seeded run reaches the lethal second response, so the surviving-hero second handback is not exercised; exactly-once presentation rests on the transition counts, not a frame-level journal.
- tests/test_skirmish_viewer_path.py full 70 OK (598 s). evidence/rl5-joined-routes-both-sizes-20261220.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2738, "iteration_id": "Iteration2738", "cycle_id": "RE-C600", "started_utc": "2026-12-20T11:41:01.853961+00:00"} -->

<!-- re-report {"iteration": 2738, "iteration_id": "Iteration2738", "cycle_id": "RE-C600", "outcome": "completed", "body_sha256": "59d3aa1a669f04fae2244e9bd93d7a79ad6e51342704d80cd5d2156eae86277c"} -->
## Iteration2738 (RE-C600 r2/G4): frame-level exactly-once presentation

- Start recorded LATE after the work (counted normally, no new iteration number).
- The joined test now journals every Tk update of the last-AP shot presentation and of the NPC response: the presented shot columns and the NPC walker's step counts are asserted monotone with each value in one contiguous run - no value reappears after a later one, so no duplicate presentation and no rewind - in the busy and quiet button runs at both sizes and the busy and quiet left-click runs at 1280x720.
- Limit recorded: the journal samples after each update, so a frame re-shown between two samples of the same value is not separable; the criterion is value-level exactly-once. The surviving-hero second handback is still not exercised.
- tests/test_skirmish_viewer_path.py -k turn_feedback 1 OK (91 s). Test-only; evidence/rl5-exactly-once-presentation-20261220.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2739, "iteration_id": "Iteration2739", "cycle_id": "RE-C600", "started_utc": "2026-12-20T11:45:37.929102+00:00"} -->

<!-- re-report {"iteration": 2739, "iteration_id": "Iteration2739", "cycle_id": "RE-C600", "outcome": "completed", "body_sha256": "43e82b26efe13e969ac10ccd86e8c8afc33aa6b75c55a6afcff01758b51f79d5"} -->
## Iteration2739 (RE-C600 r2/G4): the second handback with a surviving hero

- Before the second NPC response the hero steps away with an ordinary ground order (first reachable of (55,95), (90,70), (55,70); AP recorded before/after). The NPC turn ends without a lethal hit, control returns in round 3 (turn=hero, 'control returned'), and the next ground order is accepted and executed - the post-walk cell differs from the return cell.
- The busy/quiet and button/LMB variants still match on the final model, NPC events and transition counts. No state seeding was used.
- Limit: the retreat cell is chosen by trial from a fixed list, not by a native rule; the defeat branch is no longer reached here (covered by the existing death tests). No product defect found or fixed.
- tests/test_skirmish_viewer_path.py -k turn_feedback 1 OK (115 s). evidence/rl5-second-handback-surviving-hero-20261220.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2740, "iteration_id": "Iteration2740", "cycle_id": "RE-C600", "started_utc": "2026-12-20T11:53:02.607956+00:00"} -->

<!-- re-report {"iteration": 2740, "iteration_id": "Iteration2740", "cycle_id": "RE-C600", "outcome": "completed", "body_sha256": "ff78853a70888639b18d11f6f647fd0f404a7f28b8078aef78d94386a27b1d5a"} -->
## Iteration2740 (RE-C600 r3/G4): the complete route matrix

- At 1280x720 and 1440x1040: the Attack-button route WITH --training-route-preview and the visible-body left-click route WITHOUT it, busy and quiet - eight hidden runs.
- The LMB route now fires BOTH shots by clicking the body reacquired from the settled installed image (second_shot route lmb, gap none); the previous button fallback is gone.
- All runs equal the busy button run on the final model (incl. both RNG states), NPC executed events and transition counts.
- Limit: the retreat before the second response still exhausts AP (26 -> 0); the explicit End turn with AP left is r3 item 3.
- tests/test_skirmish_viewer_path.py -k turn_feedback 1 OK (155 s). evidence/rl5-route-matrix-complete-20261220.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2741, "iteration_id": "Iteration2741", "cycle_id": "RE-C600", "started_utc": "2026-12-20T12:06:29.215447+00:00"} -->

<!-- re-report {"iteration": 2741, "iteration_id": "Iteration2741", "cycle_id": "RE-C600", "outcome": "completed", "body_sha256": "da061ce5ff2c834573ca44beb7ef0a1f93ff4bdc261d52bdd3e222e51b06d7a7"} -->
## Iteration2741 (RE-C600 r3/G4): an AP-zero leaving turn is named

- RED first: after the last-AP shot the installed line read 'turn=hero ... AP 0' with no sign that the turn is leaving - the same form as a playable turn.
- Fix: `SkirmishUI._handover_pending` from live admission only (hero current, AP zero, battle not over) and both model-line publications append ' | handover pending'. The note is absent on the returned round-2 turn (AP 38) and on the AP-left shot (AP 26). Text only - no rule, cost, turn or RNG change.
- The joined viewer test asserts the note and its absence; test_skirmish_ui 18 OK, test_training_walk 94 OK, turn_feedback 1 OK. evidence/rl5-handover-pending-note-20261220.json.
- Remaining r3 item: explicit End turn with AP left and a surviving hero (item 3).
<!-- /re-report -->

<!-- re-start {"iteration": 2742, "iteration_id": "Iteration2742", "cycle_id": "RE-C600", "started_utc": "2026-12-20T12:19:33.508870+00:00"} -->

<!-- re-report {"iteration": 2742, "iteration_id": "Iteration2742", "cycle_id": "RE-C600", "outcome": "completed", "body_sha256": "ed12c95c40a871ae4ca9667129832067b95a25969aee974d3bf88532e665134a"} -->
## Iteration2742 (RE-C600 r3/G4): End turn with AP left admitted

- After the round-2 shot with AP left the hero retreats toward the observed stop: requested (64,78) settled exactly, AP 26 -> 6. Earlier shorter retreats (2 and 4 cells) settled with more AP but stayed inside the NPC's reach and the response was lethal; they are recorded by the candidate order.
- Settled state before ONE End turn invocation: living hero, AP 6, no attack, no NPC turn, no walk, no handover note. The state right after the invocation is captured before the next tick; the following response is a NEW turn object (id differs from the first response) - attributable to that command - and ends with a living hero in round 3 ('control returned'); the next order is accepted and executed.
- tests/test_skirmish_viewer_path.py -k turn_feedback 1 OK (144 s). evidence/rl5-end-turn-ap-left-admitted-20261220.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2743, "iteration_id": "Iteration2743", "cycle_id": "RE-C600", "started_utc": "2026-12-20T12:26:56.583073+00:00"} -->

<!-- re-report {"iteration": 2743, "iteration_id": "Iteration2743", "cycle_id": "RE-C600", "outcome": "completed", "body_sha256": "803dd91959b34efad277b46c96271152c91de67e8da8127a305603e93dcd577e"} -->
## Iteration2743 (RE-C600 r4/G4): exactly one order after the return

- After the living round-3 return ONE ground click is accepted and the walk_command journal of every following update is exactly one contiguous True run from the first sample to the settled end - no restart, no duplicate order - and the hero's cell after the walk differs from the return cell.
- End turn admission was captured immediately after the invocation (before the next NPC tick); the run is attributed to it by a new turn object (2742).
- Holds in the busy and quiet runs of both routes at both sizes, which stay equal on the final model (including both RNG getstates), the NPC executed events and the transition counts.
- tests/test_skirmish_viewer_path.py -k turn_feedback 1 OK (144 s). evidence/rl5-single-order-after-return-20261220.json.
- This is the cycle's tenth start: RE-C600 must now be closed honestly rather than extended again.
<!-- /re-report -->
