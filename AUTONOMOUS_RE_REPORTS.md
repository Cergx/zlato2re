<!-- re-reports {"cycle_id":"RE-C641","revision":2,"review_baseline":2931,"N":6} -->

# Active autonomous RE iteration reports

<!-- re-start {"iteration": 2928, "iteration_id": "Iteration2928", "cycle_id": "RE-C641", "started_utc": "2026-12-21T16:37:52.165110+00:00"} -->

<!-- re-report {"iteration": 2928, "iteration_id": "Iteration2928", "cycle_id": "RE-C641", "outcome": "partial", "body_sha256": "44fd7102898bddc51c2f339f851d7789d670e0db49d61a6476595e516784d7f7"} -->
Saved worn 0x14 rows dumped from four fixture saves: every worn accessory row (refs 233, 6, 236, 76) has packed = 0 and no flags bit 0x08; row_applicable gives identical verdicts at levels 1/4/10/15/18/19/20. The only refusals are ref 76 rows with flags 0x44, refused at EVERY level by the condition bit 0x04. So the level-range gate never fires on worn rows - the level-dependent worn-effect difference must be the group/requirement gate (_gated_worn_mods/_group_gated_worn_mods, where the port-only 'word + level // 4' lives at hero_card.py:185,262). Next: read that gate and hand-compute L1/L4/L20 with exact _displayed_con. Limits: four fixture saves; no port change. evidence/rl5-c641-saved-worn-rows-dump-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2929, "iteration_id": "Iteration2929", "cycle_id": "RE-C641", "started_utc": "2026-12-21T16:39:47.717218+00:00"} -->

<!-- re-report {"iteration": 2929, "iteration_id": "Iteration2929", "cycle_id": "RE-C641", "outcome": "partial", "body_sha256": "7f3c9f10f2eded0841aa8a7a01914f291712ab309923e6a32614c0d83fb11469"} -->
The port-only con-gate term 'word + level // 4' is not decision-relevant on the retained L20 fixtures and points the wrong way where it could matter: in rl5-viewer-slot1.sav and ilon-turn-slot1.sav (level 20, sheet con 11, displayed con 15) clothing refs 297 (word 7) and 381 (word 8) pass at every level 1..20 (margins 8/7 vs max term 5). The term can only flip a verdict at low levels, and there it RAISES the requirement (drops more) - opposite to the L4 divergence where the port keeps records the game drops. So it is unlikely to be the L4 defect. Next: a low-level save for the L4 hand computation, else the group requirement path. Limits: only L20 fixtures; no port change. evidence/rl5-c641-con-gate-level-term-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2930, "iteration_id": "Iteration2930", "cycle_id": "RE-C641", "started_utc": "2026-12-21T16:41:11.603153+00:00"} -->

<!-- re-report {"iteration": 2930, "iteration_id": "Iteration2930", "cycle_id": "RE-C641", "outcome": "partial", "body_sha256": "eb50f26fa2ff92e41ce9d9cdbc09b454c31595c536d2da6d9a49b6e4c7a7ae58"} -->
Group-gate margins computed: the group gate has NO level term, so a level-dependent divergence needs the sheet stats to differ by level. At L20 worn refs pass (265: 9<=13, 702: 13<=22, 297: 13<=15 margin 2, 381: 12<=15 margin 3); the retained level sweep shows displayed con 13 at L1, where 297 sits at exactly margin 0. The con-gate level term stays inert for these margins. Missing input: a native low-level save with the worn set - XP edits cannot produce it because stored stats are not recomputed from level. Limits: the sweep was a different setup, used as orientation only; no port change. evidence/rl5-c641-group-gate-margins-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2931, "iteration_id": "Iteration2931", "cycle_id": "RE-C641", "started_utc": "2026-12-21T16:43:02.038385+00:00"} -->

<!-- re-report {"iteration": 2931, "iteration_id": "Iteration2931", "cycle_id": "RE-C641", "outcome": "partial", "body_sha256": "75cb49df7ca913da2b1dab1262aa274f19f33d6afa4a7fdd4f403f52f9443ae3"} -->
Parking decision: item templates carry NO level bracket field - load_item_stats(76) exposes only header, requirements, con_requirement_word (3), dex_requirement, damage, ap_cost, price, weight and template_mods. The level brackets cannot come from template metadata, and a bounded search found no retained L4 hero-sheet capture - without a native low-level save the L4 hand-computation is not possible from retained data. Park the L4 bracket explanation with the bound margins (modifier predicate exonerated, con-gate level term inert, group gate level-free); the next stage is the r1 review at this boundary. Limits: fd depth 2; no port change. evidence/rl5-c641-no-template-bracket-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2932, "iteration_id": "Iteration2932", "cycle_id": "RE-C641", "started_utc": "2026-12-21T16:47:50.666797+00:00"} -->

