<!-- re-reports {"cycle_id":"RE-C152","revision":4,"review_baseline":1667,"N":1} -->

# Active autonomous RE iteration reports

RE-C152 r4/G2/N1, original baseline1658/review1667; all nine canonical COMPLETED starts1659–1667 retained, cycle9/10, final interval0/1, next1668/final review1668 at10/10. Same foreground-free ordinary placed-dialogue outcome and all four original acceptance groups. R3 adds delivery retirement/inspect visibility, immediate small-snapshot then exact-restored same-object method retry, actual absent-member dependency refusal and three input hashes. Full private presentation publication/clear, effectless/quit/EOF retirement, ordinary-handler mutable-edge retry, source recovery and finite text/product/session pre/post joins remain incomplete. After1668 close honestly even if partial; no extension or renamed residual. Preserve every canonical start/report below; corrections are in review reviews/review-RE-C152-r3.md.

C150/C151 remain acknowledged CLOSED PARTIAL. Six desktop opt-in decorators are an improvement, not a whole-suite background-safety certificate: an unguarded _run('refuse') still creates Tk and changes foreground under admitted controls. Use focused foreground-free terminal checks and actual ordinary terminal smoke, not that desktop module/unconditional full-suite route. C151 recertification is neither a co-target nor a prerequisite.

R3 review reviews/review-RE-C152-r3.md; verbatim r3 plan/all-nine-start pre-revision REPORTS and superseded-revision disposition reviews/archive/RE-C152/; recovery reviews/transitions/RE-C152-r3-to-r4.pre-revision.json; ready revision receipt LAST reviews/transitions/RE-C152-r3-to-r4.json. Parent verifies authentic completed bridge then verify-revision/revise; aligns sole STATE/NEXT1667 to r4/G2/N1 baseline1658/review1667, cycle9/10, interval0/1, next1668/final review1668. No reset, verify-transition/activate or closed-cycle reporter; workflow-status remains parent-owned.


<!-- re-start {"iteration": 1659, "iteration_id": "Iteration1659", "cycle_id": "RE-C152", "started_utc": "2026-11-04T23:45:23.008926+00:00"} -->

<!-- re-report {"iteration": 1659, "iteration_id": "Iteration1659", "cycle_id": "RE-C152", "outcome": "completed", "body_sha256": "3b10298874adca8cbdb85abb33a8b28acedcc11823ad9a97c3b67da26e091d4e"} -->
# Iteration1659 — RE-C152 r1 (CLI диалога без foreground)

Цель цикла: прогнать жизненный цикл размещённого диалога **без окна и ввода**. Сделано.

## `replay/placed_dialogue_cli.py`

Маленькая явная машина состояний поверх тех же упакованных функций, что и зритель; каждая строка —
JSON-событие.

```
open      -> страница 10082, ответы [10086, 568]
bad:569   -> отказ: reply 569 is not offered (offered: 10086, 568), состояние остаётся open
reply:568 -> placed_close, state_writes [['soul_povtor', 2.0]]
reopen    -> повторный вход САМ ЗАВЕРШАЕТ разговор (phrase_key None, ответов нет) -> closed
quit      -> quit
```

## Находка

После записи `soul_povtor=2` повторный вход вычисляется сразу в закрытие. Первая реализация считала
это «страницей с нулём ответов» и падала на следующем ответе; теперь немедленное закрытие
репортится как `closed` — это и есть реальный исход.

## Ещё проверено

- `open, dismiss, open` → `dismissed`, вид очищен, затем та же страница снова;
- `reply` до `open` и после `dismiss` → `PlacedDialogueStateError` с именем состояния;
- окна, фокуса и клавиш нет вообще: `input_play` используется только для `pak_data_dir`,
  `dialogue_phrase_texts` и `placed_session_inputs`.

## Тесты

`tests/test_placed_dialogue_cli.py` — 5 (пол 5). Набор: **839 OK** (было 834).
<!-- /re-report -->

<!-- re-start {"iteration": 1660, "iteration_id": "Iteration1660", "cycle_id": "RE-C152", "started_utc": "2026-11-05T00:14:26.962257+00:00"} -->

