<!-- re-reports {"cycle_id":"RE-C154","revision":1,"review_baseline":1678,"N":3} -->

# Active autonomous RE iteration reports

RE-C154 r1/G6/N3; baseline/review1678; cycle0/10, interval0/3, next1679/review by1681 or achieved outcome. Foreground-free ordinary-suite admission repair and isolated desktop-test refusal coverage; no real desktop operations or live-input recertification.

RE-C153 CLOSED PARTIAL finalr4, full1669–1678,10/10 starts, final interval1/1; ten canonical COMPLETED bodies and final plan archived before this reset under reviews/archive/RE-C153/. Full raw REPORTS remains byte-identical; accounting-recovery.json documents its misplaced1677 closing marker/unmarked duplicate1678 draft. Ten separate canonical body hashes match the original markers; no start/body/outcome dropped or invented.

Accepted: explicit837-byte schema2/v2 guardian closed progress, writer6880/distinct reader19892 and EOF/control joins, soul_povtor=2→10090/[568], fifteen encoded-dimension refusals, guardian admission, module path guard and immediate in-process ordinary-save fault/exact restoration/retry. Not accepted: complete consumed-snapshot identity, actual required game-source restoration, still-running-child fault or finite consumed source/session/product pre/post equality. PORT_ONLY one guardian only; no native variable/save/world parity, active page, other NPC, locomotion or actor admission. C150/C151/C152 remain CLOSED PARTIAL. Optimization UNMEASURED; whole project incomplete.

Review reviews/review-RE-C153-r4.md; closure reviews/transitions/RE-C153-r4-to-RE-C154.json; ready receipt LAST reviews/transitions/RE-C153-r4-to-RE-C154.receipt.json. Parent verifies authentic completed bridge and verify-transition/activate with the receipt, aligns sole STATE/NEXT1678 to C154 r1/G6/N3, then acknowledges ONE verified closed-cycle C153 @task report from reviews/archive/RE-C153/reporter-inputs.json with fresh parent-clock recorded_utc BEFORE1679. No RE start recorded by this transition; workflow status remains default-owned and pending until application.

<!-- re-start {"iteration": 1679, "iteration_id": "Iteration1679", "cycle_id": "RE-C154", "started_utc": "2026-11-05T11:00:42.149335+00:00"} -->

<!-- re-report {"iteration": 1679, "iteration_id": "Iteration1679", "cycle_id": "RE-C154", "outcome": "completed", "body_sha256": "984679b55248890c35ae0dd59c07bd9d3da03b438fa2b047590e5b964cf8f7a5"} -->
# Iteration1679 — RE-C154 r1 (допуск обычного набора без рабочего стола)

## Дефект

`test_the_control_state_is_read_before_any_window_is_created` вызывал `_run('refuse')` **без** гейта
`_requires_live_desktop`, поэтому обычный набор запускал потребитель, а тот создаёт окно Tk.
Проверки смотрели только поля владельца, а не порядок и не отсутствие работы с рабочим столом.

## Замена

Новый ключ `--control-root PROJECT` читает записи из `<PROJECT>/runs/opencode-control`; он отказывает,
если этот каталог **и есть** живой, и если корень вне проекта.

Пять офлайн-дел:

| дело | отказ |
|---|---|
| записи нет | `owner record is missing` |
| запись не объект (`[1, 2, 3]`) | `not a JSON object` |
| владелец `paused` | `owner status is 'paused'` |
| маркер `STOP` | `STOP marker present` |
| `--control-root` = проект / вне проекта | exit 2 с именем |

Каждое требует именованный отказ **и** отсутствие `hwnd`/`pid` в записи — то есть окна ещё не было.

## Измеренное воздержание от рабочего стола

`runs/iteration1679-c154/desktop_admission.py` запускает модуль напрямую и через реальный
`run_all.run(...)` без `ZLATO2RE_LIVE_DESKTOP` и с тонущим `sitecustomize`, который заставляет
`tkinter.Tk`/`Toplevel`, `SetForegroundWindow`, `keybd_event`, `SendInput`, `BlockInput` бросать
исключение:

```
no_sink_tripped: true, module_exit_ok: true, runner_route_ok: true,
skip_count: 6, skips_are_reported: true, pins_unchanged: true
```

