<!-- re-reports {"cycle_id":"RE-C522","revision":1,"review_baseline":2646,"N":1,"execution_status":"bounded","authorized_starts":1,"authorized_game_sessions":1,"game_launch_allowed":false,"reporter_required":true} -->

# Active autonomous RE iteration reports

RE-C522 r1/G3 is bounded pre-launch preparation; both baselines 2646.
Only start and review deadline: 2647. No launch or game session; the
one-session allowance stays unused. C521 has zero archived starts or
reports and no own reporter. C520 reporting is settled.

<!-- re-start {"iteration": 2647, "iteration_id": "Iteration2647", "cycle_id": "RE-C522", "started_utc": "2026-12-02T17:53:31.705396+00:00"} -->

<!-- re-report {"iteration": 2647, "iteration_id": "Iteration2647", "cycle_id": "RE-C522", "outcome": "partial", "body_sha256": "d7b0cc522253f91afbf766167c65e7148db7f58a802b69b927d55070ca3b5c49"} -->
# Iteration 2647 (RE-C522) — pre-launch combat-start determination: no confirmed input; no launch

## Operator request and cycle

The operator authorized preparation and at most one session to capture one ordinary
return strike on the equipped hero from a copy of `slot1.sav`, with C521 left
administrative, a new workflow start, no `/loop`, the proven C520 load path, no new
save, live confirmation of load/hero/worn gear, observer target = the hero, READY
before combat input, no equipment change or cheats, and — before launch — a stated
confirmed combat-start method. If Space were required without a working send, the
instruction was to stop before launch and report the exact blocker. The C522 plan
(r1/G3, N1) therefore defines this start as pre-launch preparation with
`game_launch_allowed: false` and the acceptance being a retained no-launch record,
not a strike.

## Pre-launch determination

The confirmed combat-start method is **absent**. Exact blocker:
`no_confirmed_combat_start_input`.

1. Every proven ordinary strike was operator-manual, not injected. The session
   modes are `runs/iteration2637-c502/live/session.json` = `manual load, manual
   Space+LMB`, `runs/iteration2640-c508/live/session.json` and
   `runs/iteration2641-c510/live/session.json` = `manual load+approach, manual
   strike`. The C508/C510 drivers wait for the operator's `attack-approved.txt` and
   Phase B (`c508.py`, `c510.py`); neither contains a `_send_scan`/click strike.
   C510's captured CALL_CALC [22,3,64,0,0] is the operator's manual strike.
2. The only automated Space+click strike code, `runs/iteration2636-c500/c500.py`
   lines 287–294 (`_send_scan('SPACE')`, 0.3 s, centre click, `strike.json`), never
   executed: `runs/iteration2636-c500/live/` has only cleanup/load-allowed/
   observe/process/session — no `ready.json`, `hits.jsonl` or `strike.json`. C500
   stopped at its slot0 load gate before activate/READY/strike; no captured strike
   from an automated Space send exists.
3. Injected keyboard is dead in this native UI. C520's
   `runs/iteration2646-c520/live/action-result-01.json`/`-02.json` record `I` and
   `Esc` with no panel/menu effect; the updated `goldenland-mouse-only-native-ui`
   skill records F5 (VK and scan 0x3F) and Esc (0x1B) as not delivered and no HUD
   save menu. The C520 evidence records the keyboard injection limitation
   (`evidence/product-iteration-2646.json`).
4. No confirmed mouse-only combat-start control exists. C520's mouse HUD actions
   opened the character panel `(35,645)`, spellbook/journal and portraits and read
   the worn-item tooltips; the skill's screen map lists no combat-start button. The
   ordinary combat mode is the Space binding; the mouse-only contract does not
   include it.

The C520 load and worn-item observations remain valid for scene/hero/gear
confirmation but are not input or equipment-handle proof and were not reused as
such. No C520 I/Esc input was repeated, no key mapping or synthetic observer pass
was substituted.

## What was not done

Per the operator instruction, **no game launch and no session** were performed: the
one authorized session stays unused. No DXWnd, observer, input, save creation,
load-back, gear change, gameplay, strike, factor, forecast or port change occurred.
No retry and no `/loop`.

Source integrity: the disposable `runtime/disposable/work/game/Saves/slot1.sav` and
its existing C520 backup `runs/iteration2646-c520/saves-before/slot1.sav` are both
SHA-256 `a52e2e801870c332ad8eb397e4138a15345a644d9e168846db0c4de2bc4a528c`,
unchanged before and after this preparation; all ten slots remain equal to that
backup. No game or DXWnd process remains.

## Workflow

- Preceding dispatch `20261202T173923Z-37627e6d` ended in an empty final completion
  (execution-unverified); the route probe `20261202T174543Z-292b5462` returned
  `PROBE_OK` with all five verification flags true. The fresh strategist
  `20261202T174703Z-8ce3db8b` completed and produced the C521 review/transition
  `reviews/transitions/RE-C521-to-RE-C522.json` (SHA-256 `8b162cb1…`), verified and
  activated by the default. C521 was superseded with zero starts, sessions and
  reports; C520 reporting is settled.
- RE-C522 r1/G3: sole authorized start 2647, recorded before this preparation;
  review deadline 2647. This iteration's acceptance (retained no-launch record) is
  met; the original native capture objective is blocked at the pre-launch gate.
- Next: close C522 `blocked` at 1/1, activate paused C523 (both baselines 2647,
  zero starts/sessions, schema-only N1, no carry-over/own reporter), acknowledge
  exactly one C522 reporter, then stay paused.

## Next

A future combat session first needs a proven Space send (a working injected route or
an explicitly authorized operator keypress). Only then: the proven load, live
hero/worn confirmation, observer target = the live hero key (expected 1), READY
before input, one provoked ordinary strike and at most one ordinary return strike on
the hero joined with its equipment handle, populated row and computed term, a blind
forecast where inputs suffice, and the untouched-save check. No relaunch, retry or
`/loop`.
<!-- /re-report -->
