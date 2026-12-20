<!-- re-reports {"cycle_id":"RE-C607","revision":2,"review_baseline":2767,"N":6} -->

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
