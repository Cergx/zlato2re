<!-- re-reports {"cycle_id":"RE-C153","revision":4,"review_baseline":1677,"N":1} -->

# Active autonomous RE iteration reports

RE-C153 r4/G5/N1; original baseline1668/review1677; preserve all nine canonical COMPLETED starts1669–1677 below. Cycle9/10, interval0/1, next1678/final mandatory review1678 at10/10, then honest closure/reselection even if partial. Same resource/session-bound PORT_ONLY guardian closed-progress checkpoint; original four acceptance groups unchanged. R3 adds session guardian admission, owning module path guard/named ValueError catches, grant-census digest, immediate in-process fault snapshot and current-schema EOF. Core writer14776/reader20884/control13304/EOF8688, source-derived10090/[568], successful dismiss/reopen and837-byte checkpoint equality accepted. Consumed-input identity/full child fault and process/input-pin envelope/actual required-source recovery/accurate docs and path-refusal regression remain incomplete;15 encoded mismatch dimensions do not prove source completeness. R3 superseded, cycle NOT closed; no reset/autosave/native persistence/C152 recertification.

RE-C152 CLOSED PARTIAL finalr4 at10/10, full1659–1668; ten canonical COMPLETED starts/bodies preserved under reviews/archive/RE-C152/. Clear bytes remain undelivered to presentation; effectless output, real mutable-edge fault/full snapshots, exact-source recovery and product/text/game-session identity agreement remain incomplete. Six live tests are opt-in but an unguarded refuse test still prevents blanket background-suite certification. C150/C151 remain acknowledged CLOSED PARTIAL. Optimization UNMEASURED; whole project incomplete.

Current review reviews/review-RE-C153-r3.md; verbatim r3 plan/all-nine-start REPORTS/disposition reviews/archive/RE-C153/; recovery reviews/transitions/RE-C153-r3-to-r4.pre-revision.json; ready revision receipt LAST reviews/transitions/RE-C153-r3-to-r4.json. Parent verifies authentic completed specialist bridge then verify-revision/revise, aligns sole STATE/NEXT1677 to r4/G5/N1; no reset, activate or closed-cycle reporter. C152 reporting already acknowledged. Pending workflow/status remain default-owned. No new start recorded by this revision. GLOBAL_PLAN/USER_ACTIONS/LOOP intentionally unchanged under bounded writable list; stale C152-open prose is superseded by this live plan/review/receipt.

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

<!-- re-start {"iteration": 1675, "iteration_id": "Iteration1675", "cycle_id": "RE-C153", "started_utc": "2026-11-05T08:47:59.793490+00:00"} -->

<!-- re-report {"iteration": 1675, "iteration_id": "Iteration1675", "cycle_id": "RE-C153", "outcome": "completed", "body_sha256": "c501261b0ed28bee050f786b8d4bc32078008cf91e284321128eddc9f08b5bd8"} -->
# Iteration1675 — RE-C153 r3 (допуск только для стража, снимок оценки, мгновенный снимок сбоя)

## 1. Чекпойнт допускается только для цели-стража

`save`/`resume` вызывают `_require_guardian_profile()`: сессия на **другой** клетке (`131,115`)
получает отказ `the progress checkpoint supports only l93_4 at [103, 122] in RL_5, not l93_4 at
[131, 115] in RL_5` и файла не создаёт (закреплено).

## 2. `ValueError` из защиты путей больше не вылетает

Обработчики `save`, `load` и `--resume-checkpoint` ловят `ValueError`, поэтому защита путей — это
строка `Refused: …`, а не трейсбек (закреплено тестом, который проверяет отсутствие `Traceback`).

## 3. Снимок оценки связан с идентичностью

Документ содержит `evaluation_sha256` — дайджест по отсортированному упакованному списку
`item_grants`, который читает оценка. Подмена дайджеста даёт отказ `checkpoint evaluation snapshot
does not match the configured packaged grants`. Размер документа — 837 байт.

