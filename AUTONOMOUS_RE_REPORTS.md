<!-- re-reports {"cycle_id":"RE-C615","revision":1,"review_baseline":2784,"N":3} -->

# Active autonomous RE iteration reports


<!-- re-start {"iteration": 2785, "iteration_id": "Iteration2785", "cycle_id": "RE-C615", "started_utc": "2026-12-21T02:20:27.239430+00:00"} -->

<!-- re-report {"iteration": 2785, "iteration_id": "Iteration2785", "cycle_id": "RE-C615", "outcome": "completed", "body_sha256": "357316180da7792a8fa87a34a554f0f8903e59203887731ba0a0d90cd130f643"} -->
## Iteration2785 (RE-C615 r1/G3): the group check also tests a weapon's dexterity

- Offline enumeration of the worn set's template requirements found one
  meaningful non-constitution requirement: weapon 702 needs dexterity 13
  (265 needs constitution 9; 297 attention 10 + constitution 13; 381
  constitution 12; all other stats are the 1 sentinel).
- Native session: loaded a dword-9 save with sheet dexterity 0
  (displayed 2, constitution 13), captured the sheet (AC 6, LIFE 71,
  accuracy 62%), menu-saved and read RAW groups: 702 in the backpack,
  297/381/265 worn (8/126, resave-dex0.sav 71638c72).
- Result: the group check is per-item explicit requirements with a
  class-bound stat - clothing constitution, header-4 weapon dexterity.
  It is not all-stats (attention 10 was ignored at displayed 1) and not
  constitution-only.
- Port: `_group_requirement` (clothing -> constitution, hdr-4 -> dexterity)
  and `_displayed_stat`; `_group_gated_worn_mods` extended; the structural
  wallet/worn split test reads raw groups so the gate cannot hide it.
- test_save_corpus 25 OK, saved_gate exclusion OK, test_hero_card 17 OK.
- Open: other item classes and a weapon's strength requirement unmeasured;
  trigger time inside load still unobserved.
- evidence/rl5-c615-weapon-dex-group-gate-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2786, "iteration_id": "Iteration2786", "cycle_id": "RE-C615", "started_utc": "2026-12-21T02:27:32.653940+00:00"} -->

<!-- re-report {"iteration": 2786, "iteration_id": "Iteration2786", "cycle_id": "RE-C615", "outcome": "completed", "body_sha256": "6a71ffa86f50f7cbc06bd5f59dbc21c613a272403175cff8e2753051695f33bf"} -->
## Iteration2786 (RE-C615 r1/G3): trigger-time membership bounded out

- Bounded native session at sheet dword 8: probed every reachable panel with frame
  evidence - the sheet (held-I or the HUD bag icon 24,608), the spellbook
  (906,742), the ESC menu (41,742) and the close buttons. The sheet's item strip
  has scroll handles but no group separation, and no tooltip names a group; no
  inventory/backpack window exists among the probed panels.
- Per the plan's stop rule the trigger-time question is closed as a boundary in
  this cycle (no escalation to memory structure hunting or further UI archaeology).
  Whether 297 is in the in-memory worn group between load and save stays
  unobserved; the port relocates in memory at load, matching both end readouts.
- No port change. Operational notes: the previous session's leftover owned
  processes (verified by path) were terminated and a stuck dxwnd work copy moved
  aside before the reset.
- evidence/rl5-c615-trigger-time-boundary-20261221.json.
<!-- /re-report -->
