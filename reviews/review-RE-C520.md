# RE-C520 r1/G3 review — BLOCKED at 1/1

## Verdict

Close `blocked`. The single start, 2646, finished `partial`; the only authorized disposable session was consumed. The plan required a separate native test save, its SHA-256, and same-session load-back with live scene/hero/wear confirmation. None of that round trip occurred. This is native observation of an existing save, not a new fixture, playable feature, admission, PORT_ONLY behavior, or native/port parity. No combat or factor data, product change, or measured optimization. G3/G4 remain PARTIAL.

## What the original game showed

- Game PID 12576, DXWnd PID 20376, nonce `75d310c9ceb99c5e`. The second-row load gate passed (row means 131.36 and 142.63). Independently of READY, the read-only journal changed from `loaded_hero_unconfirmed` (proxy key −1) to `loaded_hero_found`: managed key **1**, LIFE 80, actor `Hero`, panel `Cergx`. Zemfira was named by the live actor read; the second portrait showed `Илон, здоровье: 99/99`. These are C520 observations, not retroactive proof of a load in C516.
- The known `replay.pak_reader` / `replay.sdb_text` reader first located base UIDs 702/297/381 (`CBW_2_08_1`, `ARM_1_05_2`, `ELB_1_06_1`) in `BT_HERO`. Those records and raw memory UID hits do not prove wear or bind combat handles. The action log and the three screenshots establish wear: each specific slot was hovered for 8 s, beyond the >3 s gate.

| Slot (client x,y) | Live tooltip | Retained image |
| --- | --- | --- |
| Weapon (25,490) | Платиновый арбалет зимы | `tip-L3.png` |
| Armour (25,555) | Серебряная кольчуга ловкости | `tip-L4.png` |
| Legs (260,555) | Облегченные золотые поножи интеллекта | `tip-R4.png` |

- The console instructions were checked locally (`Прохождение.txt` lines 52–68; `GoldenLand.ini`, `d_console 1`). No replacement item was needed, so no console command, grant, skill change or invulnerability change occurred.
- First blocker: `normal_save_menu_unreachable`. Injected `I`/`Esc` did not open the intended UI; the post-Esc image still shows the character panel. Mouse HUD buttons opened the character panel and Journal, not Save/Load. `F5` failure is from the prior mouse-only contract, not a fresh C520 result. The binary save editor was excluded. No test save or load-back; all ten retained slot hashes agree before/after (`changed_slots: []`), including `slot1.sav` (`a52e2e80…`). Teardown recorded no errors or remaining game processes.

C516 stopped at a fixed-key READY gate; C518 confirmed the real hero but not live wear. C520 resolved live wear through the ordinary character panel, not another UID scan. The limiting dependency is now access to the normal Save/Load UI, not scene selection or item grants. Do not spend another launch on unchanged keyboard injection. If a separate session is authorized, first establish a working keyboard route or an explicitly authorized operator keypress; create a separate test save using normal UI, retain its hash, load it back in the same session and re-confirm scene, managed hero and wear live. Preserve the original. No such session is scheduled.

## Handoff

Prepare RE-C521 r1/G3, **paused administrative**, both baselines 2646, schema-only N1, zero authorized/counted starts, zero sessions and no carry-over or own reporter. Default verifies the strategist execution and ready transition, aligns STATE, activates C521, and dispatches and acknowledges exactly one verified C520 `re-results-reporter` with fresh parent-clock `recorded_utc`. Stay paused: no new start, launch, retry, or `/loop`. No current operator action; `UA-C023-ATTACH` remains optional. C518 reporting remains settled; do not redispatch. C519 remains a zero-start administrative supersede with no reporter. RL_24, P55 and Diary stay parked; `project_complete:false`.

Sources: `evidence/product-iteration-2646.json`, `runs/iteration2646-c520/iteration-report.md`, retained files under `runs/iteration2646-c520/live/`. Verbatim final plan and reports, closure and reporter inputs: `reviews/archive/RE-C520/`. Transition: `reviews/transitions/RE-C520-to-RE-C521.json`.
