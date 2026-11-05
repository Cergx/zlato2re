# Iteration1672 — RE-C153 r2 (защищённый путь, привязка текста, успешный повторный вход, сбой через обработчик)

## 1. Защищённый путь записи

`save`/`resume` проходят через `input_play._project_output_dir`: чекпойнт вне корня проекта или внутри
неизменяемого входа — отказ (`output must stay inside the resolved project root`). Тесты поэтому
пишут во временные каталоги **внутри** проекта (закреплено отдельным тестом).

## 2. Идентичность расширена

`resource_sha256` теперь по четырём членам:

```
Saves\slot1.sav
levels\lvl\l93_4.lvl
scripts\dialogs\scen2\37_1_soul.age.cs
sdb\dialogs\dialogsphrases.sdb
```

`area_key` берётся из сессии, а не из литерала `'RL_5'`. Документ — 639 байт.

## 3. Успешный повторный вход у читателя

Читатель: `inspect, dismiss, inspect, open, inspect, quit` → Page 10090, `Dismissed; the page is
closed.`, затем **успешный** `open` снова публикует Page 10090 (две строки страницы, ни одного
отказа), байты чекпойнта не меняются.

## 4. Сбой записи — через обычный обработчик

Ввод через stdin: `568`, `save`, маркер восстановления, `save`, `quit`. Первый `save` печатает
`Refused: injected writer-edge failure; state unchanged.`, точный вызываемый восстанавливается **до**
повтора (`restored_is_original: true`, обёртка вызвана один раз), второй `save` печатает
`Saved 639 bytes … (committed: soul_povtor=2)`, размер файла не изменился.

Обычный запуск по-прежнему даёт Page 10082.

Набор: **867 OK** (было 864), пол `test_placed_checkpoint.py` 17.