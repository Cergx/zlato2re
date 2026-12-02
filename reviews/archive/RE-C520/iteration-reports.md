<!-- re-reports {"cycle_id":"RE-C520","revision":1,"review_baseline":2645,"N":1,"execution_status":"bounded","authorized_starts":1,"authorized_game_sessions":1,"next_iteration":2646,"review_by_iteration":2646,"reporter_required":true} -->

# Active autonomous RE iteration reports

RE-C520 r1/G3 is bounded scene preparation. Both baselines 2645; N1;
sole authorized start/review 2646, at most one disposable game session.
Zero starts and reports at activation. C519 was archived verbatim as a
zero-start administrative supersede with no carry-over or reporter.
Record begin before prep; close/review and report C520 once, then pause
in administrative C521. No relaunch, retry or `/loop`.

<!-- re-start {"iteration": 2646, "iteration_id": "Iteration2646", "cycle_id": "RE-C520", "started_utc": "2026-12-02T16:50:17.918013+00:00"} -->

<!-- re-report {"iteration": 2646, "iteration_id": "Iteration2646", "cycle_id": "RE-C520", "outcome": "partial", "body_sha256": "964fb8a3aae48c36c97f0f82fb4e6211e9517845bf54f722821c007ab6309a43"} -->
# Iteration 2646 (RE-C520) — scene/hero/worn gear confirmed; normal save menu unreachable

## Pre-session

The known save-container reader (`replay/pak_reader.py` + `replay/sdb_text.py`)
read the disposable slot1 copy's `BT_HERO` container: base UIDs 702/297/381 at
payload offsets 28004/28416/28632 with tech names CBW_2_08_1 and SDB lit names
(Платиновый арбалет, Серебряная кольчуга, Облегченные золотые поножи). The save
sha256 is `a52e2e80…`; all ten save slots were backed up before launch.

The local console instruction was validated: `local/authoritative/zlato2/Прохождение.txt`
lines 52–68 and `GoldenLand.ini` (`d_console 1`): console `[~]`, `sv_cheats 1`,
`ch_give "имя" "число"`. `ch_god` and `ch_all_skills` were explicitly excluded.
The scene-journal classifier/tests were reused (copy sha256 `23dee5af…`; A/B PASS).

## Session

Game PID unknown here (recorded in `live/process.json`), nonce in `live/session.json`;
one launch, no retry. Second-row load gate passed (row0 131.36 vs row1 142.63) and
the load completed: the independent journal recorded pre-load `loaded_hero_unconfirmed`
(client-proxy key −1) then `loaded_hero_found`, **hero key 1**, life 80, actor name
`Hero`. The scene has Zemfira (key 2, name) and a second companion; clicking the
second portrait showed the live status `Илон, здоровье: 99/99`, so Ilon is
scene-confirmed. The character panel names the hero `Cergx`.

Already-worn equipment was checked first with live tooltips over the specific
equipment slots in the character panel (opened by the mouse HUD icon, not the dead
keyboard). Each hover waited 8 s (>3 s) before the screenshot:

- weapon slot (25,490): **Платиновый арбалет зимы**, двуручный, material Platinum
  (`tip-L3.png`);
- armour slot (25,555): **Серебряная кольчуга ловкости** (`tip-L4.png`);
- legs slot (260,555): **Облегченные золотые поножи интеллекта** (`tip-R4.png`).

The three needed items are worn; no different item was needed, so **no console
command was used**, no item was granted, no skill or invulnerability change was made.

## Blocker: normal test save cannot be created

The in-game Save/Load menu is reachable only through the Esc/F5 keyboard shortcuts.
Injected keyboard events are not delivered to this native UI: the `I` and `Esc` scans
produced no inventory/menu (the inventory/character panel and the journal were opened
by mouse HUD buttons instead), and the established mouse-only contract records F5 and
ESC as dead. No HUD button opens a save menu. The user prohibited a binary save editor
this cycle. Therefore the separate test save could not be created or loaded back; the
scene/hero/worn confirmation is live, but the reproducible fixture is not persisted.

`save`/slot hashes after the session are unchanged (`changed_slots: []`), the original
`slot1.sav` is byte-identical (`a52e2e80…`), no test slot was written, no game process
remained, and no console/skill/invulnerability state changed. Exact first unconfirmed
condition: **`normal_save_menu_unreachable`** (keyboard injection dead; no HUD save
button; binary save editor forbidden).

## Next (paused)

No relaunch or retry. A future separately authorized session first needs a working
route to the game's normal Save/Load (a fixed keyboard input path or an explicitly
authorized operator keypress), then the separate test save, load-back, and live
re-confirmation of the scene, hero and worn items. The scene, hero key 1 and the three
worn items are already live-confirmed; no combat or factor data was captured.
<!-- /re-report -->
