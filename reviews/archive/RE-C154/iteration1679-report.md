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