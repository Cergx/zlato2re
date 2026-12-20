<!-- re-reports {"cycle_id":"RE-C610","revision":1,"review_baseline":2775,"N":6} -->

# Active autonomous RE iteration reports

<!-- re-start {"iteration": 2776, "iteration_id": "Iteration2776", "cycle_id": "RE-C610", "started_utc": "2026-12-20T21:46:21.899942+00:00"} -->

<!-- re-report {"iteration": 2776, "iteration_id": "Iteration2776", "cycle_id": "RE-C610", "outcome": "completed", "body_sha256": "f311776eb11fbefce267d51e2d5136386509d84f42c18a624fbe6f62e16180d1"} -->
## Iteration2776 (RE-C610 r1/G3): worn record modifiers and worn-set totals in the saved view

- The saved owner-item detail now names a selected worn record's effective modifier rows (effect id, short name from `_BONUS_FIELDS` or a numeric fallback, signed amount) using the same `_effective_rows` selection as the stats (template rows for rings/bracelets, saved rows otherwise), and one summary line carries the worn set's totals from exactly one clocked `hero_card.effect_totals(saved_worn_mods, phase, hour, minute)` call.
- Both sizes on a working copy under `runs/`: record 0's rows are exact, record 5 (kind 9, reference 922) says `mods: none`, the summary equals an independent direct call and the ungated call (worn-only rows are not clock-gated on this fixture), the container ordinal binding is independently decoded at every ordinal, and the working copy's sha256 is unchanged.
- Boundary: the saved extra records carry only `(effect, amount)` - no mode field - so no saved mode is shown.
- worn_effect_detail 1 OK (6 s), pair_swap 1 OK, transfer_persists 1 OK, saved_owner 4 OK, test_effect_rows 35 OK, test_hero_card 16 OK. evidence/rl5-worn-effect-detail-20261220.json.
<!-- /re-report -->
