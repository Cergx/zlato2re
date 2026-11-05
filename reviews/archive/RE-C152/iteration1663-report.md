# Iteration1663 — RE-C152 r2 (конверт процесса и отказ при отсутствии источника)

## Конверт реального процесса

`runs/iteration1663-c152/envelope.py` запускает `python -m replay.placed_terminal` **подпроцессом** и
сохраняет argv, объявленный pid, код выхода, stdin, все строки stdout, stderr и строку идентичности.

| случай | результат |
|---|---|
| lifecycle | exit 0; `Page 10082 (L93_2.P292_Chernobogs_Guardian2)`, затем после закрытия и `open` — `Page 10090`; закрытие печатает `committed soul_povtor=2`; stderr пуст |
| refusals | exit 0; три отказа (`unknown command`, `reply 999 is not offered`, `outside the supported unsigned 32-bit range`); страница остаётся 10082 |
| missing_source | `--level no_such_level`: exit 0, **ни одной строки страницы**, отказ `expected one person at (103, 122) in no_such_level, found 0`, `inspect` даёт `"page": null` |
| eof | exit 0 при немедленном EOF |

## Урок

Приглашения пишутся без перевода строки, поэтому строка страницы или отказа оказывается в одной строке
с `reply> `. Первый фильтр (`startswith`) показал ноль отказов там, где их было три — теперь поиск по
вхождению.

## Тесты

`test_a_missing_required_source_refuses_before_any_page` (пол 10). Набор: **844 OK**.