## 4. Мгновенный снимок сбоя

Помощник сбоя теперь фиксирует байты, закоммиченное состояние и страницу **сразу** после сбоя, до
восстановления: `immediate_bytes_equal_before: true`, `immediate_state {'soul_povtor': 2.0}`,
`immediate_page None`.

## 5. Запись полнее

`checkpoint-join.json` теперь включает читателя через EOF (Page 10090, файл не изменён), полные
записи процессов (`exits_zero: true`, `stderr_empty: true`) и восстановление обязательного источника
(нет пути → exit 2 без страницы; после возврата тех же байтов — тот же вызов в другом pid → Page 10090).

Набор: **872 OK** (было 869), пол `test_placed_checkpoint.py` 22.
<!-- /re-report -->

<!-- re-start {"iteration": 1676, "iteration_id": "Iteration1676", "cycle_id": "RE-C153", "started_utc": "2026-11-05T09:18:00.752940+00:00"} -->

<!-- re-report {"iteration": 1676, "iteration_id": "Iteration1676", "cycle_id": "RE-C153", "outcome": "completed", "body_sha256": "a1909723216b9fbb3070ade8aef17fd58f070704d9761dbefd92ede9525d0364"} -->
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
<!-- /re-report -->

<!-- re-start {"iteration": 1677, "iteration_id": "Iteration1677", "cycle_id": "RE-C153", "started_utc": "2026-11-05T09:47:02.337747+00:00"} -->

<!-- re-report {"iteration": 1677, "iteration_id": "Iteration1677", "cycle_id": "RE-C153", "outcome": "completed", "body_sha256": "b60991206e8bad29c62ea78f38c2051dd34a1099040b8f8d0723f0ecaa9277aa"} -->
# Iteration1677 — RE-C153 r3 (матрица идентичности из 15 измерений)

Обзор r2 сомневался, что идентичность действительно связывает потреблённый снимок оценки. Ответ —
по каждому измерению отдельно, реальными процессами читателя.

| измерение (по одному) | exit | страница | сообщение |
|---|---|---|---|
| контроль (без изменений) | 0 | **Page 10090** | — |
| `Saves\slot1.sav` | 2 | нет | `checkpoint resource identity …` |
| `levels\lvl\l93_4.lvl` | 2 | нет | то же |
| `scripts\dialogs\scen2\37_1_soul.age.cs` | 2 | нет | то же |
| `sdb\dialogs\dialogsphrases.sdb` | 2 | нет | то же |
| `day_night` | 2 | нет | `checkpoint session 'day_night' …` |
| `days_from_beginning` | 2 | нет | то же |
| `dialog_enabled` | 2 | нет | то же |
| `seed` | 2 | нет | то же |
| identity `level` / `target` / `area_key` / `seed` | 2 | нет | `checkpoint identity …` |
| `evaluation_sha256` | 2 | нет | `checkpoint evaluation snapshot …` |
| `profile` | 2 | нет | `checkpoint profile …` |
| `schema` | 2 | нет | `checkpoint schema 1 is not supported` |

`all_refused: true`, `every_dimension_named: true`. Контроль доходит до Page 10090 без отказа.

## Исправленный дефект зонда

Первый прогон передавал в stdin литерал `quit\n` (обратный слэш-n), из-за чего контроль записал
ложный отказ `unknown command`. Теперь контроль читает `inspect` + `quit` и чист.

Матрица закреплена тестом **в процессе** — все четыре ресурса, все четыре поля идентичности, дайджест
и схема. Набор: **874 OK** (было 873), пол `test_placed_checkpoint.py` 24.
<!-- re-start {"iteration": 1678, "iteration_id": "Iteration1678", "cycle_id": "RE-C153", "started_utc": "2026-11-05T10:17:00.000000+00:00"} -->

### Iteration1678 (RE-C153 r4)

