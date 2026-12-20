<!-- re-reports {"cycle_id":"RE-C607","revision":1,"review_baseline":2766,"N":6} -->

# Active autonomous RE iteration reports

<!-- re-start {"iteration": 2767, "iteration_id": "Iteration2767", "cycle_id": "RE-C607", "started_utc": "2026-12-20T19:23:04.938063+00:00"} -->

<!-- re-report {"iteration": 2767, "iteration_id": "Iteration2767", "cycle_id": "RE-C607", "outcome": "completed", "body_sha256": "077c5ad8bf38166303a1bc7e860e99fbe4ad80b678c74216a813d66cdb9ed943"} -->
## Iteration2767 (RE-C607 r1/G4): round-2 aging asserted, round-3 live removal a recorded boundary

- Round 2 (after the first NPC response) is now observed and asserted at both sizes: the live record is `(19, 16, 1104, 0x100, -1)`, the provenance list is aligned on `elem_brick_wall`, `demo_cast_effect_totals` is `{19: 16}`, and `combined_effect_totals` equals the direct clocked `hero_card.effect_totals(worn, status_records, phase, hour, minute)` call.
- To reach round 3 alive, a deterministic retreat search ran through the product's own `preview_command` over rings radius 10..3 (416 previews): 149 cells were admitted, every admitted cell was clicked through the registered ground binding, and none started a walk or moved the hero (recorded per row); hero LIFE is 15 after the first response. The round-3 live removal is therefore a recorded boundary; the elapsed-2 removal with the real record stays proven on the ported model and the reader returns `{}` there.
- Training off restores the pre-ON values and on starts empty.
- per_entry_cast_chain 1 OK (13 s). evidence/rl5-live-aging-boundary-20261220.json.
<!-- /re-report -->