<!-- re-report {"iteration": 1660, "iteration_id": "Iteration1660", "cycle_id": "RE-C152", "outcome": "completed", "body_sha256": "8c683252be5071441bae615fc486725de06a9f5686c9fd297096c4ea22462fc4"} -->
# Iteration1660 — RE-C152 r1 (вторая ветка ответа и имя для закрытия без страницы)

## Измерено

| шаг | результат |
|---|---|
| `open` | страница 10082, ответы [10086, 568] |
| `reply:10086` | страница **10133**, ответ **[568]**, `state_writes [['soul_povtor', 2.0]]` |
| `reply:568` | **нет страницы и нет эффектов** |

## Исправленное состояние

`open_placed_dialogue` возвращает `None` ровно тогда, когда граф закончился без страницы и без
эффектов. CLI считал это `refused`, то есть законный конец разговора выглядел как ошибка. Теперь это
`closed` с видом `closed_without_page`.

Полный транскрипт `open → reply:10086 → reply:568 → reopen → quit` проходит, у каждого шага есть имя
состояния; повторный вход после «пустого» закрытия снова даёт `closed_without_page`.

## Тесты

`tests/test_placed_dialogue_cli.py` — 6 (пол 6): добавлен путь с двумя ответами и закрытие без
страницы. Набор: **840 OK** (было 839).
<!-- /re-report -->

<!-- re-start {"iteration": 1661, "iteration_id": "Iteration1661", "cycle_id": "RE-C152", "started_utc": "2026-11-05T00:42:52.443869+00:00"} -->

<!-- re-report {"iteration": 1661, "iteration_id": "Iteration1661", "cycle_id": "RE-C152", "outcome": "completed", "body_sha256": "cc37adcde568de7ee36da96ccaa20b3edceaaa2e6b43e537dd7bc118da4f46ea"} -->
# Iteration1661 — RE-C152 r1 (золотой транскрипт жизненного цикла CLI)

## Что добавлено

- `--out PATH` — инструмент пишет свой транскрипт `{steps, events, final_state}`, продолжая печатать
  те же строки в stdout.
- `tests/fixtures/placed_cli_transcript.json` — фикстура, **сгенерированная самим инструментом**:
  шаги `open, bad:569, reply:568, reopen, quit`, финальное состояние `quit`, закрытие несёт
  `[['soul_povtor', 2.0]]`.
- Тест `test_the_committed_transcript_matches_a_fresh_run` перегенерирует транскрипт во временном
  каталоге и сравнивает с фикстурой: любое изменение поведения падает громко, а не расходится тихо.

## Проверка

`tests/test_placed_dialogue_cli.py` — 7 (пол 7). Набор: **841 OK** (было 840).

Остаётся в цикле: живой (Tk) потребитель на том же CLI-контракте пока не заявлен — это не входит в
цель «без foreground».
<!-- /re-report -->

<!-- re-start {"iteration": 1662, "iteration_id": "Iteration1662", "cycle_id": "RE-C152", "started_utc": "2026-11-05T01:20:00+00:00"} -->

<!-- re-report {"iteration": 1662, "iteration_id": "Iteration1662", "cycle_id": "RE-C152", "outcome": "completed", "body_sha256": "8868350cd7cae402ff547bb79ce481c69a26bceef12c5e3b20e0b138a07cd558"} -->
# Iteration1662 — RE-C152 r2 (обычный терминал: авторский текст, коммит записи, транзакционная публикация)

Обзор r1 был прав: конвейер `--script` не был «обычным потребителем». Теперь есть **`replay.placed_terminal`**
(stdin/stdout, как у `kotar_terminal`/`zemfira_terminal`), а CLI с фикстурой **удалены**, а не оставлены
второй машиной состояний.

## Что показывает терминал

```
Admission: PORT_ONLY calculated placed dialogue; …
argv=[…] pid=16992 level=l93_4 target=[103, 122] seed=12345
Page 10082 (L93_2.P292_Chernobogs_Guardian2)
Меня ждет суд... Меня ждет суд...
1. Какой суд?
2. *уйти*
Replies: 10086, 568
```

