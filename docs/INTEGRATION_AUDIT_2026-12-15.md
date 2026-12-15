# Integration audit 2026-12-15 — which ported mechanisms run where

Importer census (replay/*.py + tests/test_*.py, import-graph grep), entry
points `replay/input_play.py:12074` (Tk viewer) and
`replay/placed_terminal.py:6383` (foreground-free terminal).

## Wiring table

| Module | Ported mechanism | Executable-scenario consumer | Test-only? | Missing inputs / notes |
|---|---|---|---|---|
| `replay/pathfind.py` | FUN_1400ff28/ffd4 + twin FUN_14010d38, CENTER-based expansion (footprint gates block, frontier on cand0) | `ground_routes.plan()` via twin adapter (viewer RL5 movement); `ai_arm.tick_override_with_path` via ff28 | WIRED 2026-12-15 | Exact on all 5 captured detour buffers + 4 direct samples. placed_terminal walk still uses its own mask/BFS (separate heuristic, unchanged). |
| `replay/pathcost.py` | FUN_140025ac/25cc/27c4/029dc/02ae0 cost leaves (trunc heuristic, unsigned compares) | `pathfind.py` | via pathfind | — |
| `replay/los.py` | FUN_14014d70 + FUN_14012d4c predicates (f64+0.5 const, fistp-trunc cells) | `ground_routes.plan()` LOS (14d70 branch; conservative slice keeps incumbent visible) | WIRED 2026-12-15 | los_clear 8/8 fixture legs; alt conditional corner = conservative semantics. combat_sim still does not gate shots by LOS. |
| `replay/ai_arm.py` | enemy AI arming (weapon-pick/mask semantics; cast enqueue FUN_1401d750 + cooldown latch +0x698 + threshold 0.5f bound; queue ring layout bound, dequeue consumer open 2026-12-15) | `combat_sim.py` | via combat_sim | combat_sim reachable in viewer ONLY via PORT_ONLY demo trigger (input_play.py:3474-3479) + scenario_demo.py offline harness. Native actor tick FUN_14027494 issues no attacks (direct decompile callee census 2026-12-15, evidence/actor-tick-27494-census-20261215.json); viewer actors do not run native AI. |
| `replay/combat_sim.py` | battle simulation over ported stages | input_play PORT_ONLY demo; scenario_demo | demo/offline | Scripted battle driver, not native-flow combat; viewer demo now derives hero_ammo from the loaded save owner (demo_hero_ammo, worn-first) when present, scripted defaults otherwise. |
| `replay/magic_cost.py` | cast EP/AP debit (FUN_140265b4 live-bound) | `ai_arm.py` | via ai_arm/test chain | Viewer spell preview shows parsed magic_entries fields (97 entries from scripts.pak); entry-cast resolution contained (resolve_entry_cast, first ported special only); targeting/round flow partially wired (scr-literal gate; radius/type_flags runtime-bound, speed_correcting flight-time bound FUN_1402272c; time_apply/y-fields/ai_one_apply readerless across Server+Client+EXE (EXE loader float-stores bound) — evidence/magic-entry-reader-census-cli-exe-20261215.json); player heal-cast admission FUN_1401a15c ported (player_first_heal_cast). |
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

1. ~~**pathfind/los test-only**~~ CLOSED 2026-12-15: ground_routes.plan
   runs the native twin+14D70 adapter (5/5 detours exact); ai_arm
   tick_override_with_path derives path_ok via ff28. placed_terminal
   mask-walk remains its own heuristic (documented divergence).
2. **combat only as demo**: ai_arm+combat_sim+magic_cost form a closed
   test/demo chain; no executable native-flow battle scenario exists.
   Contained cast join landed 2026-12-15 (magic_cost.resolve_cast:
   costs->debit->arms 0x1f/0x20/0x30/0x31) but no scenario consumer.
3. **magic**: debit+tick verified live, contained cast join ported
   (resolve_cast), but per-spell cast unwired in viewer (spell_fx is
   presentation only; no targeting/round flow).
4. **training**: FUN_1400aabc family ported (stat_training, mode-0
   unreachable in shipped image, mode-1 via dispatcher FUN_140409d4);
   dispatcher consumer ported 2026-12-15 (apply_training_param, FUN_140409d4 mode-1 slice);
   progression-UI/save consumer still unscoped (bonus block in-memory only).

Evidence: importer census this audit (grep, 2026-12-15); module headers in
replay/pathfind.py, replay/los.py, replay/ai_arm.py, replay/combat_sim.py.
