# Iteration1673 — RE-C153 r2 (сессия в идентичности, schema 2; единая запись писатель+читатель)

## Сессия — часть идентичности

Профиль поднят до `calculated-placed-guardian-closed-progress-v2`, schema **2**, добавлен блок
`session`:

```
{day_night: 1.0, days_from_beginning: null, dialog_enabled: {'2': 100.0}, seed: 12345.0}
```

Несовпадение сессии даёт отказ `checkpoint session 'day_night' … does not match this session`
(закреплено тестом).

## Единая запись «писатель + читатель»

`runs/iteration1673-c153/checkpoint-join.json` содержит обе стороны в одном документе:

| поле | значение |
|---|---|
| writer | pid **16440**, argv с `--checkpoint-path`, exit 0, строка `Saved …` |
| reader | pid **19112**, argv с `--resume-checkpoint`, exit 0, две строки Page 10090, полные строки inspect |
| контроль | обычный запуск → Page 10082 |
| чекпойнт | hash/size до и после чтения — `equal: true` |
| флаги join | `different_pids`, `reader_saw_the_write`, `reader_page_is_reentry`, `control_page_is_startup` — все `true` |

## Исправленный дефект доказательства

Первая версия записи обрезала каждую строку `inspect` до 160 символов, из-за чего закоммиченное
значение отрезалось и флаг `reader_saw_the_write` был `false`. Теперь строка сохраняется целиком.

Набор: **869 OK** (было 867), пол `test_placed_checkpoint.py` 19.