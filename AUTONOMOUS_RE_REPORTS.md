<!-- re-reports {"cycle_id":"RE-C149","revision":2,"review_baseline":1637,"N":1} -->

# Active autonomous RE iteration reports

C149 r2/G2/N1 (stored-view pin of the captured live close-with-effect status plus seed — lock the l93_4 soul_povtor=2 wording, the seed fix and both call sites), original baseline 1634, review baseline 1637; counted 3/10, interval 0/1, next 1638/review by 1639, hard 10. r1 inputs of C149 archived BEFORE this in-cycle revision: superseded r1 plan `reviews/archive/RE-C149/task-plan-r1.md`, pre-revision reports `reviews/archive/RE-C149/iteration-reports-before-r2.md`, disposition `reviews/archive/RE-C149/revision1-closure.json` (cycle_closed:false). Review: `reviews/review-RE-C149-r1.md` (revise_approach, cycle open). No REPORTS reset by reviewer beyond this r2 metadata; 1635 PARTIAL, 1636 PARTIAL, 1637 COMPLETED preserved verbatim below and in the archives with their body_sha256/started_utc markers.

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

<!-- re-start {"iteration": 1637, "iteration_id": "Iteration1637", "cycle_id": "RE-C149", "started_utc": "2026-11-04T11:55:00.850606+00:00"} -->

<!-- re-report {"iteration": 1637, "iteration_id": "Iteration1637", "cycle_id": "RE-C149", "outcome": "completed", "body_sha256": "26dbf8f5356637481e33c90a06fed0936a374722d65075c3e5617bb9d3d45a7a"} -->
# Iteration1637 — RE-C149 r1 (the live status line, captured)

**Достигнуто.** Живая строка статуса работающего зрителя для закрытия с эффектом:

```
PORT_ONLY placed dialogue: Слуга Чернобога (L93_2.P292_Chernobogs_Guardian2), page 10082, 2 replies. Digits choose a reply; Escape dismisses.
placed dialogue: reply closed the conversation and 1 variable write(s): soul_povtor=2
```

Первая строка — после настоящей клавиши `p`, вторая — после настоящей клавиши `2` (реплика 568).

## Дефект, найденный живым прогоном

`configured_session_inputs('RL_5')` возвращает `random_seed: None`, поэтому реплика 568 отказывала:
`no random stream source for the range [1, 7]`. Это не ошибка harness — это реальный разрыв между
живым путём и корпусом.

**Исправление**: `input_play.PORT_ONLY_RANDOM_SEED = 12345` с docstring, который прямо говорит, что
это порт-конвенция (нативное зерно живёт в блоке потока и из сохранения не восстанавливается);
`placed_session_inputs()` передаёт его, и оба живых пути (открытие и ответ) используют его — значит
зритель отвечает то же, что и измеренный корпус.

## Вмешательство (объявлено)

Позиция актёра выставлена в процессе на (103,122), чтобы можно было нажать собственные клавиши
зрителя `p` и `2`; сам путь ответа не менялся.

Артефакты: `runs/iteration1637-c149/status.json`, `window.png`, `live_status_capture.py`.

Тесты **803 OK**, `--slice` и корпусные пины (352/857, 269/338/0/0) неизменны.

Interval 3/3: review due at this boundary.
<!-- /re-report -->

<!-- re-start {"iteration": 1638, "iteration_id": "Iteration1638", "cycle_id": "RE-C149", "started_utc": "2026-11-04T13:02:34.423512+00:00"} -->

<!-- re-report {"iteration": 1638, "iteration_id": "Iteration1638", "cycle_id": "RE-C149", "outcome": "completed", "body_sha256": "903fc311a907d764c0975de48e77bc37c233b51b16245bf257373011b5487bdf"} -->
# Iteration1638 — RE-C149 r2 (живая строка закреплена тестом)

Ревизия r1 закрылась решением **revise_approach** с одним конкретным остатком: «одна дешёвая
headless-проверка точной захваченной строки через stored view с объявленным зерном». Сделано.

## Что закреплено

```
placed dialogue: reply closed the conversation and 1 variable write(s): soul_povtor=2
```

— ровно та строка, которую 1637 снял с работающего окна.

- `input_play.placed_reply_status(next_view, notes, audio_note)` — единственное место, где
  собирается строка; обработчик теперь вызывает его, поэтому формулировка не может разойтись с
  тестом (раньше сборка была внутри ветки).
- Тест `test_the_live_close_status_string_is_reproduced_headlessly` строит тот же вид
  (`l93_4` / `L93_2.P292_Chernobogs_Guardian2` (103,122), страница 10082, ответ 568) через
  `choose_placed_reply` + `open_placed_dialogue_at` с `placed_session_inputs('RL_5')` и сверяет строку.
- Отдельная проверка `session['random_seed'] == PORT_ONLY_RANDOM_SEED` — если зерно уберут, тест
  упадёт, а не откажет молча в рантайме.

## Проверка

- `tests/run_all.py` — **804 OK** (было 803), пол `test_placed_dialogue.py` 35 → 36.
- `python replay/input_play.py --slice` — без изменений (тот же кадр).
- Разбиения корпуса не менялись (оценщик не трогали).

Остаток r1, который ревизия признала необязательным для этой цели (живые пиксели для остальных
якорей, движение без вмешательства, нативное зерно из блока потока), остаётся открытым и не
заявляется сделанным.
<!-- /re-report -->