# Iteration1678 — RE-C153 r4 (реальные дефекты обзора r3 и вход в честное закрытие)

Обзор r3 назвал четыре реальных дефекта. Три исправлены, четвёртый честно зафиксирован.

## 1. Пустой тест исправлен

`test_an_outside_path_is_a_named_refusal_in_the_loop` объявлял внешний путь, но сохранял в
настроенный файл проекта — то есть ничего не проверял. Теперь тест **выбирает**
`session.checkpoint_path = outside`, отвечает на закрытие (`568`, потому что `run` открывает
страницу сам) и требует `Refused: output must stay inside the resolved project root`, отсутствие
`Traceback` и отсутствие файла по внешнему пути.

## 2. Противоречивая документация исправлена

`replay/README.md` утверждал `schema 1` / профиль `-v1` / три члена / 748 байт. Теперь: `schema 2`,
профиль `-v2`, блок сессии, `evaluation_sha256`, **четыре** связанных члена, единственная
допустимая цель и **837 байт**.

## 3. Записи процессов полнее

`checkpoint-join.json` хранит `stdin` и полный `stdout` каждого процесса (писатель 14 строк,
читатель 17), рядом с argv/pid/exit/stderr. Писатель pid **6880**, читатель **19892**, `equal: true`.

## 4. Что не исправлено — сказано прямо

- дайджест привязывает упакованный список грантов, а не весь `scripts.pak`;
- «восстановление обязательного источника» возвращает файл чекпойнта, а не упакованный источник;
- сбой записи проверяется в процессе, не в дочернем процессе.

Набор: **874 OK**, пол `test_placed_checkpoint.py` 24 (дело заменено, не добавлено).

Цикл находится на жёстком потолке 10 стартов — следующий шаг — честное закрытие и выбор новой
задачи.
<!-- /re-report -->

<!-- re-report {"iteration": 1678, "iteration_id": "Iteration1678", "cycle_id": "RE-C153", "outcome": "completed", "body_sha256": "35bfed38ad90fae70cf1173f1cd5581903117f898610c7e81da5112ea5f1e13e"} -->
# Iteration1678 — RE-C153 r4 (реальные дефекты обзора r3 и вход в честное закрытие)

Обзор r3 назвал четыре реальных дефекта. Три исправлены, четвёртый честно зафиксирован.

## 1. Пустой тест исправлен

`test_an_outside_path_is_a_named_refusal_in_the_loop` объявлял внешний путь, но сохранял в
настроенный файл проекта — то есть ничего не проверял. Теперь тест **выбирает**
`session.checkpoint_path = outside`, отвечает на закрытие (`568`, потому что `run` открывает
страницу сам) и требует `Refused: output must stay inside the resolved project root`, отсутствие
`Traceback` и отсутствие файла по внешнему пути.

## 2. Противоречивая документация исправлена

`replay/README.md` утверждал `schema 1` / профиль `-v1` / три члена / 748 байт. Теперь: `schema 2`,
профиль `-v2`, блок сессии, `evaluation_sha256`, **четыре** связанных члена, единственная
допустимая цель и **837 байт**.

## 3. Записи процессов полнее

`checkpoint-join.json` хранит `stdin` и полный `stdout` каждого процесса (писатель 14 строк,
читатель 17), рядом с argv/pid/exit/stderr. Писатель pid **6880**, читатель **19892**, `equal: true`.

## 4. Что не исправлено — сказано прямо

- дайджест привязывает упакованный список грантов, а не весь `scripts.pak`;
- «восстановление обязательного источника» возвращает файл чекпойнта, а не упакованный источник;
- сбой записи проверяется в процессе, не в дочернем процессе.

Набор: **874 OK**, пол `test_placed_checkpoint.py` 24 (дело заменено, не добавлено).

Цикл находится на жёстком потолке 10 стартов — следующий шаг — честное закрытие и выбор новой
задачи.
<!-- /re-report -->
