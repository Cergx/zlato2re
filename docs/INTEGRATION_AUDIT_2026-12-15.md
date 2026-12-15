# Integration audit 2026-12-15 — which ported mechanisms run where

Importer census (replay/*.py + tests/test_*.py, import-graph grep), entry
points `replay/input_play.py:12074` (Tk viewer) and
`replay/placed_terminal.py:6383` (foreground-free terminal).

## Wiring table

| Module | Ported mechanism | Executable-scenario consumer | Test-only? | Missing inputs / notes |
|---|---|---|---|---|
| `replay/pathfind.py` | FUN_1400ff28/ffd4 + twin FUN_14010d38 (budget/tie-break scoped) | none | YES (test_pathfind, test_los) | Scenario movement uses ground_movement/placed_terminal heuristics, NOT native pathfind. Inputs bound in port; consumer integration absent. |
| `replay/pathcost.py` | FUN_140025ac/25cc/27c4/029dc/02ae0 cost leaves | `pathfind.py` only | effectively YES | Chain ends at test-only pathfind. |
| `replay/los.py` | FUN_140014d70 + FUN_140012d4c predicates (asm-verified) | none | YES (test_los) | combat_sim does not gate shots by LOS; no scenario consumer. |
| `replay/ai_arm.py` | enemy AI arming (weapon-pick/mask semantics) | `combat_sim.py` | via combat_sim | combat_sim reachable in viewer ONLY via PORT_ONLY demo trigger (input_play.py:3474-3479) + scenario_demo.py offline harness. Native actor tick FUN_14027494 issues no attacks (bound); viewer actors do not run native AI. |
| `replay/combat_sim.py` | battle simulation over ported stages | input_play PORT_ONLY demo; scenario_demo | demo/offline | Scripted battle driver, not native-flow combat. |
| `replay/magic_cost.py` | cast EP/AP debit (FUN_140265b4 live-bound) | `ai_arm.py` | via ai_arm/test chain | Viewer imports spell_fx (presentation frames) not cost. Full per-spell cast→effect chain not wired. |
| `replay/physical_damage.py` + `alt_factor.py` | 0x100 stage chain (boundary-draw closed) | alt_factor ← combat_sim, hero_card, effect_rows, slice_inputs, life_regen; combat_state ← alt100_live_* harnesses, alt100_scenario, live15_scenario | live harnesses + tests in production path composition | Draws are explicit inputs (fail-closed); no PRNG capture (formally closed, ebd7d8364a). |
| `replay/ground_movement.py` | calculated ground movement | input_play, rl5_checkpoint, zemfira_terminal | WIRED | Heuristic BFS/A* port-side; native pathfind not used (see pathfind row). |
| `replay/merchant_generation.py` | merchant stock generation (template+mod branch) | `save_merchant.py` | WIRED (port save path) | Generation timing/native equivalence scoped; Client container mods offset REFUTED 2026-12-15 (evidence/container-mods-offset-refuted-20261215.json: row+188 is row key) — diagnostic probe only, port unaffected. |
| `replay/trade_price.py` | trade pricing | `trade_snapshot.py` ← placed_checkpoint/placed_session/placed_terminal/save_merchant | WIRED | Placed-terminal trade is the executable trade scenario. |

## Entry-point reality

- Viewer (`python -m replay.input_play --play`): calculated L1_3 / RL_5
  movement, placed dialogue via placed_session, PORT_ONLY combat demo
  trigger. Native AI/combat actors are NOT driven by FUN_14027494 tick.
- Terminal (`python -m replay.placed_terminal`): foreground-free placed
  dialogue + walk edges + trade snapshots; 219 tests, suite 62.4s (Dec15).
- Offline: scenario_demo (combat_sim), alt100_live_* (live harnesses),
  live15_scenario (frozen trace replay).

## Biggest integration gaps (priority order)

1. **pathfind/los test-only**: native movement and sight predicates are
   ported+verified but unconsumed; scenario heuristics diverge silently.
   Integration decision needed: route ground_movement through pathfind
   inputs, or formally accept heuristic divergence per passage.
2. **combat only as demo**: ai_arm+combat_sim+magic_cost form a closed
   test/demo chain; no executable native-flow battle scenario exists.
3. **magic**: debit+tick verified live, but per-spell cast chain unwired
   in viewer (spell_fx is presentation only).
4. **training**: FUN_1400aabc family mapped, unported — no consumer scoped.

Evidence: importer census this audit (grep, 2026-12-15); module headers in
replay/pathfind.py, replay/los.py, replay/ai_arm.py, replay/combat_sim.py.
