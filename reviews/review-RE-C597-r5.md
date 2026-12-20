# RE-C597 r4 → r5 · G6 · 2026-12-20 · revise_approach

**Keep the last two starts for the same outcome.** The player can restart,
but clicking during defeat makes the compact bar promise a turn to a dead
hero. This directly contradicts [r4](archive/RE-C597/task-plan-r4.md).
Change the acceptance method from checking the final label to checking it
across the refused input. No extra starts beyond 2714, no deadline change.

## What 2712 actually establishes

[2712](../evidence/rl5-victory-defeat-continuity-20261220.json) extends the
withdrawn production Tk routes to both sizes, not native play. In
`tests/test_skirmish_viewer_path.py`, both natural finishes have one counted
restore, an OFF result and a new walk command after ON. Victory checks arrival
at (69,86) with AP below 38; it records but does not assert the new round.
Defeat checks command admission, not completion. Neither proves persistent
progression or a last-AP kill. The AP-exhausting nonlethal shot, delayed NPC
reply, session cancellation and single presentation remain useful gains.

The retained [1280×720](../runs/training-wear-hidden/target-hover/hero-death-hold-1280x720.json)
and [1440×1040](../runs/training-wear-hidden/target-hover/hero-death-hold-1440x1040.json)
records agree. At `death hold start`, the label shows `Hero DOWN`. At
`death hold start click` (+10 ms), `line` still shows `Hero DOWN`, LIFE is
zero, the hint says `the battle is over`, but `label` says **“wait for
control to return to the hero”**. That label persists through +790 ms.
After restoration it correctly says hero down. This is not the larger
window's occasional HUD overlap. The following are the reviewed pre-fix
SHA-256 values; the harness reuses these filenames. Preserve both before rerun.

- 1280×720: `fb6cca4c1cc95468c24f2f35caa7be011bd8699ac756ea5df20f7d4b11fee07a`
- 1440×1040: `40f4e0db341e10bc10f766ed2825062b8027b5ced1e20f78c05dfe43d67f2a32`

`unchanged` checks resources and actions, not the label. In
`replay/skirmish_ui.py`, `_attack_stage_line` publishes the result, but
`_busy` calls `_show` with a generic pending-turn instruction. `_show`
replaces both label texts. Fix the shared presentation boundary; do not
branch on size, pointer position or a test string. Keep the actual refusal,
distinguish a continuing turn from automatic restoration, and preserve the
executed result even without hover. See [r4 review](review-RE-C597-r4.md)
for the same risk at nonterminal handover. Stop separating button, outcome
and size into independent checks of final state. No performance comparison
or optimization case; reuse the existing drivers and clock.

## Disposition

`status` returned `review_pending`. [All eight starts](archive/RE-C597/iteration-reports-r4-to-r5.md)
match STATE 2712: seven completed, 2711 research-only; none unfinished.
[Revision closure](archive/RE-C597/revision-r4-to-r5.json): baseline 2704,
review baseline 2712, N=2, close at acceptance or the ceiling, even if partial.
No REPORTS reset, activation or reporter. No user action needed. Offline only
until **09:24:17Z** including closeout.

At genuine closure reconsider [2711](../evidence/rl5-inventory-surface-boundary-20261220.json).
`read_save_state` already supplies separate `saved_wallet` and `saved_worn`
via `load_hero_inventory`; `open_saved_owner_items` is a read-only consumer.
Prefer inspecting that specific save over presenting a seed-1 Kotar fill as
this hero. Neither the saved snapshot nor the drawn GPanel implies a live
owner. RL_5 also fails the `display_fit_mode` condition in `on_image_click`.
Inventory is not part of this revision.
