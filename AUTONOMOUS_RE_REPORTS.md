<!-- re-reports {"cycle_id":"RE-C149","revision":1,"review_baseline":1634,"N":3} -->

# Active autonomous RE iteration reports

C149 r1/G2/N3 (live Tk status-line capture for effect-carrying reply closes — drive the viewer reply path with foreground input and screenshot the named status), original baseline 1634, review baseline 1634; counted 0/10, interval 0/3, next 1635/review by 1638, hard 10. r1 inputs of C148 archived BEFORE this genuine-cycle close: final r1 plan `reviews/archive/RE-C148/task-plan-r1.md`, all three reports `reviews/archive/RE-C148/iteration-reports-before-close.md`, disposition `reviews/archive/RE-C148/closure.json` (cycle_closed:true). Review: `reviews/review-RE-C148-r1.md` (close_completed, cycle closed). No REPORTS reset by reviewer beyond this next-cycle header; 1632 COMPLETED, 1633 COMPLETED, 1634 COMPLETED preserved verbatim. Suites 801->802->803, floors 33->34->35.

<!-- re-start {"iteration": 1635, "iteration_id": "Iteration1635", "cycle_id": "RE-C149", "started_utc": "2026-11-04T11:13:16.342463+00:00"} -->

<!-- re-report {"iteration": 1635, "iteration_id": "Iteration1635", "cycle_id": "RE-C149", "outcome": "partial", "body_sha256": "b52246efaa7efbec8f2f41c8d27f1b1f402671ea87c505857cab453467d6e238"} -->
# Iteration1635 — RE-C149 r1 (the live viewer runs; the walk is the blocker)

Intended: capture the live status line for an effect-carrying close.

Actual — a **PARTIAL** with one real regression found and fixed:

1. **Regression (found by launching the real viewer).** `state['audio_backend']` and the placed quest
   surface were written at line ~801, but `state = {...}` is created at line 859, so `--play` raised
   `UnboundLocalError: cannot access local variable 'state'`. The `--slice` path had masked it since
   1623. Both blocks moved after the dict; `--slice` re-run clean and the suite is 803 OK.
2. **Live status captured.** `runs/iteration1635-c149/live_status_capture.py` runs the real viewer
   (`input_play.main(['--play','l93_4','--scale','4'])`) with `tkinter.Tk.mainloop` intercepted,
   injects keys with `root.event_generate('<Key>', keysym=…)`, reads the live status label and writes
   `status.json` plus a 507 KB `window.png`. The captured line is
   **`placed dialogue: nobody is placed within reach of (89, 150)`** — from the running window, not
   from a model.
3. **Walk blocked, reason pinned.** 258 arrow presses moved the player only a few cells because the
   dispatcher ignores keys while `state['walking']` (`elif state['walking']: return`), so presses sent
   during an animation are dropped. Two windows (24 s and 48 s) both ended with the player still far
   from the guardian at (103,122).

Next: a settle-aware walk — press, wait for `walking` to clear, press again — then `p`, then `2`
(reply 568, which closes with `soul_povtor = 2.0`) and read the named status.
<!-- /re-report -->

<!-- re-start {"iteration": 1636, "iteration_id": "Iteration1636", "cycle_id": "RE-C149", "started_utc": "2026-11-04T11:50:53.282296+00:00"} -->

<!-- re-report {"iteration": 1636, "iteration_id": "Iteration1636", "cycle_id": "RE-C149", "outcome": "partial", "body_sha256": "9cc268ff407d64c2b85083542b7e329c1442a0f184a611bfcb3e0a36a5a8b01b"} -->
# Iteration1636 — RE-C149 r1 (two movement strategies, both blocked)

Intended: walk the live actor to the l93_4 guardian so `p` opens a page whose reply closes with an
effect.

Actual — **PARTIAL**, with the limiter pinned for each strategy:

| стратегия | результат |
|---|---|
| settle-aware клавиши (нажимать только когда `state['walking']` снят) | 256 тиков, ошибок нет, статус не изменился — ветка `player.step` не выполняется, значит флаг `walking` не был ограничителем |
| click-to-move по экранной позиции целевой клетки | 423 тика, ошибок нет, статус не изменился; `live_movement()` (объект с `command_screen`, `controlled`, `camera`) через `gc` не нашёлся, поэтому клик фактически не отправлялся |

Живой статус из 1635 остаётся в силе: `p` в работающем окне даёт
`placed dialogue: nobody is placed within reach of (89, 150)`.

Вывод: актёра нельзя довести до NPC этими двумя способами из данного harness. Нужен либо объект
mover'а (чтобы кликнуть реальную клетку), либо сцена, где старт уже рядом с размещённым человеком.

Артефакты: `runs/iteration1636-c149/live_status_capture.py`, `status.json` (errors `[]`),
`walk_ticks.txt` (423), `window.png`.
<!-- /re-report -->