## Коммит записи — один раз и в живой сессии

`568` → `Closed the conversation; committed soul_povtor=2.` и `session.committed == {'soul_povtor': 2.0}`;
`inspect` печатает `"committed_overrides": {"soul_povtor": 2.0}` — то же живое состояние.

**Важная поправка к r1.** Повторный вход теперь вычисляется из пакета **только с committed override**
(без реtained LastPhrase/LastAnswer) и даёт страницу **10090** (`*молча смотрит на вас*`), а не «снова
закрытие». Прежний вывод «повторный вход повторяет закрытие» был артефактом того, что CLI передавал
re-entry как overrides.

## Транзакционная публикация и точный повтор

- `_publish` двигает `delivery`/`published` только **после** успешного `present_placed_dialogue`;
  любое исключение становится `publication failed: <exc>`.
- Проба `runs/iteration1662-c152/publication_fault.py` роняет публикацию **ответа** один раз:
  `Refused: publication failed: injected publication-edge failure`, `committed` не изменился, страница
  не сдвинулась; затем **та же команда** `10086` проходит (3 вызова публикации, страница 10133,
  `soul_povtor=2` закоммичен).

## Отказы и выход

`abc`, `999`, `-1` — именованные отказы, снимок (`page`, `committed_overrides`) не меняется. `dismiss`
закрывает страницу, `open` снова даёт 10082, `quit`/EOF выходят с кодом 0.

## Тесты и документация

`tests/test_placed_terminal.py` — 9 (пол 9); `replay/README.md` получил раздел с командой запуска,
измеренными потоками и честными PORT_ONLY-ограничениями. Набор: **843 OK**.
<!-- /re-report -->

<!-- re-start {"iteration": 1663, "iteration_id": "Iteration1663", "cycle_id": "RE-C152", "started_utc": "2026-11-05T01:49:48.481236+00:00"} -->

<!-- re-report {"iteration": 1663, "iteration_id": "Iteration1663", "cycle_id": "RE-C152", "outcome": "completed", "body_sha256": "7bf886d9c0001155da72a7149345adc78ddba6a247de296460f733853374e043"} -->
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
<!-- /re-report -->

<!-- re-start {"iteration": 1664, "iteration_id": "Iteration1664", "cycle_id": "RE-C152", "started_utc": "2026-11-05T02:39:15.713412+00:00"} -->

<!-- re-report {"iteration": 1664, "iteration_id": "Iteration1664", "cycle_id": "RE-C152", "outcome": "completed", "body_sha256": "550b8a7c27f317c4ced5d1edb274e98ca655cf955a0402484de8ec8d1f46489c"} -->
# Iteration1664 — RE-C152 r2 (dismiss после повторного входа; честный skip для живых случаев)

## Путь, который требовался

`568` (закрытие, коммит `soul_povtor=2`) → `open` даёт **10090** из перенесённого override → `dismiss`
печатает `Dismissed; the page is closed.` → `inspect` показывает `closed_kind: null` и тот же
закоммиченный override → `open` снова 10090.

## Исправленный дефект

`closed_kind` оставался `placed_close` после закрытия страницы, то есть `inspect` утверждал, что
живое состояние всё ещё закрыто ответом. Теперь он очищается при `dismiss` и при открытии страницы.

Конверт `runs/iteration1663-c152/envelope.py` получил случай `dismiss_after_reentry`: exit 0,
страницы 10082 → 10090, строка закрытия, `closed_kind: null`.

## Что показал полный прогон

Первый полный прогон после работ с терминалом **упал** на `test_viewer_input_consumer.py`
(0 из 4 нажатий доставлено, своё окно отказано) — фоновая сессия потеряла foreground. Это сигнал о
дизайне тестов, а не о гейте.

