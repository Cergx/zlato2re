# Iteration1676 — RE-C153 r3 (единая граница пути внутри модуля чекпойнта)

Обзор r2 назвал остаток: «прямой писатель чекпойнта не защищён» — обращаться к
`placed_checkpoint.save_checkpoint` напрямую можно было мимо защиты путей.

## Что сделано

Граница пути переехала **в модуль**:

```
placed_checkpoint.resolve_path(path)      -> input_play._project_output_dir(path)
placed_checkpoint.save_checkpoint(...)    -> resolve_path перед записью
placed_checkpoint.read_checkpoint(...)    -> resolve_path перед чтением + ограничение размера + decode
```

У терминала больше **нет** ни одного вызова `_project_output_dir` для чекпойнта —
единственная копия границы, обойти её нельзя.

## Доказательство

| проверка | результат |
|---|---|
| прямой `save_checkpoint` во внешний путь | `ValueError: output must stay inside the resolved project root`, файл не создан (закреплено) |
| прямой `read_checkpoint` из внешнего пути | тот же `ValueError` (закреплено) |
| `resume` терминала | `_require_guardian_profile()` → `read_checkpoint(...)` |
| объединённая запись | writer pid **14776**, reader pid **20884**, `equal: true`, все флаги join `true` |

Набор: **873 OK** (было 872), пол `test_placed_checkpoint.py` 23.