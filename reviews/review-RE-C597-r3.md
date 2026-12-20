# RE-C597 r2 → r3 · G6 · 2026-12-20 · extend_budget

**Keep the outcome open.** The player can fire the last shot of a turn and
act again after the reply. The compact display still leaves the player to
infer the shot result and when orders are possible. This was already part of
[r2](archive/RE-C597/task-plan-r2.md), not a new task. [Five completed starts](archive/RE-C597/iteration-reports-r2-to-r3.md),
2705–2709, match STATE 2709. The helper now says `review_pending`, not a
fresh request. [Revision closure](archive/RE-C597/revision-r2-to-r3.json):
baseline 2704, review baseline 2709, N=5, hard close by 2714. No reset or reporter.

## What the player gets

All four [withdrawn Viewer records](../runs/night-autonomy-20261220/shot-tk/)
show AP 12→0, ammo 729→728, Ilon LIFE 99→79, then round 2 with hero LIFE 38
and AP 38. The next move leaves 36 AP; two more shots leave 24 and 12.
The old target cell gives a movement refusal. This is PORT_ONLY on the
admitted save, not native evidence or persistent world progression.

- [2705](../evidence/rl5-last-ap-shot-handover-20261220.json) repaired premature
  synchronous resolution. [2706](../evidence/rl5-shot-handover-session-bound-20261220.json)
  removed the carried shot on OFF. [2709](../evidence/rl5-shot-presented-once-20261220.json)
  excludes previously published events from the second `finish`. That regression
  counts presentation updates, not Tk paints. Preserve the journal and these fixes.
- [2707](../evidence/rl5-training-mode-preset-20261220.json) shortens launch;
  preview remains independent. [2708](../evidence/rl5-ordinary-shots-and-stale-hover-20261220.json)
  adds consumer coverage, not another fix. Button/on versus LMB/off couples
  two variables: hold input fixed to test preview independence. The sampled
  reaction assertion in `_last_ap_shot_drive` is conditional on seeing one;
  require it on this known hit. The existing no-walk victory is useful but
  does not establish a lethal shot on exactly the last AP.

## Remaining decision

In `1280x720-button.json` the shot label still says `turn=hero` while the
presentation owns input. A busy attempt replaces it with a wait message.
At `NPC turn running` the model still says hero; only a subsequent generator
step changes actor. Ilon's two result lines already say hit 24 and hit 18.
`SkirmishUI._show` replaces the details too; `npc_turn_tick` sends handback
there, while `input_play.py` packs the compact status above the map. Do not
infer command admission from `current`, replay the shot to retain its text,
or mistake the hover forecast for damage. Check actual fit, not just strings.

Join C2 and C5 at that shared display, then check C7 as its terminal branch.
Use existing victory and hero-death routes before extending fixtures. C6
would cross a different boundary: `_inventory_hud_action_allowed` requires
`l1_3` and a live owner. This excludes that HUD path, not every inventory
surface. Defer owner binding to successor selection; do not loosen that gate.
No measured performance blocker or speedup. Reuse the focused routes instead
of splitting fixes by button or resolution. This was a source and retained
artifact review, not a new run. No user action needed. The fixed session ends
at **09:24:17Z**, including closeout.