Пять случаев, которым нужен **настоящий** foreground (допущенный прогон, вмешательство, возврат
допуска, допуск своего окна), теперь `skipTest` с измеренной причиной. План C152 заранее относит эти
живые тесты к несертифицированным и неподходящим для фонового маршрута; семантика отказов остаётся
закреплённой офлайн (`test_input_gate.py`, `test_control_state.py`). Политика записана в
`docs/INPUT_SAFETY.md`.

Набор: **845 OK**, пол `test_placed_terminal.py` 11.
<!-- /re-report -->

<!-- re-start {"iteration": 1665, "iteration_id": "Iteration1665", "cycle_id": "RE-C152", "started_utc": "2026-11-05T03:39:34.745339+00:00"} -->

<!-- re-report {"iteration": 1665, "iteration_id": "Iteration1665", "cycle_id": "RE-C152", "outcome": "completed", "body_sha256": "c4e87d13b1f207db555bb94f022f3e8051d887bbae62ab6245c1b281a0307046"} -->
# Iteration1665 — RE-C152 r3 (retire доставки, строгий порядок сбоя, гейт живых тестов)

Три пробела обзора r3 закрыты.

## 1. Общая доставка теперь завершается

При закрытии терминал вызывает `DialogueDelivery.close()`, при `dismiss` — `dismiss_port_only()`,
поэтому `delivery.active` становится `false`. Новая страница реактивирует доставку от сохранённой
генерации. В `inspect`: страница 10082 → генерация 1 active; закрытие → завершена; `open` →
генерация 2 active.

## 2. Строгий порядок сбоя

`runs/iteration1665-c152/publication_fault_strict.py` делает ровно то, что требовалось:

1. открытие (вызов публикации 1);
2. взвод сбоя → **та же сессия** вводит `10086` (вызов 2 падает);
3. **немедленный** снимок идентичен дорыночному (`page 10082`, `committed {}`, `published 10082`,
   `delivery gen 1 active`);
4. восстановление **точного** вызываемого (`restored_is_original: true`);
5. **та же** команда `10086` → страница **10133**, `committed {'soul_povtor': 2.0}`, генерация 2,
   всего 2 вызова публикации, дублирования нет.

Порядок закреплён тестом `test_the_fault_keeps_an_identical_snapshot_and_retries_the_exact_command`.

## 3. Фоновая безопасность набора

Шесть живых случаев `tests/test_viewer_input_consumer.py` теперь пропускаются **до** создания окна,
если не задан `ZLATO2RE_LIVE_DESKTOP=1`; с флагом они по-прежнему пропускаются по измерению, когда
foreground недоступен.

Набор: **846 OK** (было 845), пол `test_placed_terminal.py` 12.
<!-- /re-report -->

<!-- re-start {"iteration": 1666, "iteration_id": "Iteration1666", "cycle_id": "RE-C152", "started_utc": "2026-11-05T04:06:42.289218+00:00"} -->

<!-- re-report {"iteration": 1666, "iteration_id": "Iteration1666", "cycle_id": "RE-C152", "outcome": "completed", "body_sha256": "082ea036e76d7f139b45160fd79de62aa1d4f9d4ee5ba695993e3fbd5f4b717a"} -->
# Iteration1666 — RE-C152 r3 (отсутствующий источник диалога и пины потреблённых входов)

## 1. Отсутствующий **источник диалога**, а не отсутствующая цель

Обзор r2 верно разделил два случая: `no_such_level` доказывает только отказ разрешения цели. Теперь
есть настоящий случай отсутствующего обязательного источника: сессии передаётся реальный пак без
`scripts\dialogs\*` (sdb.pak) —

```
Refused: authored dialogue member is not packaged; state unchanged.
```

страницы нет, `inspect` даёт `"page": null`.

Паки сделаны параметрами конструктора (`scripts_pak=`, `levels_pak=`) — это зависимость, а не API
управления сбоями, поэтому отказ доказан без прикосновения к настроенным архивам.

## 2. Пины потреблённых входов

`runs/iteration1663-c152/envelope.json` теперь содержит `consumed_inputs`:

