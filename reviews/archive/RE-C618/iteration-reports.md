<!-- re-reports {"cycle_id":"RE-C618","revision":1,"review_baseline":2796,"N":3} -->

# Active autonomous RE iteration reports

<!-- re-start {"iteration": 2797, "iteration_id": "Iteration2797", "cycle_id": "RE-C618", "started_utc": "2026-12-21T04:08:46.307233+00:00"} -->

<!-- re-report {"iteration": 2797, "iteration_id": "Iteration2797", "cycle_id": "RE-C618", "outcome": "completed", "body_sha256": "b8ff211bd1aabdbcec83816935fc84d4f96e5d22f42c58dc2192d35c62b09448"} -->
## Iteration2797 (RE-C618 r1/G3): effect-source census and discriminating probe

- Census (read-only): 297 is worn in the corpus (base slot1); the only backpack copy
  is the native dword-8 resave. Its record differs between copies only in runtime
  pointer dwords - no per-record field (H3 refuted).
- Pre-registered probe (runs/re-2797/preregistration.json): 297 moved worn->backpack
  by file edit alone, sheet con 8. Native sheet: int 11, dex 20, con 12 - all_owned
  wins over a load-time worn snapshot. The resave keeps 297 in the backpack (no
  re-equip), 9/125 (7ba8ce24).
- Retained-sheet check: wholesale all-owned is refuted (base-slot1 totals differ:
  effect 0 +30, 5 +70, 23 +50...), but "worn plus backpack records failing their
  group requirement" predicts no change at every ac_con point and adds exactly
  297's int+2 at the control and probe - fits all data.
- Next start: implement the one shared effect input for hero_card and
  read_save_state consumers, re-pin, consumer acceptance at both sizes.
- evidence/rl5-c618-effect-source-census-and-probe-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2798, "iteration_id": "Iteration2798", "cycle_id": "RE-C618", "started_utc": "2026-12-21T04:15:44.429080+00:00"} -->

<!-- re-report {"iteration": 2798, "iteration_id": "Iteration2798", "cycle_id": "RE-C618", "outcome": "completed", "body_sha256": "34225620671ae9a5bd881acadd3aa89a66beef6d7cd7ec3d07137c8c75dcf25d"} -->
## Iteration2798 (RE-C618 r1/G3): scoped port correction and consumer acceptance

- One effect source: `save_reader.load_hero_effect_mods` = worn mods plus
  backpack records failing their group requirement (`hero_card.effect_source_mods`),
  consumed by `hero_card()` and `input_play.read_save_state`, so the saved view,
  its totals and the turn priorities share one set.
- Acceptance on a working copy of the control resave: sheet intelligence 11,
  constitution 12 (native frame values); saved totals == independent hero_card
  totals; priority input == the same stored value; 381 dropped by the sheet gate.
- Base slot1 effective stats unchanged (8, 15, 22, ...): retained native sheets
  still match (save_corpus 25 OK).
- Both sizes: Wear 1024x768 (63 OK), Try-on 1280x720 (11 OK); targeted battery
  116 tests OK. Floor pins aligned to verified counts.
- evidence/rl5-c618-effect-source-port-correction-20261221.json.
<!-- /re-report -->
