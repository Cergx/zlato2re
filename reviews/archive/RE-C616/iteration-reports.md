<!-- re-reports {"cycle_id":"RE-C616","revision":4,"review_baseline":2794,"N":2} -->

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

<!-- re-start {"iteration": 2789, "iteration_id": "Iteration2789", "cycle_id": "RE-C616", "started_utc": "2026-12-21T02:52:01.462820+00:00"} -->

<!-- re-report {"iteration": 2789, "iteration_id": "Iteration2789", "cycle_id": "RE-C616", "outcome": "completed", "body_sha256": "708b487079cf5e4b1a11b56d10033c0a8e95b8a1a236ed58784b1c5055f01423"} -->
## Iteration2789 (RE-C616 r1/G3): static binding attempt bounded

- Anchored from the BT_HERO chunk magic (Server VA 0x1408ffac, two code xrefs):
  FUN_14031b64 is the save writer (writes every chunk; BT_HERO via FUN_1401e690 +
  FUN_1401e340 on the hero actor), FUN_1403210c a slot loader (record
  deserializer FUN_140588c8).
- The worn owner container +0x109c is serialized whole by FUN_1401e690. The
  writer's call graph contains no requirement check (5 and 2 calls), so the
  dword-8 file split is the in-memory split at save time - consistent with the
  port's load-time relocation. An inlined check is not excluded.
- Not identified: the wear-check routine itself. A seven-offset template
  signature census found 15+ sharing functions (copy/display helpers); neither
  path calls them. Client.dll was not searched in this bounded pass.
- Per the plan's stop rule the trigger-time binding is recorded as a boundary
  for this cycle. No product change, no tests run (nothing changed).
- evidence/rl5-c616-bt-hero-paths-static-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2790, "iteration_id": "Iteration2790", "cycle_id": "RE-C616", "started_utc": "2026-12-21T03:04:49.298195+00:00"} -->

<!-- re-report {"iteration": 2790, "iteration_id": "Iteration2790", "cycle_id": "RE-C616", "outcome": "completed", "body_sha256": "2468f2e44c14ee6c18460b356514279a08efaf32771797a609c860d1f1c72310"} -->
## Iteration2790 (RE-C616 r2/G3): static completion negative in both modules

- Server: across the seven requirement offsets only FUN_14047784 (.inv generation
  parser) has a comparison-shaped multi-offset read; the worn-container +0x109c
  path FUN_1401ec40 is another hero save serializer (FUN_1401d84c at its end).
- Client: the seven-offset signature is shared by hundreds of copy/display
  functions (incl. the stat snapshot FUN_1201b034); the two readers that CMP all
  seven were dumped - FUN_120661cc is an icon renderer, FUN_120ac164 has no
  wear-gate shape.
- No routine comparing a template requirement to a displayed stat and feeding a
  group write was identified; the trigger-time question is carried as a named
  boundary per the r2 plan. No product change; no tests (nothing changed).
- evidence/rl5-c616-static-completion-negative-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2791, "iteration_id": "Iteration2791", "cycle_id": "RE-C616", "started_utc": "2026-12-21T03:09:04.384622+00:00"} -->

<!-- re-report {"iteration": 2791, "iteration_id": "Iteration2791", "cycle_id": "RE-C616", "outcome": "completed", "body_sha256": "933ecf7fcf85728ac89557f2d8893bec36184622532af1fbc0e63e44ad50939e"} -->
## Iteration2791 (RE-C616 r2/G3): class 3 and 13 probes; port extended

- Offline placement scan (Saves corpus, read-only): worn class-3 record 713 in
  slots 3-6; class-13 record 330 in slot2's backpack.
- Native load 1 (base slot4, sheet dex 0, displayed 1): resave worn 0 / bag 25,
  with 713 (hdr 3, dex requirement 5) and the worn ammo 919 (hdr 10, no
  requirement block) in the backpack (resave-class3.sav bcefc9ed).
- Native load 2 (base slot2 with 330 moved worn, sheet con 1, displayed 5):
  resave worn 6 / bag 80, with 330 (hdr 13, con 9) and 380 (hdr 14, con 12)
  returned (resave-class13.sav 4c66ce2d).
- Port: `_group_requirement` now covers headers 11/12/13/14 -> constitution and
  3/4 -> dexterity. Port drop sets on the crafted worlds: [713] and [330, 380],
  equal to the native worn losses; the ammo 919 dependency is recorded, not
  gated.
- Fixture extended (class3_probe, class13_probe); test pins the mappings and the
  recorded native groups. test_save_corpus 25 OK, saved_gate OK, hero_card 17 OK.
- evidence/rl5-c616-class3-class13-group-gate-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2792, "iteration_id": "Iteration2792", "cycle_id": "RE-C616", "started_utc": "2026-12-21T03:21:08.450155+00:00"} -->

<!-- re-report {"iteration": 2792, "iteration_id": "Iteration2792", "cycle_id": "RE-C616", "outcome": "completed", "body_sha256": "a1eb028af1a8fa567d37935d0f53e87e9e1fb7592cc5537edc13eb543e7dad32"} -->
## Iteration2792 (RE-C616 r3/G3): offline scan and pre-registration

