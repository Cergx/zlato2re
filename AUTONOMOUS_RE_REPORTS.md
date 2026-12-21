<!-- re-reports {"cycle_id":"RE-C616","revision":1,"review_baseline":2786,"N":3} -->

# Active autonomous RE iteration reports

<!-- re-start {"iteration": 2787, "iteration_id": "Iteration2787", "cycle_id": "RE-C616", "started_utc": "2026-12-21T02:42:48.502398+00:00"} -->

<!-- re-report {"iteration": 2787, "iteration_id": "Iteration2787", "cycle_id": "RE-C616", "outcome": "completed", "body_sha256": "7153874ca45765b89b6bf08571a3921444e3c552ca1643c912d87598deedc4b4"} -->
## Iteration2787 (RE-C616 r1/G3): wearable class enumeration

- Parsed every .itm member of items.pak through load_item_stats: 1848
  templates, 0 errors (runs/re-2787/class_enumeration.json).
- Worn-observed classes across the base saves: 3, 4, 5, 8, 9, 10, 11, 12,
  14, 15, 16, 17. Requirement words above the sentinel among them:
  attention (3/4/5/11/12/14/16), constitution (11/12/14 - all 40 items),
  dexterity (3: 26 items, 4: 25 items).
- Classes 6 (wisdom/intellect), 7 (strength) and 0-2 carry other >1
  requirements but never appear worn in the corpus.
- Named probe candidates per the plan: class 11 with constitution (the port
  gates only 12/14) and class 3 with dexterity. Only one native load each on
  the demonstrated route.
- No port change yet; the conditional probe and correction are next.
- evidence/rl5-c616-wearable-class-enumeration-20261221.json.
<!-- /re-report -->
