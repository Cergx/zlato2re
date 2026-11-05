<!-- re-reports {"cycle_id":"RE-C153","revision":1,"review_baseline":1668,"N":3} -->

# Active autonomous RE iteration reports

RE-C153 r1/G5/N3; baseline/review1668; cycle0/10, interval0/3, next1669, review by1671 or achieved outcome. Explicit resource/session-bound PORT_ONLY guardian progress checkpoint across real process exit; ordinary writer/save/quit and distinct fresh resume reader must join exact checkpoint bytes, carried soul_povtor=2 and source-derived10090. No autosave, native persistence or C152 recertification.

RE-C152 CLOSED PARTIAL finalr4 at10/10, full1659–1668; ten canonical COMPLETED starts/bodies preserved under reviews/archive/RE-C152/. Clear bytes remain undelivered to presentation; effectless output, real mutable-edge fault/full snapshots, exact-source recovery and product/text/game-session identity agreement remain incomplete. Six live tests are opt-in but an unguarded refuse test still prevents blanket background-suite certification. C150/C151 remain acknowledged CLOSED PARTIAL. Optimization UNMEASURED; whole project incomplete.

Closure reviews/transitions/RE-C152-r4-to-RE-C153.json; review reviews/review-RE-C152-r4.md; recovery .pre-transition.json; ready receipt LAST .receipt.json. Parent verifies authentic completed bridge then verify-transition/activate on the receipt, aligns sole STATE/NEXT1668, and completes ONE verified C152 @task reporter/ack using reviews/archive/RE-C152/reporter-inputs.json BEFORE1669. Pending workflow/status remain default-owned. No new start recorded by this strategic transition.

<!-- re-start {"iteration": 1669, "iteration_id": "Iteration1669", "cycle_id": "RE-C153", "started_utc": "2026-11-05T05:42:52.041520+00:00"} -->

<!-- re-report {"iteration": 1669, "iteration_id": "Iteration1669", "cycle_id": "RE-C153", "outcome": "completed", "body_sha256": "40b049a170e7d8c8edab11cfc8791431073d3a8eb0046c45ce7280c1ca5f3fbd"} -->
# Iteration1669 — RE-C153 r1 (чекпойнт прогресса стража переживает реальный выход процесса)

## Что добавлено

`replay/placed_checkpoint.py` — маленький **отдельный** профиль (`schema 1`,
`calculated-placed-guardian-closed-progress-v1`, `boundary closed`), а не копия с Kotar-схемой: он
хранит только то, что нужно этому маршруту — идентичность `{level, target, area_key, seed}`,
числовые `committed`-переопределения и `resource_sha256` по члену `.lvl` и по упакованному диалогу.
Ни `view`, ни presentation-кэшей, ни delivery, ни `last_reply`, ни PID/таймингов не пишется.

## Запись и чтение — разные процессы

| роль | argv / pid | результат |
|---|---|---|
| writer | `--checkpoint-path …`, pid **4164** | `568` → `committed soul_povtor=2`; `Saved 447 bytes …`; exit 0 |
| reader | `--resume-checkpoint …`, pid **22448** | **Page 10090**, ответ [568], `"committed_overrides": {"soul_povtor": 2.0}` |
| обычный запуск | без resume | **Page 10082** (страница не подменяется) |

sha256 `5c3423d0…`, размер 447 — **до и после** чтения одинаковы: resume не перезаписывает файл.

## Отказы (все — до публикации, без отката на 10082)

- сохранение при открытой странице → `cannot save while a page is open`, файл не создаётся;
- битые байты → exit 2 `checkpoint is not complete UTF-8 JSON`;
- чужой профиль → exit 2 `profile 'calculated-kotar-closed-session-v1' is not supported`;
- несовпадение ресурса → exit 2 `resource identity does not match the configured sources`;
- несовпадение идентичности → exit 2 `does not match this target`.

## Сбой записи при существующем файле

Одноразовый сбой в реальной точке записи: байты прежнего файла сохранены, `committed` жив,
**точный** вызываемый восстановлен (`retry_used_original: true`), та же команда `save` проходит
(447 байт, содержимое идентично). `quit`/EOF ничего не пишут (закреплено).

Набор: **859 OK** (было 850), новый пол `test_placed_checkpoint.py` 9.
<!-- /re-report -->

<!-- re-start {"iteration": 1670, "iteration_id": "Iteration1670", "cycle_id": "RE-C153", "started_utc": "2026-11-05T06:12:22.508254+00:00"} -->

<!-- re-report {"iteration": 1670, "iteration_id": "Iteration1670", "cycle_id": "RE-C153", "outcome": "completed", "body_sha256": "8a3d76f29248071aae1b13a49563a618ccc84dc400d51cfc76b8ceb3f01dc094"} -->
# Iteration1670 — RE-C153 r1 (жизненный цикл читателя, неизменность байтов, восстановление зависимости)

## Читатель делает весь цикл

Процесс-читатель (`--resume-checkpoint`, pid 22448) выполняет `inspect, open, inspect, dismiss,
inspect, quit`: показывает **Page 10090**, `Dismissed; the page is closed.` и те же
`committed_overrides {"soul_povtor": 2.0}`. sha256 `5c3423d0…` / 447 байт **до и после** идентичны.

Второй читатель идёт через EOF вместо `quit` — та же страница 10090, файл не изменён.

## Восстановление зависимости

Resume по несуществующему пути отказывает (exit 2, stderr, без страницы). После записи **тех же самых
байтов** обратно по этому пути **тот же** вызов в другом процессе проходит и публикует Page 10090.

## Тесты и документация

`tests/test_placed_checkpoint.py` — 11 (пол 11): добавлены жизненный цикл читателя без перезаписи и
восстановление после отсутствующего файла. `replay/README.md` описывает `--checkpoint-path` /
`--resume-checkpoint`, правило «сохранение только на закрытой границе», содержимое документа и формы
отказов.

Набор: **861 OK** (было 859).
<!-- /re-report -->

<!-- re-start {"iteration": 1671, "iteration_id": "Iteration1671", "cycle_id": "RE-C153", "started_utc": "2026-11-05T06:40:02.228971+00:00"} -->

<!-- re-report {"iteration": 1671, "iteration_id": "Iteration1671", "cycle_id": "RE-C153", "outcome": "completed", "body_sha256": "88e9180cdf72bca94b3ffc6b931502351faad0d0bf9235122e6286affd918863"} -->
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
<!-- /re-report -->