<!-- re-report {"iteration": 2932, "iteration_id": "Iteration2932", "cycle_id": "RE-C641", "outcome": "partial", "body_sha256": "41dfc451f3ed548ec4c096260f515dafa75a6d635f2a1332f4aa742958c48b6b"} -->
The L4 divergence measured exactly on runs/re-2801-crafted-level4.sav: the native L4 sheet (8,8,20,13,9,7,11) equals the raw BT_HERO stats - the native applies ZERO worn rows at L4 - while the port's effective_stats gives (8,10,20,14,9,9,11): con +2, int +1, luck +2. All three ported gates PASS at L4 (no clothing worn; group 702 need 13 vs displayed 20; no saved row flips with level, packed=0, no flag 0x08). So the native exclusion is not any gate the port models. Lead: the item level bracket bound earlier ([5,10] for 6, 19 for 76, 20 for 297/381), storage location unknown. Next: locate the bracket storage. Limits: native sheet values quoted from the reviewer's 2801 read; no port change. evidence/rl5-c641-l4-native-zero-worn-rows-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2933, "iteration_id": "Iteration2933", "cycle_id": "RE-C641", "started_utc": "2026-12-21T16:49:54.259580+00:00"} -->

<!-- re-report {"iteration": 2933, "iteration_id": "Iteration2933", "cycle_id": "RE-C641", "outcome": "partial", "body_sha256": "142492c8a6e1e0e474f01120bf5eed0a37ece1723be5e175a661fe19b7940097"} -->
Template requirement words props[10..17] dumped for 10 worn/known items: props[10] = con_requirement_word (76: 3) and props[14] = the group-gate con requirement (297: 13, 381: 12 - matches _group_requirement). A 'props[11] = required level' hypothesis does NOT explain the L4 zero-application: 702 has props[11] = 1 yet its +4 str row is absent from the native L4 sheet (native str 8 = base). So the L4 exclusion is not a per-item level-requirement word; remaining shape: container-level refusal (any failing record drops the whole worn set) or another owner property. Next: test the container shape with a crafted save having exactly one failing and one passing accessory. Limits: 10 templates; no port change. evidence/rl5-c641-prop-words-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2934, "iteration_id": "Iteration2934", "cycle_id": "RE-C641", "started_utc": "2026-12-21T16:52:04.524842+00:00"} -->

<!-- re-report {"iteration": 2934, "iteration_id": "Iteration2934", "cycle_id": "RE-C641", "outcome": "partial", "body_sha256": "cebb725f0d5143b198320551fdef375595e41adf8a58a76c953851c4df8f73a8"} -->
Owner-header zebra L4 vs L20 is contaminated: the L20 fixture carries runtime heap-pointer values in the record header (word 1 and words 21-41 differ on every record), while the crafted L4 save is a disk image with small integers there - origins differ, so header words are not comparable across them and no level-correlated field is established. Next: a disk-origin L20 save (same writer as the crafted one) for a clean zebra, or a crafted save with one failing + one passing accessory for the container-refusal question. Limits: no native probe; no port change. evidence/rl5-c641-header-zebra-contaminated-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2935, "iteration_id": "Iteration2935", "cycle_id": "RE-C641", "started_utc": "2026-12-21T16:53:19.993309+00:00"} -->

<!-- re-report {"iteration": 2935, "iteration_id": "Iteration2935", "cycle_id": "RE-C641", "outcome": "partial", "body_sha256": "8514bb35bfcaf597483e57f5a5ce094e43855d9d984bcaff698b36a2dc129d4b"} -->
No clean disk-origin comparison save exists: the two native disk saves are level 1 with an EMPTY worn set, and the L20 fixture is runtime-origin (heap pointers in the record header). The crafted L4 save's header words beyond the port-read fields are not clean integers either (0x02020202-style repeated bytes) - the owner-record layout is opaque to the port (it reads only off+8 kind, off+0xa8 reference, extras row block). Next: bind the record layout, or prepare the one native discriminator (crafted save with one failing + one passing accessory + preregistration) allowed for a surviving material rival. Limits: header semantics unbound; no port change. evidence/rl5-c641-no-clean-comparison-save-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2936, "iteration_id": "Iteration2936", "cycle_id": "RE-C641", "started_utc": "2026-12-21T16:54:48.511745+00:00"} -->

<!-- re-report {"iteration": 2936, "iteration_id": "Iteration2936", "cycle_id": "RE-C641", "outcome": "partial", "body_sha256": "dee1675e2a5599131c94b8f15b06da97fc07f731d5afd7407ccf6f9e6df2b7ba"} -->
Pre-registered native discriminator prepared (NOT run) for the L4 whole-worn exclusion. Variants crafted from runs/re-2801-crafted-level4.sav with NativeSave.move_item, verified by re-read: v1-only-702 (worn [702]), v2-only-76 (worn [76]), v3-702-76 (worn [76, 702]). Port predictions (effective_stats): v1 = base; v2 = luck +2; v3 = same as v2. Decision table pre-registered: native v2 luck 9 + v3 luck 7 -> container poisoning (H2); v3 luck 9 -> per-item (H1); v2 base -> 76 alone ineligible at L4. Next: one native load per variant and decide by the table, never by eyeballing. Limits: offline prep only; no port change. evidence/rl5-c641-preregistered-l4-discriminator-20261221.json.
<!-- /re-report -->
