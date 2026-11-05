<!-- re-reports {"cycle_id":"RE-C154","revision":2,"review_baseline":1681,"N":3} -->

# Active autonomous RE iteration reports

RE-C154 r2/G6/N3; original baseline1678/review1681; preserve COMPLETED starts1679–1681, cycle3/10, new interval0/3, next1682/review by1684 or achieved outcome. SAME whole ordinary-suite foreground-free outcome; no real desktop operations, cycle close, report reset or reporter.

RE-C153 CLOSED PARTIAL finalr4, full1669–1678,10/10 starts, final interval1/1; ten canonical COMPLETED bodies and final plan archived before this reset under reviews/archive/RE-C153/. Full raw REPORTS remains byte-identical; accounting-recovery.json documents its misplaced1677 closing marker/unmarked duplicate1678 draft. Ten separate canonical body hashes match the original markers; no start/body/outcome dropped or invented.

Accepted: explicit837-byte schema2/v2 guardian closed progress, writer6880/distinct reader19892 and EOF/control joins, soul_povtor=2→10090/[568], fifteen encoded-dimension refusals, guardian admission, module path guard and immediate in-process ordinary-save fault/exact restoration/retry. Not accepted: complete consumed-snapshot identity, actual required game-source restoration, still-running-child fault or finite consumed source/session/product pre/post equality. PORT_ONLY one guardian only; no native variable/save/world parity, active page, other NPC, locomotion or actor admission. C150/C151/C152 remain CLOSED PARTIAL. Optimization UNMEASURED; whole project incomplete.

R1 review `reviews/review-RE-C154-r1.md`: revise_approach, acceptance_met:false, cycle_closed:false. Consumer module containment/isolated refusals/opt-in evidence accepted; whole command still creates withdrawn Tk in test_save_r2_legs, narrow observer misses full runner/capture/effective WinDLL boundaries, ordinary output hides skips. R1 plan and full pre-revision REPORTS archived verbatim under reviews/archive/RE-C154/ with revision1-closure.json (NOT cycle closure). Recovery reviews/transitions/RE-C154-r1-to-r2.pre-revision.json; ready revision receipt LAST reviews/transitions/RE-C154-r1-to-r2.json. Parent verifies authentic completed bridge then verify-revision/revise, aligns sole STATE/NEXT1681 to r2/G6/N3 baseline1678/review1681, cycle3/10, interval0/3, next1682/by1684. No activate/reset/reporter; all canonical starts and report bodies below remain verbatim.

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

<!-- re-start {"iteration": 1682, "iteration_id": "Iteration1682", "cycle_id": "RE-C154", "started_utc": "2026-11-05T12:29:24.966792+00:00"} -->

<!-- re-report {"iteration": 1682, "iteration_id": "Iteration1682", "cycle_id": "RE-C154", "outcome": "completed", "body_sha256": "ef2bbc64181637028218d2d15e4414b11672344afb283ce13df2949fdf30d534"} -->
# Iteration1682 — RE-C154 r2 (полная обычная команда под корректным стоком; видимость пропусков)

## 1. Последний безусловный корень Tk закрыт

`tests/test_save_r2_legs.py`: `setUpClass` больше не создаёт корень; `_root()` создаёт скрытый корень
только внутри дела с opt-in (скрытый корень — всё равно окно). Без opt-in: 3 теста, 2 пропуска; с
`ZLATO2RE_LIVE_DESKTOP=1`: 3 теста, 0 пропусков, OK.

## 2. Сток перехватывает те же объекты, что используют инструменты

Сток патчил **новый** экземпляр `ctypes.WinDLL('user32')`, а инструменты создают свой. Теперь
оборачивается сама фабрика `ctypes.WinDLL` и кэш `ctypes.windll.user32`, а `tkinter`/`PIL.ImageGrab`
патчатся через `sys.meta_path` **после** выполнения модуля. Шесть положительных контролей срабатывают:
`tkinter_Tk`, `win_dll_keybd_event`, `win_dll_foreground`, `windll_cached`, `send_input`, `screen_grab`
— `every_entry_point_guarded: true`.

## 3. Сток не делает каждый процесс «Tk-процессом»

Импортирующий сток ломал четыре модуля (`terminal Kotar refuses a process that has imported Tk`).
С ленивым meta-path стоком `test_kotar_terminal_checkpoint.py` снова проходит (49 тестов).

## 4. Полная обычная команда

Реальный `python tests/run_all.py` (pid **12112**) без opt-in, со стоком в `PYTHONPATH` для раннера и
всех детей:

```
exit_zero: true, sink_not_tripped: true, skips_visible: true, green_total: true
TOTAL 880 tests OK
SKIPPED skipped=8 (test_save_r2_legs.py:2, test_viewer_input_consumer.py:6)
```

Пины (живые записи управления, продукт) до/после совпадают.

## 5. Пропуски видны

Раннер печатает `M SKIPPED` в строке файла и отдельную строку `SKIPPED skipped=D (…)` над итогом —
зелёный итог больше не скрывает невыполненные живые дела.

Набор: **880 OK**, пропусков 8. `docs/INPUT_SAFETY.md` обновлён.
<!-- /re-report -->

<!-- re-start {"iteration": 1683, "iteration_id": "Iteration1683", "cycle_id": "RE-C154", "started_utc": "2026-11-05T14:40:49.040123+00:00"} -->

<!-- re-report {"iteration": 1683, "iteration_id": "Iteration1683", "cycle_id": "RE-C154", "outcome": "completed", "body_sha256": "ee8834aa6ba21241e6b039484456555b2f4abbe117c88b4d9bd6e55dbed32d3c"} -->
# Iteration1683 — RE-C154 r2 (изоляция офлайн-дел и распространение сбоя в раннере)

## 1. Изоляция теперь утверждается, а не подразумевается

`test_a_missing_control_record_refuses_before_any_window_exists` дополнительно требует, чтобы
`record['control_root']` указывал на фиктивный проект, а `record['control']['root']` лежал внутри него.
Значит, дело детерминировано независимо от реального владельца и фокуса.

## 2. Сбой ребёнка доходит до кода выхода

`runs/iteration1683-c154/runner-propagation.json`:

| измерение | результат |
|---|---|
| `run()` на падающем scratch-модуле | `ok: false`, `AssertionError` ребёнка захвачен |
| реальное тело `__main__` с падающим ребёнком | ненулевой код |
| scratch-модуль без пола | помечен `NO FLOOR RECORDED` (ожидаемое поведение) |
| реальный модуль с полом, который проходит | код выхода **0** |

Оба scratch-модуля лежат в `runs/iteration1683-c154/`, **не** в `tests/`, поэтому обнаружение не
может их подхватить.

## 3. Исправленные дефекты зонда

Первые две попытки выполняли весь файл раннера через `exec` — он заново считал `FILES` и запускал
полный набор на 26 минут, затем падал на отсутствующем `__file__`. Итог: `glob.glob` сужается, а
файл исполняется через `runpy.run_path(..., run_name='__main__')`.

Набор: **880 OK**, пропусков 8.
<!-- /re-report -->
