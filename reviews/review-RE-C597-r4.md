# RE-C597 r3 → r4 · G6 · 2026-12-20 · extend_budget

**Accept the nonterminal handback, not the whole outcome. Choose B.** Finish
what the player sees from a shot through victory or defeat, the automatic
return to ordinary play and the first order of a new training session.
This is the terminal branch of [r3](archive/RE-C597/task-plan-r3.md), not a
new inventory cycle. `status` returned `review_pending`. [Seven starts](archive/RE-C597/iteration-reports-r3-to-r4.md)
match STATE 2711: six completed, 2711 research-only; none unfinished.
[Revision closure](archive/RE-C597/revision-r3-to-r4.json): baseline 2704,
review baseline 2711, N=3, hard close by 2714. No reset or reporter.

## What the evidence supports

[2710](../evidence/rl5-busy-shot-parity-and-restart-20261220.json) adds
coverage, not a gameplay change. `test_busy_last_ap_shot_matches_the_undisturbed_one`
compares controller state and the settled journal. The withdrawn Viewer
exercises both sizes. In the [1440×1040 LMB run](../runs/night-autonomy-20261220/shot-tk/1440x1040-lmb.json)
the hero spends 12 AP and one ammo, Ilon loses 20 LIFE and replies for 24
and 18. The hero gets 38 AP in round 2, moves and fires twice more. This is
PORT_ONLY on the admitted save, not native timing, general combat or persistence.

Three distinctions matter for acceptance:

- The shot line still says `turn=hero` at AP 0. Busy input replaces it with
  a wait message. `control returned` is checked in scrollable details, not
  the compact bar. A usable next attack does not prove that the result and
  input state were readable together while the action was playing.
- `_last_ap_shot_drive` switches Training OFF manually, then ON. The new
  move is observed, but `restart.round` reads `sk` captured **before** OFF.
  The recorded 2 does not establish round carryover. Read the newly installed
  battle and join its pools and position to the displayed order.
- `test_training_victory_through_the_hidden_viewer` and
  `test_hero_death_holds_the_cast` supply 1280×720 routes, not the joined
  large-window restart. A stable restored value cannot count restores. Observe
  the actual snapshot consumer. Record the killing shot's pre-debit AP;
  the eighth shot is not by itself evidence for a last-AP kill.

Use the existing routes, clock and production presentation. Correct shared
feedback if needed, not one input or size at a time. Require observed result
and reaction samples before checking their labels; the current filtered
`all` and conditional reaction assertions alone can pass without samples.
No measured performance blocker or speedup; reuse the focused runs.

[2711](../evidence/rl5-inventory-surface-boundary-20261220.json) found a real
successor candidate, not an inventory implementation. The drawn band does
not supply the `l1_3` hit rectangle or a current owner. The seed-1 fresh
Kotar bootstrap is not evidence of this saved hero's loadout. Consider a
source-bound read-only view at genuine closure; leave the gate intact here.
No user action needed. Offline only through **09:24:17Z** including closeout.
