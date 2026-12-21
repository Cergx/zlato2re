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

<!-- re-start {"iteration": 2788, "iteration_id": "Iteration2788", "cycle_id": "RE-C616", "started_utc": "2026-12-21T02:46:39.812365+00:00"} -->

<!-- re-report {"iteration": 2788, "iteration_id": "Iteration2788", "cycle_id": "RE-C616", "outcome": "completed", "body_sha256": "6cf55b561954523afe7a522e524951cb5a8191e05d66dc0f3b612bff466585de"} -->
## Iteration2788 (RE-C616 r1/G3): class-11 probe - header 11 is gated too

- Crafted runs/re-2788-crafted-con1.sav (sheet constitution 1, sha 93b6b22f) and
  loaded it natively: sheet displayed constitution 3, LIFE 29, AC 12.
- Menu-save RAW groups (runs/re-2788-resave-con1.sav 648421c9): worn 7
  [233,6,155,702,922,236,76], backpack 127; 265 (header 11, constitution 9) in
  the backpack, 297/381 too, 702 worn at displayed dexterity 20.
- So the group check covers header 11 as well: the port's 12/14 filter was
  incomplete. `_group_requirement` now returns constitution for 11/12/14
  (header 13 unmeasured, ungated, documented).
- Fixture extended (class11_probe); the test pins _group_requirement(265) and
  the port drop set [265, 297, 381] at sheet constitution 1.
- test_save_corpus 25 OK, saved_gate OK, test_hero_card 17 OK.
- evidence/rl5-c616-class11-group-gate-20261221.json.
<!-- /re-report -->
