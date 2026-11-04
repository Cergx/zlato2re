<!-- re-reports {"cycle_id":"RE-C150","revision":1,"review_baseline":1638,"N":3} -->

# Active autonomous RE iteration reports

RE-C150 r1/G2/N3, ordinary l93_4 viewer-input movement to guardian and continuous placed-dialogue reply; baseline/review1638, starts0/10, interval0/3, next1639, review after1641 at latest. No starts or final reports yet.

RE-C149 CLOSED COMPLETED finalr2, full range1635–1638, four starts/10, final interval1/1:1635/1636 PARTIAL,1637/1638 COMPLETED. Final r2 plan, full pre-reset REPORTS and four canonical bodies were byte-verified under `reviews/archive/RE-C149/` before this reset. Earlier r1 revision archives remain unchanged.

Review `reviews/review-RE-C149-r2.md`; closure `reviews/transitions/RE-C149-r2-to-RE-C150.json`; separate ready receipt LAST `reviews/transitions/RE-C149-r2-to-RE-C150.receipt.json`. Parent verifies/activates the receipt and completes/acknowledges one verified C149 reporter before1639. This header does not activate the successor or acknowledge reporting.

<!-- re-start {"iteration": 1639, "iteration_id": "Iteration1639", "cycle_id": "RE-C150", "started_utc": "2026-11-04T13:40:40.706403+00:00"} -->

<!-- re-report {"iteration": 1639, "iteration_id": "Iteration1639", "cycle_id": "RE-C150", "outcome": "completed", "body_sha256": "cef2ade8c1513136bff3b839fb52056402360b2f4c9009e24201e75362f94a00"} -->
# Iteration1639 — RE-C150 r1 (маршрут целиком обычным вводом, без телепорта)

**Достигнуто.** Стрелки довели актёра от (83,162) до стража в (103,122) — 49 тиков, 48 записанных
клеток. Затем настоящая клавиша `p` открыла страницу 10082, а настоящая `2` дала живую строку:

```
PORT_ONLY placed dialogue: Слуга Чернобога (L93_2.P292_Chernobogs_Guardian2), page 10082, 2 replies. Digits choose a reply; Escape dismisses.
placed dialogue: reply closed the conversation and 1 variable write(s): soul_povtor=2
```

Ошибок нет (`errors: []`). Никакой установки позиции в этом прогоне не было — только `event_generate`
по клавишам, как у пользователя.

## Почему в 1636 движение «не работало»

Тот harness брал клетку актёра из **текста статуса**, а статус пуст, пока не выставлено сообщение о
близости. Ходьба рулила по устаревшей клетке. Сейчас клетка читается из живого объекта `player`
(`player.x/player.y`), а при нажатии, которое ничего не изменило, harness переключает ось:
`Player.step` двигает по 0.5 суб-клетки и отказывает на void, поэтому одна заблокированная ось раньше
съедала весь бюджет.

## Проверка

Продукт не менялся — это измерительная итерация. Последний полный прогон: **804 OK**, пол
`test_placed_dialogue.py` 36. Строка, которую печатает окно, уже закреплена headless-тестом 1638.

Остаток: живые пиксели других якорей (4456/5190/13764/10383), нативное зерно блока потока, паритет
сессии/сохранения/мира; далее 1640, обзор к 1641.
<!-- /re-report -->

<!-- re-start {"iteration": 1640, "iteration_id": "Iteration1640", "cycle_id": "RE-C150", "started_utc": "2026-11-04T13:45:54.674335+00:00"} -->

<!-- re-report {"iteration": 1640, "iteration_id": "Iteration1640", "cycle_id": "RE-C150", "outcome": "partial", "body_sha256": "58028d7bef0448c75bafbbf5bf15ce5f78f9930c2cdda64f2f17f736d31c566b"} -->
# Iteration1640 — RE-C150 r1 (PORT_ONLY стал свойством уровня, не именем)

## Дефект

`replay/input_play.py` включал PORT_ONLY по строке `if level.lower() == 'l93_4'`. Любой другой
уровень запускал обычный зритель: клавиша `p` ничего не делала, живой захват второго якоря был
невозможен — это и обнаружилось при попытке пройти `l3_3` (145 строка: страница 4648, реплика 4649,
связь племён).

## Изменение

- `_has_placed_dialogue(scripts_pak, level)` — перебирает `level_inhabitants`, разрешает ключ через
  `dialogue_member_for_key` и требует, чтобы член реально был в `scripts.pak`. Для
  `l93_4/l3_3/l14_1/l1_3/l9_2_1` даёт `True`.
- Ветка `--play` больше не смотрит на имя уровня: если у сцены есть достижимая расстановка и у
  пакета — размещённый диалог, включается PORT_ONLY.
- Удалён `raise RuntimeError('%s has no port-only text candidates')`: список `dialogue_for_level` —
  эвристический и нужен только пути `r`; у `l3_3` его нет, потому что диалог лежит в упакованных
  `scripts\dialogs\*.cs`, а клавиша `p` от него не зависит.

## Что измерено живьём

`l3_3` теперь стартует в PORT_ONLY и актёр идёт стрелками: колонка 81, клетки (81,294) → (81,237),
дальше упор в коридоре. Якорь (173,152) **не достигнут**: harness ходит жадно (сначала большая ось,
при отсутствии сдвига — смена оси) и не имеет поиска пути. Это ограничение harness, а не вывод о
продукте.

`l93_4` по-прежнему проходит маршрут целиком (1639), тесты **804 OK**, `--slice` без изменений,
68 viewer-тестов OK.
<!-- /re-report -->

<!-- re-start {"iteration": 1641, "iteration_id": "Iteration1641", "cycle_id": "RE-C150", "started_utc": "2026-11-04T14:38:04.772544+00:00"} -->

<!-- re-report {"iteration": 1641, "iteration_id": "Iteration1641", "cycle_id": "RE-C150", "outcome": "completed", "body_sha256": "e36fae1de37439713ce03549b5bf4525b860817b06ae13ce6c781ae883fb6245"} -->
# Iteration1641 — RE-C150 r1 (гейт PORT_ONLY закреплён тестом)

Изменение 1640 (PORT_ONLY по способности уровня, а не по имени `l93_4`) теперь закрыто регрессией в
обе стороны:

- `_has_placed_dialogue` → **True** для `l93_4`, `l3_3`, `l14_1`;
- → **False** для `l10_4` (у его людей нет разрешимого члена размещённого диалога), то есть зритель
  остаётся в обычном режиме и не падает.

Смысл: раньше проверка по имени молча делала `p` мёртвой клавишей на всех остальных уровнях; возврат
к списку имён теперь ломает тест.

Проверка: `tests/run_all.py` — **805 OK** (было 804), пол `test_placed_dialogue.py` 36 → 37;
`--slice` без изменений; разбиения корпуса не менялись.

Остаток цикла: живой захват второго якоря требует поиска пути в harness (жадный ход встаёт в
коридоре `l3_3`), живые пиксели прочих якорей, нативное зерно блока потока, паритет сессии/мира —
открыты и не заявляются сделанными.
<!-- /re-report -->
