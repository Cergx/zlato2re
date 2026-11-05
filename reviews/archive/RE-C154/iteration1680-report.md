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