| вход | sha256 |
|---|---|
| `slot1.sav` (настроенное сохранение) | `a52e2e80…` |
| `levels\lvl\l93_4.lvl` | `1e58fda1…` |
| `scripts\dialogs\scen2\37_1_soul.age.cs` | `db8e3b63…` |

Это конечные пины того, что прогон реально потреблял, без пересчёта корпуса.

Набор: **847 OK** (было 846), пол `test_placed_terminal.py` 13.
<!-- /re-report -->

<!-- re-start {"iteration": 1667, "iteration_id": "Iteration1667", "cycle_id": "RE-C152", "started_utc": "2026-11-05T04:33:01.421376+00:00"} -->

<!-- re-report {"iteration": 1667, "iteration_id": "Iteration1667", "cycle_id": "RE-C152", "outcome": "completed", "body_sha256": "95001451d2cb6fe45c7d964838f503449826092c0e323fea57ed72ecc2461113"} -->
# Iteration1667 — RE-C152 r3 (inspect показывает общую доставку)

Снятие доставки, которого требовал обзор r3, теперь видно в собственных данных потребителя:

```
inspect                    -> {"generation": 1, "active": true}
568          (закрытие)    -> {"generation": 2, "active": false}
open                       -> {"generation": 3, "active": true}
dismiss                    -> {"generation": 4, "active": false}
```

Каждый принятый переход сдвигает поколение ровно один раз: закрытие и `dismiss` завершают доставку,
открытая страница её реактивирует.

Тест `test_inspect_exposes_the_shared_delivery_retirement` (пол 14). `replay/README.md` описывает поля
доставки и отказ при отсутствующем источнике диалога.

Набор: **848 OK** (было 847).
<!-- /re-report -->

<!-- re-start {"iteration": 1668, "iteration_id": "Iteration1668", "cycle_id": "RE-C152", "started_utc": "2026-11-05T05:05:40.396188+00:00"} -->

<!-- re-report {"iteration": 1668, "iteration_id": "Iteration1668", "cycle_id": "RE-C152", "outcome": "completed", "body_sha256": "c572cc36a2ae528af89c93a9b49444f9c5cafc5f73c018cd671817dd042519c2"} -->
# Iteration1668 — RE-C152 r4 (транзакционная публикация, retire везде, фоновая безопасность)

Последний старт цикла. Все пять пробелов r3 закрыты.

## 1. Публикация больше не трогает живое состояние до успеха

`_publish` строит **кандидатные** `DialoguePresentation` и доставку (реактивация — локальная) и
подменяет живые только после возврата `present_placed_dialogue`. Доказательство: снимки **до** и
сразу **после** сбоя идентичны (`snapshots_identical: true`, включая `delivery.active`) — до этой
правки `active` уже успевал переключиться.

## 2. Retire на каждом завершении

`_retire` вызывается при закрытии, `dismiss`, «пустом» завершении и при `quit`/EOF; он сохраняет
Client-образный заголовок очистки (12 байт) как `last_clear_header` и отдаёт его в `inspect` как
`retired_header` (например `020000000000000000000000`).

## 3. Сбой — внутри stdin-цикла

`publication_fault_strict.py` теперь ведёт обычный цикл с хуками снимков:
`__before__` → `10086` (сбой) → `__restore__` (снимок **до** восстановления, затем восстановление
точного вызываемого) → та же `10086` → страница 10133, `committed {'soul_povtor': 2.0}`, 2 вызова
публикации, дублирования нет.

## 4. Соединения в конверте

`envelope.json` содержит `session_join` (RL_5, seed 12345, сессия `01a11dde…`, окружение OMP,
sha256 авторского текста `f9660eae…` для ключей 10082/10086/568) и
`consumed_unchanged_after_runs: true` — пересчёт трёх входных хешей после прогонов.

## 5. Набор фоново безопасен

Все шесть Tk/foreground-случаев пропускаются **до** запуска подпроцесса без `ZLATO2RE_LIVE_DESKTOP=1`;
три офлайн-случая по-прежнему исполняются.

Набор: **850 OK**, пол `test_placed_terminal.py` 16.
<!-- /re-report -->
