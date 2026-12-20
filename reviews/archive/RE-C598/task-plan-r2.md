<!-- re-plan {"cycle_id":"RE-C598","revision":2,"status":"active","type":"offline PORT_ONLY saved inventory integration","global_milestone":"G3","baseline_iteration":2713,"review_baseline":2717,"N":3,"latest_review":"reviews/review-RE-C598-r2.md","cycle_hard_max":10,"next_iteration":2718,"review_by_iteration":2720,"operator_loop_command_required":true,"night_window_hours":9,"started_utc":"2026-12-20T00:24:17Z","deadline_utc":"2026-12-20T09:24:17Z","session_path":"runs/night-autonomy-20261220/session.json","authorized_game_sessions":0,"planned_game_sessions":0,"game_sessions_max":0,"game_launch_allowed":false,"game_launches_max":0} -->
# RE-C598 r2/G3 — Inspect the saved RL_5 loadout and return to play

[Interval review](reviews/review-RE-C598-r2.md) · [r1 contract](reviews/archive/RE-C598/task-plan-r1.md)

The HUD opens the saved list. Finish the same interaction: pick a worn or
backpack row, read what it is and how many were saved, close it and play.
After a wallet replacement or a finished battle the view must identify the
right snapshot and never show a previous selection as current. READ_ONLY,
not the live hero, training ammo, equipment changes or native panel parity.

## Dependent work and reuse

1. Start with `--play rl_5 --save-file` and `RL5_SAVE`/`RL5_SHA` (`a52e…`)
   in `tests/test_skirmish_viewer_path.py`. Trace both Object 1 and the
   secondary saved-records button in `replay/input_play.py`. Exercise the
   button during Training before fixing any bypass. Share RL_5 admission at
   use: settled, no movement/turn or pending walk, Training OFF including
   holds, no conflicting preview/window, valid installed snapshot. Keep
   Object 1 source revalidation specific to the hit, consume refusals before
   attack/ground, explain unavailability and retain one reusable window.
   Retire or prevent invalidating actions. Preserve L1_3 live ownership,
   Journal and the other Viewer modes; don't require GPanel for a separate
   records button.
2. In `open_saved_owner_items`, bind selection to the installed save
   (`saved_wallet_slot`, `saved_save_sha256`), section and actual record,
   not a display string or first matching UID. `load_hero_inventory` returns
   `saved_wallet.items` and `saved_worn` via `read_save_state`. Show the
   file and a distinguishing digest prefix, READ_ONLY warning, section,
   kind, reference, amount and packaged name/description for a selected
   record. Keep the existing labels, icons and scroll access. Reuse
   `item_catalog.packaged_item_name` and `packaged_item_description` on
   demand with the actual SDB input. Missing, ambiguous or unreadable text
   leaves the raw record and an explicit unavailable result, never the
   previous text. No guessed slot, fabricated owner, use/equip or broadening
   `resolve_item_inspection_detail`. Clear stale selection on invalidation.
3. Follow `open_save_browser` → `load_selected_wallet` → close/install →
   generic inventory preview → hide → HUD. Reuse `_wallet_scenario`'s local
   slot setup and the real Treeview selection and Preview wallet command.
   Keep failed reads non-destructive, retire the old view on success, and
   keep clear/no-wallet and stale-scene refusals. Do not enable area load
   in RL_5 or widen Training admission. Join the original HUD inspection to
   the existing victory route, not another isolated post-restore opener.

## Consumer acceptance — retain r1 and close its gaps

- Use `_hidden_run` at **1280×720 and 1440×1040**. Before any such run
  withdraw root and **all** Toplevels before first update, including browser
  and reuse; suppress mapping, focus, raises and modal dialogs in the harness.
  Verify unmapped state. Drive registered Tcl clicks and widget commands,
  not handlers. Retain the 2711 missing-hit baseline and r1 controls. Compute
  the inside pixel from the installed image and source (12,639,63,21), not
  the predicate. Check adjacent miss, ordinary world input, source read
  refusal/drift and same-hit recovery, no fallthrough. Fault the consumed
  read or use a local changed source, not a constant verdict.
- Read the **HUD-opened widgets**. Compare ordered section records and
  amounts to a separate decode of the pinned bytes, not just totals or
  Viewer state. Scroll to a late backpack row, switch between distinct rows
  and sections and verify the actual selected detail against unique packaged
  keys. Include a distinguishing same-reference case if present, unavailable
  text and recovery, disabled editing, single-window reuse, Close, WM close
  and fresh reopen. Observe no order, attack, debit, owner or file change
  from inspection, including refusals via either entry while busy.
- Replace with a different browser slot while a selection exists. Verify
  installed digest, title, old window retirement and new selection from the
  reopened HUD. Test unreadable selection and successful retry, then return
  to the trained save. The two r1 fixtures have equal owner rows: identity
  proves a switch, not content freshness. Also discriminate stale detail
  with differing decoded records or a separately labelled synthetic control;
  never substitute direct state edits for the real browser action.
- In **one Viewer** with `--training-mode full`, inspect and close via the
  HUD before Training, refuse while active, finish one natural victory,
  count one automatic restore, reopen via HUD, compare identity, rows and
  detail, dismiss via the actual control and complete a fresh legal order
  after Training ON. Preserve C597 controls. Defeat symmetry is optional.
  Retain launch, geometry, digest, events, widget readings and state pairs
  under `runs/`. Use targeted offline HUD, save, item and contained Viewer
  checks. No full battery or uncontained Tk path.

## Budget and boundaries

Baseline **2713**; preserve all four completed starts **2714–2717** and
reports. Review baseline **2717**, **N=3** (2718–2720), not a quota. Hard
maximum ten including failures and interruptions. After verified revision,
STATE alignment and live gates, begin before substantive work. Verify,
retain evidence, clean up, align STATE/NEXT, finish and commit locally per
milestone. Combine dependent work; repair harness issues and pivot locally.
Review at N or early only for acceptance, material invalidation, necessary
protected change or repeated equivalent failures without useful alternatives.
Respect STOP, pause, ownership, pending gates and immediate safety stops.

Read [session.json](runs/night-autonomy-20261220/session.json) every
continuation. Fixed **2026-12-20 00:24:17Z–09:24:17Z** includes reviews,
reporting and safe closeout; reserve time, never extend. Offline local port,
allowed read-only inputs and hidden withdrawn Tk only. No game, DXWnd,
live process access, runtime changes, visible windows, desktop input or
capture, legacy access or push. Protect immutable sources and unrelated
edits. Never commit game data, PNGs, dumps or saves.
