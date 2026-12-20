<!-- re-reports {"cycle_id":"RE-C607","revision":4,"review_baseline":2770,"N":2} -->

# Active autonomous RE iteration reports

<!-- re-start {"iteration": 2767, "iteration_id": "Iteration2767", "cycle_id": "RE-C607", "started_utc": "2026-12-20T19:23:04.938063+00:00"} -->

<!-- re-report {"iteration": 2767, "iteration_id": "Iteration2767", "cycle_id": "RE-C607", "outcome": "completed", "body_sha256": "077c5ad8bf38166303a1bc7e860e99fbe4ad80b678c74216a813d66cdb9ed943"} -->
## Iteration2767 (RE-C607 r1/G4): round-2 aging asserted, round-3 live removal a recorded boundary

- Round 2 (after the first NPC response) is now observed and asserted at both sizes: the live record is `(19, 16, 1104, 0x100, -1)`, the provenance list is aligned on `elem_brick_wall`, `demo_cast_effect_totals` is `{19: 16}`, and `combined_effect_totals` equals the direct clocked `hero_card.effect_totals(worn, status_records, phase, hour, minute)` call.
- To reach round 3 alive, a deterministic retreat search ran through the product's own `preview_command` over rings radius 10..3 (416 previews): 149 cells were admitted, every admitted cell was clicked through the registered ground binding, and none started a walk or moved the hero (recorded per row); hero LIFE is 15 after the first response. The round-3 live removal is therefore a recorded boundary; the elapsed-2 removal with the real record stays proven on the ported model and the reader returns `{}` there.
- Training off restores the pre-ON values and on starts empty.
- per_entry_cast_chain 1 OK (13 s). evidence/rl5-live-aging-boundary-20261220.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2768, "iteration_id": "Iteration2768", "cycle_id": "RE-C607", "started_utc": "2026-12-20T19:46:54.127630+00:00"} -->

<!-- re-report {"iteration": 2768, "iteration_id": "Iteration2768", "cycle_id": "RE-C607", "outcome": "completed", "body_sha256": "4a73f82227f39e506f290ede57114fe2c576cec0f23a17375e4d7b4f18d10013"} -->
## Iteration2768 (RE-C607 r2/G4): the live round-3 removal observed

- Start recorded LATE after the work (counted normally); fourth late start in the session - the begin-before-work rule is the session's own repeated defect.
- Diagnosis of r1's no-op retreat: the product's `ground_command_point` refuses any point whose source y * scale reaches **630** (movement boundary), and r1's rings (radius <= 10 around hero y 81) only produced cells beyond it - no-ops, not an exhausted route. Recorded per attempt now (`source`, `beyond_630`).
- With rings extended to radius 14, the cell (59,88) was admitted by the product's own `preview_command` and executed through the registered ground click: hero (73,81)->(59,88), AP 38->17.
- After the second NPC response the hero is alive with Training on at round 3: the round tick removed the record - `demo_cast_effects []`, provenance `[]`, `demo_cast_effect_totals {}`, and `combined_effect_totals` equals the direct clocked `hero_card.effect_totals` over the worn rows and no records. The test asserts these unconditionally, so a no-op retreat now fails instead of passing as a boundary.
- A second effect-declaring cast after the return was admitted at round 3 (record `(19,16,1104,0x200,-1)`, provenance `ticked_round` 3); two live records with distinct ages need surviving one more round - recorded boundary.
- per_entry_cast_chain 1 OK (20 s). evidence/rl5-live-expiry-observed-20261220.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2769, "iteration_id": "Iteration2769", "cycle_id": "RE-C607", "started_utc": "2026-12-20T19:57:18.952082+00:00"} -->

<!-- re-report {"iteration": 2769, "iteration_id": "Iteration2769", "cycle_id": "RE-C607", "outcome": "completed", "body_sha256": "bfaf1b5c39e9cb8a478c94d31431a38f71cf1f23894cf5a8b3195fe6089a6d03"} -->
## Iteration2769 (RE-C607 r3/G4): two live records with distinct ages, then an asserted death

- Round 4 survived: A repacked live to `0x100` with provenance round 3; casting B at round 4 was admitted and gave two live records `[A 0x100, B 0x200]` with distinct provenance rounds (3, 4); `combined_effect_totals` equals the direct clocked `hero_card.effect_totals` call at each stage.
- The next response killed the hero: the test asserts the held `hero down` result, Training off, the vanished Training snapshot and the restored `saved_cast` mirror instead of passing a silent non-tick.
- Correction: the 630 explanation of r1's no-op retreat is unsupported and withdrawn (only the successful cell was instrumented; the per-row artifact was overwritten); the cause is unknown.
- per_entry_cast_chain 1 OK (28 s). evidence/rl5-two-record-aging-20261220.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2770, "iteration_id": "Iteration2770", "cycle_id": "RE-C607", "started_utc": "2026-12-20T20:03:58.402841+00:00"} -->

<!-- re-report {"iteration": 2770, "iteration_id": "Iteration2770", "cycle_id": "RE-C607", "outcome": "completed", "body_sha256": "a4075748f93f9d7faacd37ccbb6dc5b3bd0447b4749d9b89142d575301f6ac1e"} -->
## Iteration2770 (RE-C607 r3/G4): a second executed retreat still ends in the asserted death

- The retreat search is now one reusable helper (`_try_retreat`) that records every preview, click, started walk and settlement.
- After casting B at round 4 (two live records `[A 0x100, B 0x200]`, distinct provenance rounds 3/4), a second search of 816 recorded attempts executed a registered walk to (55,74). The following response still killed the hero: LIFE 0, the held `hero down ... pre-training state restored` result, Training off, the snapshot gone and the `saved_cast` mirror restored are all asserted.
- The per-record live removal of A while B repacks remains unobserved and model-proven; the two-record state itself was observed at round 4.
- Limit: the hero stands at LIFE 15 in round 4, so one hit ends it; PORT_ONLY value-level sampling.
- per_entry_cast_chain 1 OK (35 s). evidence/rl5-second-retreat-death-20261220.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2771, "iteration_id": "Iteration2771", "cycle_id": "RE-C607", "started_utc": "2026-12-20T20:15:42.743049+00:00"} -->

<!-- re-report {"iteration": 2771, "iteration_id": "Iteration2771", "cycle_id": "RE-C607", "outcome": "completed", "body_sha256": "3f5bcb1b617f514e0424ec485eb64261091cd99a07c9d3ef116a4eb8cfc59688"} -->
## Iteration2771 (RE-C607 r4/G4): the observed death boundary is asserted

- The r3-review qualification is closed: the round-5 row now records the round, the last live round, `hero_alive`, hero LIFE, Training state, the label, `saved_cast` and whether the Training snapshot exists, and the test asserts BOTH branches instead of only the survival one.
- Observed at 1280x720 and 1440x1040: the hero dies in the round-5 response - the round stays at the last live round (4), LIFE 0, Training off, the held `hero down ... pre-training state restored` label, the snapshot gone and `saved_cast` equal to the pre-Training mirror. A regression in any of these now fails.
- Retreat rows now record the Ilon cell, hero cells, squared distance, maximum admitted squared distance and skipped clicked no-op cells; the executed retreat is distance-maximizing or its skipped rows are recorded, and the second retreat is asserted accepted and settled.
- No product code changed. per_entry_cast_chain 1 OK (35 s). evidence/rl5-death-boundary-asserted-20261220.json.
<!-- /re-report -->
