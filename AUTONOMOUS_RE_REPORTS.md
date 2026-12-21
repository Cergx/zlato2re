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
