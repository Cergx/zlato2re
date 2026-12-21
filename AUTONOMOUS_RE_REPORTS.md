<!-- re-reports {"cycle_id":"RE-C641","revision":1,"review_baseline":2927,"N":6} -->

# Active autonomous RE iteration reports

<!-- re-start {"iteration": 2928, "iteration_id": "Iteration2928", "cycle_id": "RE-C641", "started_utc": "2026-12-21T16:37:52.165110+00:00"} -->

<!-- re-report {"iteration": 2928, "iteration_id": "Iteration2928", "cycle_id": "RE-C641", "outcome": "partial", "body_sha256": "44fd7102898bddc51c2f339f851d7789d670e0db49d61a6476595e516784d7f7"} -->
Saved worn 0x14 rows dumped from four fixture saves: every worn accessory row (refs 233, 6, 236, 76) has packed = 0 and no flags bit 0x08; row_applicable gives identical verdicts at levels 1/4/10/15/18/19/20. The only refusals are ref 76 rows with flags 0x44, refused at EVERY level by the condition bit 0x04. So the level-range gate never fires on worn rows - the level-dependent worn-effect difference must be the group/requirement gate (_gated_worn_mods/_group_gated_worn_mods, where the port-only 'word + level // 4' lives at hero_card.py:185,262). Next: read that gate and hand-compute L1/L4/L20 with exact _displayed_con. Limits: four fixture saves; no port change. evidence/rl5-c641-saved-worn-rows-dump-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2929, "iteration_id": "Iteration2929", "cycle_id": "RE-C641", "started_utc": "2026-12-21T16:39:47.717218+00:00"} -->

<!-- re-report {"iteration": 2929, "iteration_id": "Iteration2929", "cycle_id": "RE-C641", "outcome": "partial", "body_sha256": "7f3c9f10f2eded0841aa8a7a01914f291712ab309923e6a32614c0d83fb11469"} -->
The port-only con-gate term 'word + level // 4' is not decision-relevant on the retained L20 fixtures and points the wrong way where it could matter: in rl5-viewer-slot1.sav and ilon-turn-slot1.sav (level 20, sheet con 11, displayed con 15) clothing refs 297 (word 7) and 381 (word 8) pass at every level 1..20 (margins 8/7 vs max term 5). The term can only flip a verdict at low levels, and there it RAISES the requirement (drops more) - opposite to the L4 divergence where the port keeps records the game drops. So it is unlikely to be the L4 defect. Next: a low-level save for the L4 hand computation, else the group requirement path. Limits: only L20 fixtures; no port change. evidence/rl5-c641-con-gate-level-term-20261221.json.
<!-- /re-report -->