- Read-only scan of the ten Saves and eleven retained resaves: worn header-10
  ammo (10, 919) occurs only in slots 4/5 beside worn (3, 713); no retained
  resave carries worn ammo. Class-5 742 (attention requirement 10) is worn in
  slots 2/3/6; class-16 155's attention word is 1.
- Three crafted loads written and pre-registered with per-hypothesis RAW group
  expectations before any native run: (a) slot4, 713 in the backpack, 919 worn,
  dex 0; (b) slot4 dex-20 control; (c) slot2 attention 0. Port predictions:
  919 worn in (a), both worn in (b), 742 worn in (c).
- No native load this iteration; no port change. evidence/
  rl5-c616-r3-offline-scan-preregistration-20261221.json,
  runs/re-2792/preregistration.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2793, "iteration_id": "Iteration2793", "cycle_id": "RE-C616", "started_utc": "2026-12-21T03:23:10.831100+00:00"} -->

<!-- re-report {"iteration": 2793, "iteration_id": "Iteration2793", "cycle_id": "RE-C616", "outcome": "completed", "body_sha256": "8206bd53a647628bcd9032623e94df182d3f3ab753551f4f0c1d49281c597423"} -->
## Iteration2793 (RE-C616 r3/G3): the three pre-registered loads; port extended again

- (c) base slot2, sheet attention 0: resave worn 5 / bag 81 with class-5 742
  (attention 10) returned at displayed attention 1 - attention DOES gate class 5
  (the worn companion 918 followed). resave-c 472071b1, world clock verified.
- (b) control slot5, dex 20: 713 and 919 stay worn (8193f448).
- (a) slot4, 713 already in the backpack, 919 worn, dex 0: 919 stays worn
  (717474b1) - header 10 has no own rule at these stats; the ammo follows the
  weapon's relocation event (2791), and worn ammo needs no worn weapon.
- Port: `_group_requirement` adds header 5 -> attention; `_group_gated_worn_mods`
  moves worn header-10 records when a header-3 weapon is relocated (header-3
  scope only: the class-4 resaves carry no worn ammo).
- Fixture ammo_and_attention_probes; test pins class-5, the (a) negative and the
  synthetic follow. test_save_corpus 25 OK, saved_gate OK, hero_card 17 OK.
- Method note: the in-game save needs a second confirmation click; the first
  (b) copy was stale and discarded.
- evidence/rl5-c616-ammo-follow-and-class5-attention-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2794, "iteration_id": "Iteration2794", "cycle_id": "RE-C616", "started_utc": "2026-12-21T03:36:22.014033+00:00"} -->

<!-- re-report {"iteration": 2794, "iteration_id": "Iteration2794", "cycle_id": "RE-C616", "outcome": "completed", "body_sha256": "75cf1214abf68d6e8430fcbb4ff5a936891ac5d5eb309ca0732bd297757f389c"} -->
## Iteration2794 (RE-C616 r3/G3): the ammo follow is header-3-specific

- Pre-registered load: slot1-derived save with one 919, one 920 and one 921 moved
  worn, sheet dexterity 0 (probe-multi-ammo 60c298c8). After menu-save
  (resave-multi-ammo 0379251d, world clock 21:01 11.09.1125): 702 in the backpack,
  919/920/921 all still worn.
- So a header-4 relocation does NOT move worn ammo, while the header-3 one did
  (2791). The port's header-3-scoped follow matches the native totals; no
  generalisation is supported.
- No port change. test_save_corpus 25 OK (re-run for the record).
- evidence/rl5-c616-header4-ammo-negative-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2795, "iteration_id": "Iteration2795", "cycle_id": "RE-C616", "started_utc": "2026-12-21T03:44:39.057266+00:00"} -->

<!-- re-report {"iteration": 2795, "iteration_id": "Iteration2795", "cycle_id": "RE-C616", "outcome": "completed", "body_sha256": "79aa8a45a1092e71706a535dc7e6e2c13dc1ce41bab8e9ebc30d0908d78e823c"} -->
## Iteration2795 (RE-C616 r4/G3): 918 is event-bound; port gains the measured pair

- (a) slot2 with 742 moved to the backpack, 918 worn, sheet attention 0: resave
  worn 6 [249,215,6,155,918,380] / bag 80 (649b9a1f, clock 11:59 29.09.1124) -
  918 stays worn. (b) control attention 20: 742 and 918 worn (2045f721).
- So header 8 has no own rule at displayed attention 1; 918 follows class-5 742's
  relocation event (2793c positive, 2795a negative, control keeps both).
- Port: `_group_gated_worn_mods` also moves worn header-8 records when a header-5
  record is relocated - the measured pair only (2794 refuted a general rule).
- Fixture: d_918_event / e_control probes; test pins the pair at low and high
  attention. test_save_corpus 25 OK, saved_gate OK, hero_card 17 OK.
- evidence/rl5-c616-918-event-bound-20261221.json.
<!-- /re-report -->
