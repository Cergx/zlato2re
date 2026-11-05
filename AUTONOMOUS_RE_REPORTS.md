<!-- re-reports {"cycle_id":"RE-C153","revision":2,"review_baseline":1671,"N":3} -->

# Active autonomous RE iteration reports

RE-C153 r2/G5/N3; original baseline1668/review1671; cycle3/10, interval0/3, next1672/review by1674 or achieved outcome. Same resource/session-bound PORT_ONLY guardian closed-progress checkpoint; all three canonical COMPLETED starts1669–1671 below preserved. Review found real writer/reader persistence, but guarded output, consumed text/session identity/profile admission and actual reader dismiss-then-reopen/joined recovery remain incomplete. R1 superseded, cycle NOT closed; original four acceptance groups unchanged. No autosave/native persistence/C152 recertification.

RE-C152 CLOSED PARTIAL finalr4 at10/10, full1659–1668; ten canonical COMPLETED starts/bodies preserved under reviews/archive/RE-C152/. Clear bytes remain undelivered to presentation; effectless output, real mutable-edge fault/full snapshots, exact-source recovery and product/text/game-session identity agreement remain incomplete. Six live tests are opt-in but an unguarded refuse test still prevents blanket background-suite certification. C150/C151 remain acknowledged CLOSED PARTIAL. Optimization UNMEASURED; whole project incomplete.

Current review reviews/review-RE-C153-r1.md; r1 plan/pre-revision REPORTS/disposition reviews/archive/RE-C153/; recovery reviews/transitions/RE-C153-r1-to-r2.pre-revision.json; ready revision receipt LAST reviews/transitions/RE-C153-r1-to-r2.json. Parent verifies authentic completed specialist bridge then verify-revision/revise, aligns sole STATE/NEXT1671; no reset, activate or closed-cycle reporter. C152 reporting already acknowledged. Pending workflow/status remain default-owned. No new start recorded by this strategic revision. GLOBAL_PLAN/USER_ACTIONS/LOOP intentionally unchanged; stale C152-open prose is superseded by this live plan/review/receipt.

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

<!-- re-start {"iteration": 1672, "iteration_id": "Iteration1672", "cycle_id": "RE-C153", "started_utc": "2026-11-05T07:13:23.705760+00:00"} -->

<!-- re-report {"iteration": 1672, "iteration_id": "Iteration1672", "cycle_id": "RE-C153", "outcome": "completed", "body_sha256": "9cfc23f5e9072c70feea4a296629ecefc8fb93e588405ec537b4165a2815ad02"} -->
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
<!-- /re-report -->

<!-- re-start {"iteration": 1673, "iteration_id": "Iteration1673", "cycle_id": "RE-C153", "started_utc": "2026-11-05T07:44:35.407250+00:00"} -->

<!-- re-report {"iteration": 1673, "iteration_id": "Iteration1673", "cycle_id": "RE-C153", "outcome": "completed", "body_sha256": "aa8c55f1de59a9d2034fb6f0be7151f7c54344b241696908ad97eb38de1dc385"} -->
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
<!-- /re-report -->

<!-- re-start {"iteration": 1674, "iteration_id": "Iteration1674", "cycle_id": "RE-C153", "started_utc": "2026-11-05T08:13:53.612473+00:00"} -->

<!-- re-report {"iteration": 1674, "iteration_id": "Iteration1674", "cycle_id": "RE-C153", "outcome": "completed", "body_sha256": "439e3b0bdab272941d40b99fbf31c51b650e2bf3bb05c6c960cabed15008020e"} -->
# Iteration1674 — RE-C153 r2 (одна авторитетная запись доказательств чекпойнта)

Доказательства были размазаны по трём артефактам (`checkpoint-probe.json`, `publication-fault*`,
`checkpoint-join.json`). Теперь всё в одном — `runs/iteration1673-c153/checkpoint-join.json`.

## Что в записи

| раздел | содержание |
|---|---|
| writer | pid **18248**, argv с `--checkpoint-path`, exit 0, `Saved …` |
| reader | pid **11936**, argv с `--resume-checkpoint`, exit 0, страницы 10090 ×2, полные inspect-строки |
| control launch | обычный запуск → Page 10082 |
| checkpoint | hash/size до и после — `equal: true`; schema 2, профиль, идентичность, сессия, члены ресурсов |
| refusals | **семь** форм |
| writer edge | сбой через обработчик `save` |

## Семь отказов

`active_page_save` (exit 0, `Refused: cannot save while a page is open`, `file_created: false`),
`corrupt`, `foreign_profile`, `resource_mismatch`, `identity_mismatch`, `session_mismatch`,
`missing_path` — все exit 2 в stderr и **ни одной строки страницы**.

## Сбой записи в той же записи

`Refused: injected writer-edge failure; state unchanged.` → восстановление точного вызываемого
(`restored_is_original: true`, обёртка вызвана один раз) → та же команда `save` печатает
`Saved 748 bytes … (committed: soul_povtor=2)`.

Размер документа — 748 байт (schema 2 с блоком сессии); `replay/README.md` обновлён.

Набор: **869 OK** (продукт не менялся, только консолидация доказательств и документация).
<!-- /re-report -->
