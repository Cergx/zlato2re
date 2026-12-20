<!-- re-plan {"cycle_id":"RE-C598","revision":1,"status":"active","type":"offline PORT_ONLY saved inventory integration","global_milestone":"G3","baseline_iteration":2713,"review_baseline":2713,"N":4,"latest_review":"reviews/review-RE-C597-r6.md","cycle_hard_max":10,"next_iteration":2714,"review_by_iteration":2717,"operator_loop_command_required":true,"night_window_hours":9,"started_utc":"2026-12-20T00:24:17Z","deadline_utc":"2026-12-20T09:24:17Z","session_path":"runs/night-autonomy-20261220/session.json","authorized_game_sessions":0,"planned_game_sessions":0,"game_sessions_max":0,"game_launch_allowed":false,"game_launches_max":0} -->
# RE-C598 r1/G3 — Inspect the saved RL_5 loadout and return to play

In the ordinary RL_5 Viewer, click inventory on the map HUD, distinguish
what the saved hero wore from what was in the backpack, close the view and
play. After one natural training finish, inspect the same save again and
resume control. One read-only interaction, not a new character system.
[Closure review](reviews/review-RE-C597-r6.md) · [2711 boundary](evidence/rl5-inventory-surface-boundary-20261220.json).

## Dependent work

1. Follow `--play rl_5 --save-file` through `explicit_save_entries`,
   `read_save_state`, `load_hero_inventory` and the installed Viewer state
   in `replay/input_play.py`. Start with `RL5_SAVE` and `RL5_SHA` in
   `tests/test_skirmish_viewer_path.py` (`a52e…`, not `52ab…`). Join the
   active save identity, slot, `saved_wallet.items` and `saved_worn` to
   the displayed records. Reuse `open_saved_owner_items` and its close
   path, names, icons and honest unavailable states. Its details button
   starts disabled even though the explicit-save path installs entries;
   reconcile the affordances for this route. Keep browser load, clear and
   replacement from exposing stale data. Do not equate slot name with
   identity or reread another default save. Never synthesize a Kotar owner.
2. Use `gpanel_inventory_control` and the Object 1 source checks from
   `tests/test_journal_hud.py` (12,639,63,21 in source coordinates). Follow
   the installed PhotoImage, HUD overlay before fit, `image_rect`, frame
   scale, `lmb_surface_free` and `on_image_click`. RL_5 uses movement
   layout, not `display_fit_mode`. Guard this action separately from the
   fitted L1_3 live-owner toggle. Revalidate the source at use. Consume
   even a refused hit before attack or ground dispatch. Preserve other
   HUD, Journal, transparent map and target behavior. Make the HUD notice
   match actual availability and explain that this is a READ_ONLY saved
   snapshot, not live training ammo or equipment changes.
3. Admit a settled scene with Training OFF. Keep a single closable view,
   including repeated hit, Close, window-manager dismissal and reopen.
   Refuse during movement, Training (including a result hold), conflicting
   UI or stale scene. Retire the view on invalidation or prevent the
   conflicting action while open. Do not strand controls on failure.
   Follow actual action guards and cleanup; avoid new state machines.

## Consumer acceptance

- Use `_hidden_run` at **1280×720 and 1440×1040**. Withdraw the real root
  **and every Toplevel before first update**, suppress mapping, focus and
  raises in the harness, including reuse. No visible dialog even on error.
  Drive registered Tcl clicks and widget commands, not handler calls.
  Show the missing hit before the change. Observe the installed image and
  actual widget content after the same hit. Use an interior pixel computed
  independently of the dispatch predicate, an adjacent miss and a real
  world control. Do not substitute helper truth or a button invocation
  for the map hit.
- Check the visible save identity and snapshot warning, distinct worn and
  backpack sections, references, amounts, representative packaged detail
  and scroll access against the decoded input, not a count alone. Check
  one view, read-only content and working dismissal/re-entry. Verify no
  order, shot, debit, owner mutation or save write from inspection. A
  missing or different save and an unavailable/drifted control must not
  open stale records or trigger another action. Exercise a reached source
  refusal and same-hit recovery without altering protected inputs.
- In the same Viewer close, use `--training-mode full` and Training ON,
  exercise a refused hit and finish one existing natural victory or defeat
  route. After automatic OFF reopen via the HUD, compare the snapshot,
  close and complete a fresh legal order. Keep C597 combat controls and
  L1_3 current-owner/Journal admissions intact. Retain the launch, save
  digest, geometry, event and widget observations and before/after state
  under `runs/`. Use targeted offline HUD, save and hidden Viewer checks.
  No equip/use, persistence, native panel parity or broader save admission.

## Budget and limits

Baseline and review baseline **2713**. **N=4** starts (2714–2717), not a
quota; hard cycle maximum ten including failed and interrupted work. After
verified transition, activation, C597 reporting acknowledgement and live
gates, begin before substantive work. Verify, retain evidence, clean up,
align STATE/NEXT, finish and commit locally per milestone. Follow relevant
dependencies, repair harness issues and pivot after equivalent failures.
Review at N or early only for acceptance, material invalidation, required
protected change or repeated equivalent failures without useful alternatives.
Respect STOP, pause, ownership, pending gates and immediate safety stops.

Read [session.json](runs/night-autonomy-20261220/session.json) every
continuation. Fixed **2026-12-20 00:24:17Z–09:24:17Z** includes reviews,
reporting and safe closeout; reserve time, never extend. Offline local port,
allowed read-only inputs and hidden withdrawn Tk only. No game, DXWnd,
live process access, runtime changes, visible windows, desktop input or
capture, legacy access or push. Protect immutable sources and unrelated
edits. Never commit game data, PNGs, dumps or saves.