Шесть живых дел пропускаются **до** запуска дочернего процесса. Байты живых записей управления и
продукта до/после совпадают.

## Остаток (сказан прямо)

`tests/test_save_r2_legs.py` по-прежнему создаёт **скрытый** корень Tk для модельных тестов Treeview —
это вне границы данного модуля и не заявляется как работа без рабочего стола.
`docs/INPUT_SAFETY.md` обновлён.

Набор: **879 OK** (было 874), пол `test_viewer_input_consumer.py` 14 (дело заменено, не добавлено).
<!-- /re-report -->

<!-- re-start {"iteration": 1680, "iteration_id": "Iteration1680", "cycle_id": "RE-C154", "started_utc": "2026-11-05T11:30:54.572550+00:00"} -->

<!-- re-report {"iteration": 1680, "iteration_id": "Iteration1680", "cycle_id": "RE-C154", "outcome": "completed", "body_sha256": "6ecf9dbf53b5293f389b84d3ac03d90882fc16a0f717f4658f16fc84280bd39a"} -->
# Iteration1680 — RE-C154 r1 (состояние «выглядит допущенным» и положительный контроль стока)

## Дело «выглядит допущенным»

Активный фиктивный владелец **проходит** проверку управления, поэтому инструмент идёт дальше — к окну.
Тест `test_an_admitted_looking_fixture_stops_at_the_desktop_boundary` ставит для дочернего процесса
тонущий `sitecustomize`: ребёнок завершается с ненулевым кодом и `desktop sink reached`, а файл
`gate-refuse.json` **не создаётся** — сток сработал раньше, чем появилось окно.

## Положительный контроль: сток живой

Тот же инструмент с активным фиктивным владельцем под стоком падает:

```
exit: 1, sink_tripped: true, record_written: false,
RuntimeError: desktop sink reached: a window or focus call happened
```

Без этого «сток не сработал» в двух измеренных маршрутах ничего не значил бы.

## Записи процессов

Оба маршрута теперь хранят реальный `pid` ребёнка (**18360** — модуль, **15208** — реальный
`tests/run_all.py`) и окружение ребёнка (`ZLATO2RE_LIVE_DESKTOP: null`, `PYTHONPATH` на сток).

```
no_sink_tripped: true, module_exit_ok: true, runner_route_ok: true,
skip_count: 6, skips_are_reported: true, pins_unchanged: true, sink_is_live: true
```

Набор: **880 OK** (было 879), пол `test_viewer_input_consumer.py` 15.
<!-- /re-report -->

<!-- re-start {"iteration": 1681, "iteration_id": "Iteration1681", "cycle_id": "RE-C154", "started_utc": "2026-11-05T11:58:00.191498+00:00"} -->

<!-- re-report {"iteration": 1681, "iteration_id": "Iteration1681", "cycle_id": "RE-C154", "outcome": "completed", "body_sha256": "544181959f2520fb8d267d9420c3c629fadb3ad1d7e7f6427189f6d6c164b124"} -->
# Iteration1681 — RE-C154 r1 (явный opt-in и отсутствие обхода управления)

Последний пункт приёмки плана: «явный opt-in распознаётся на существующей границе допуска, но не
обходит проверки режима/STOP/владельца/фокуса; проверять только со стоком».

## Измерено (сток установлен, реальных операций стола нет)

| прогон | результат |
|---|---|
| шесть живых дел **с** opt-in | `skipped: 0`, все шесть падают на стоке (`sink_tripped: true`) — opt-in потреблён, работа остановлена на границе окна |
| те же шесть **без** opt-in | `skipped: 6`, exit 0, сток не сработал |
| пять офлайн-дел **с** opt-in | exit 0, `skipped: 0`, сток не сработал |
| `STOP` + opt-in | отказ `STOP marker present: no input is permitted`, `hwnd_present: false`, `keys_requested: 0` |

```
opt_in_is_consumed: true, opt_in_reaches_only_the_sink: true,
offline_cases_unaffected: true, opt_in_does_not_bypass_stop: true
```

Набор: **880 OK** — итерация добавляет доказательства, не продукт; постоянным тестом не закреплено,
потому что это проверка выбранной ветки по переменной окружения (wiring).
<!-- /re-report -->
