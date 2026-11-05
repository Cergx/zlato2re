# Iteration1671 — RE-C153 r1 (сохранение привязано к конфигурированному save; отказ не оставляет полусостояния)

## Привязка save

Оценка страницы читает строки из **конфигурированного сохранения** (REPUTATION, счётчики предметов),
поэтому чекпойнт обязан привязываться и к нему. `resource_blobs()` теперь возвращает три члена:

```
Saves\slot1.sav
levels\lvl\l93_4.lvl
scripts\dialogs\scen2\37_1_soul.age.cs
```

Документ вырос с 447 до **535 байт**, `resource_sha256` содержит все три. Подмена хеша save даёт
отказ `resource identity does not match the configured sources` (закреплено).

## Отказ не оставляет полусостояния

После отказа (обрезанный документ) сессия сохраняет `committed {}`, `resumed false`, `view None`,
`checkpoint_path None` — ничего не восстановлено частично (закреплено).

## Повторный прогон конверта

writer exit 0, 535 байт, sha256 `9f5f3a03…`; reader показывает Page 10090, файл не изменён; обычный
запуск по-прежнему 10082; отказы active-page/corrupt/foreign-profile/resource/identity — exit 2.

Набор: **864 OK** (было 861), пол `test_placed_checkpoint.py` 14.