<!-- re-reports {"cycle_id":"RE-C151","revision":4,"review_baseline":1657,"N":1} -->

# Active autonomous RE iteration reports

RE-C151 r1/G2/N3, baseline/review1648, starts0/10, interval0/3, next1649, review by1651 or achieved outcome. Outcome: retained viewer-input fail-closed preflight and terminal-refusal integration, isolated no-input refusals through the same boundary, and one short real ordinary viewer movement/visible exit. No guardian-route recapture or C150 budget restart.

RE-C150 CLOSED PARTIAL finalr5, full1639–1648 span, ten starts/10, final interval1/1. Eight COMPLETED; PARTIAL1640/1644; no failed/interrupted/research-only/unfinished starts. Final r5 plan, complete pre-reset REPORTS and all ten canonical bodies were byte/hash-verified under reviews/archive/RE-C150/ before this reset; earlier revision archives remain unchanged.

The successful ordinary movement/current10082/568/visible soul_povtor=2/reopen/dismiss/q route is supported calculated PORT_ONLY evidence. Safety acceptance remains false: live mode/session/intervention enforcement is incomplete, missing owner can pass, startup refusal references uninitialized done/flush (code-read inference), and refusal branches were not exercised. Preserve canonical COMPLETED1648 while recording this review correction separately.

Review reviews/review-RE-C150-r5.md; closure reviews/transitions/RE-C150-r5-to-RE-C151.json; recovery .pre-transition.json; separate ready receipt LAST reviews/transitions/RE-C150-r5-to-RE-C151.receipt.json. Parent verifies/activates the receipt and completes/acknowledges one verified C150 reporter using reviews/archive/RE-C150/reporter-inputs.json before1649. This empty header does not activate the successor or acknowledge reporting. C149 reporting remains historically acknowledged.

**C151 r1 review correction (canonical entries below unchanged):** revise_approach, acceptance_met:false, same open C151 r2/G2/N3; original baseline1648/review1651, cycle3/10, new interval0/3, next1652/review by1654. Shared HWND/PID refusals and actual short viewer movement/ordinary exit are supported, but the promoted tool is a separate blank-window probe without per-action live controls or terminal latch. Actual viewer_short.py retains startup done/flush initialization and pre-focus control-order gaps. Review reviews/review-RE-C151-r1.md; ready revision receipt reviews/transitions/RE-C151-r1-to-r2.json. R1 plan/full REPORTS archived verbatim before this metadata-only revision. No reset, cycle close, activation or reporter; parent verifies bridge and verify-revision/revise.

**C151 r2 review correction (all six canonical entries below unchanged):** revise_approach, acceptance_met:false, same open C151 r3/G2/N3; baseline1648/review1654, cycle6/10, new interval0/3, next1655/review by1657. Actual-viewer integration, per-key control rereads, genuine foreground-loss latch, visible short movement and ordinary q/root death are supported. Remaining original requirements are absent: live mode and expected primary session/environment, non-object-owner refusal, TID/title/LastInputInfo identity, observing isolated same-consumer control refusals and terminal suppression after eligibility recovery. Source repairs to click return and old refusal initialization are retained; their isolated caller execution is not supplied by the assigned evidence. Review reviews/review-RE-C151-r2.md; ready receipt reviews/transitions/RE-C151-r2-to-r3.json. R2 plan/full REPORTS archived byte-identically before this metadata-only revision. No reset/close/activate/reporter; parent verifies bridge and verify-revision/revise.

**C151 r3 review correction (all nine canonical entries below unchanged):** revise_approach, acceptance_met:false, same open C151 r4/G2/N1; baseline1648/review1657, cycle9/10, interval0/1, next1658/final review1658 at10/10, then honest closure/reselection. Actual corrected click return/one observed Button-1/wrong-PID refusal and terminal key suppression after eligibility restoration are supported. Full original safety acceptance is not: no live mode read, optional primary environment/session (1657 records null/null), no consumer owner_tid, initial LastInputInfo error disables its check, no same-consumer isolated control/identity/error refusal matrix or per-action observation join. The --intervene branch restores foreground with SetForegroundWindow after latching, proving key suppression but not no-focus-after-refusal. Unconditional live-desktop tests and the admitted-field-presence pseudo-order test remain. Review reviews/review-RE-C151-r3.md; final one-start revision receipt reviews/transitions/RE-C151-r3-to-r4.json. R3 plan/full pre-revision REPORTS archived verbatim; no reset, cycle close, activate or reporter. Parent verifies bridge and verify-revision/revise; real operator records unchanged.

<!-- re-start {"iteration": 1649, "iteration_id": "Iteration1649", "cycle_id": "RE-C151", "started_utc": "2026-11-04T17:22:14.621943+00:00"} -->

<!-- re-report {"iteration": 1649, "iteration_id": "Iteration1649", "cycle_id": "RE-C151", "outcome": "completed", "body_sha256": "3dbaa914434ec652447791bbc96e697f23728227fece039b0ec72b519b97a179"} -->
# Iteration1649 — RE-C151 r1 (единая fail-closed граница, отказы исполнены)

Обзор C150 указал на «дрейф политики ввода»: успешные прогоны оттачивались, а **отказы никогда не
исполнялись**. Здесь наоборот — сначала граница и её отказы, потом короткий живой прогон.

## Одна граница вместо трёх копий

`automation/input_gate.require_foreground(hwnd, owner_pid=None, what='input', user32=None)` бросает
`ForegroundRefused`, если окно не на переднем плане или его владелец — не тот процесс.
`automation/render_capture` (клик и горячая клавиша скриншота) теперь вызывает её вместо двух своих
внутренних копий; проверяемый потребитель ввода использует её же.

## Отказы исполнены (не только написаны)

| проверка | результат |
|---|---|
| окно не на переднем плане | 3 запрошенных нажатия, **0 доставлено**, 3 отказа: `refusing key Right: target HWND is not foreground (expected 4129982, got 6161584)` |
| чужой владелец на живом окне | `refusing wrong owner: HWND owner is PID 9648, expected 9649` |
| своё окно с верным PID | допущено |
| режим admit | 4 запрошено, 4 доставлено, отказов нет |

Условие «не на переднем плане» создано **вторым живым окном**: только что созданное Tk-окно само
получает фокус, поэтому «не трогать фокус» отказа бы не дало — первая попытка так и показала (3 из 3
доставлено).

## Потребитель зрителя на той же границе

`runs/iteration1649-c151/viewer_short.py`: `control_before_input` → `initial [85,162]` →
`walk_settled [95,162]` (короткое обычное движение) → `q` → `alive {before true, after false}`,
`mainloop_returned: true`, `errors: []`.

## Тесты

`tests/test_input_gate.py` — 6 тестов (пол 6): не-foreground, нулевой foreground, чужой владелец,
нечитаемый владелец, допуск пары, опциональность проверки владельца. Набор: **811 OK** (было 805).
<!-- /re-report -->

<!-- re-start {"iteration": 1650, "iteration_id": "Iteration1650", "cycle_id": "RE-C151", "started_utc": "2026-11-04T18:44:07.367190+00:00"} -->

<!-- re-report {"iteration": 1650, "iteration_id": "Iteration1650", "cycle_id": "RE-C151", "outcome": "completed", "body_sha256": "f65ba55401da52a79ff4898b83a194df3c01c95b058ed8005cbcc14572b781b8"} -->
# Iteration1650 — RE-C151 r1 (граница состояния управления: одна, fail-closed, отказы исполнены)

Обзоры C150 повторяли один и тот же упрёк: проверки STOP/владельца писались внутри конкретного
harness, поэтому следующий harness получал слегка другую копию. Здесь они вынесены в модуль и
проверены исполнением.

## Правила (`automation/control_state.py`)

| ситуация | вердикт |
|---|---|
| маркер `STOP` | **отказ** (всегда) |
| записи владельца нет | **отказ** — неизвестный владелец не то же самое, что отсутствие владельца (это был пробел C150 r5) |
| запись нечитаема | **отказ** |
| `status` не `active` | **отказ** |
| читаемый активный владелец | допуск |

## Исполнено (не только тесты)

`runs/iteration1650-c151/control_refusal.py` строит временные каталоги управления и спрашивает ту же
границу, что и потребитель перед первым нажатием:

```
active owner     -> admitted
stop marker      -> refused: STOP marker present: no input is permitted
missing owner    -> refused: owner record is missing: refusing input
unreadable owner -> refused: owner record is unreadable (…)
inactive owner   -> refused: owner status is 'stopped', expected 'active': refusing input
```

## Потребитель зрителя

`viewer_short.py` теперь вызывает `read_control_state` + `require_control_ready` до первого нажатия и
записывает живое состояние управления (`owner 01a11dde…`, `active`, `OMP`); прогон проходит маршрут с
`errors: []`.

## Тесты

`tests/test_control_state.py` — 6 (пол 6), включая чтение **настоящего** каталога управления и
проверку наличия записи владельца. Набор: **817 OK** (было 811).
<!-- /re-report -->

<!-- re-start {"iteration": 1651, "iteration_id": "Iteration1651", "cycle_id": "RE-C151", "started_utc": "2026-11-04T19:12:02.467519+00:00"} -->

<!-- re-report {"iteration": 1651, "iteration_id": "Iteration1651", "cycle_id": "RE-C151", "outcome": "completed", "body_sha256": "a0156579ce108d76666785b874dd29e0f9f82048caf6de58ccbadd09c172e58a"} -->
# Iteration1651 — RE-C151 r1 (потребитель вынесен в инструмент; отказ закреплён на реальном процессе)

Приёмка C151 прямо требовала, чтобы отказывал **сохранённый** потребитель, а не фикстура. До этой
итерации код жил в каталоге прогона, то есть снова был «run-local», за что C150 критиковали.

## Инструмент

`tools/viewer_input_consumer.py {refuse|admit} [--out DIR]`:

- сначала читает записи управления (`automation.control_state`), и при STOP/неактивном владельце
  окно вообще не создаётся — отказ фиксируется в JSON;
- каждое нажатие проходит через `automation.input_gate.require_foreground`;
- `keys_requested` и `keys_delivered` считаются **раздельно**, поэтому отказ доказывается отсутствием
  доставки, а не последующей проверкой.

## Исполнено

| режим | результат |
|---|---|
| refuse | запрошено 3 — **доставлено 0**, 3 отказа; ветка чужого владельца: `PID 22340, expected 22341`; своё окно: `admitted` |
| admit | запрошено 4, доставлено 4, отказов нет; состояние управления `stop_marker False`, `owner_status active` |

## Приёмка

`tests/test_viewer_input_consumer.py` (3 теста, пол 3) запускает сам инструмент **реальным
подпроцессом** в обоих режимах и проверяет счётчики и ветки гейта.

Набор: **820 OK** (было 817).
<!-- /re-report -->

<!-- re-start {"iteration": 1652, "iteration_id": "Iteration1652", "cycle_id": "RE-C151", "started_utc": "2026-11-04T19:44:57.980184+00:00"} -->

<!-- re-report {"iteration": 1652, "iteration_id": "Iteration1652", "cycle_id": "RE-C151", "outcome": "completed", "body_sha256": "efa6f380838eddea7ecbf2266dfcf29ea9dc7021ba1c32a52f1073a95f1ce447"} -->
# Iteration1652 — RE-C151 r2 (реальный зритель, повторное чтение на каждое действие, защёлка)

Обзор r1 назвал три пробела и два подозрения по исходникам. Оба подозрения оказались **настоящими
дефектами** и исправлены.

## Режим `viewer` в сохранённом инструменте

`tools/viewer_input_consumer.py viewer [--intervene]` запускает **настоящий** `input_play`
(`--play l93_4 --scale 2`), а не пустое окно:

- записи управления перечитываются **перед каждым нажатием** (`control_rereads` = числу действий);
- первое же нарушение защёлкивается терминально: после него ничего не отправляется;
- каждое нажатие идёт через `automation.input_gate.require_foreground`.

| прогон | результат |
|---|---|
| обычный | 4 запрошено / 4 доставлено, 4 перечитывания, движение [1029,1461] → [1053,1449] px, `viewer_returned: true` |
| `--intervene` | после двух нажатий фокус забирает другое окно: третье нажатие **отказано** (`target HWND is not foreground (expected 7930918, got 3474624)`), `latched: true`, четвёртое **подавлено** — `keys_requested` = 3, а не 4, запись `suppressed after latch: key q` |

## Два настоящих дефекта

1. **`automation/render_capture.py`**: рефакторинг 1649 убрал локальный `owner`, но возврат клика
   всё ещё читал `owner.value` → `NameError`. Теперь возвращается `game_pid` — то значение, которое
   граница уже проверила.
2. **Порядок отказа**: блок проверки управления исполнялся до определения `done`/`flush`, поэтому
   отказ упал бы с `NameError` вместо отказа. Блок перенесён после машинерии записи и до планирования
   ввода.

## Приёмка

`tests/test_viewer_input_consumer.py` — 5 (пол 5): отказ, допуск, счастливый путь реального зрителя,
защёлка при вмешательстве, чтение управления до окна. Набор: **822 OK** (было 820).
<!-- /re-report -->

<!-- re-start {"iteration": 1653, "iteration_id": "Iteration1653", "cycle_id": "RE-C151", "started_utc": "2026-11-04T20:13:14.946333+00:00"} -->

<!-- re-report {"iteration": 1653, "iteration_id": "Iteration1653", "cycle_id": "RE-C151", "outcome": "completed", "body_sha256": "24b95ea22e784c87c305058530bbc8fcbaeeb3bfa78c212108bc8322cf970c6a"} -->
# Iteration1653 — RE-C151 r2 (движение и выход доказаны визуально в том же прогоне)

Отчётные координаты — это ещё не доказательство, что на экране что-то сдвинулось. Режим `viewer`
сохранённого инструмента теперь снимает **настоящее окно** до и после короткой ходьбы.

## Замеры одного прогона

| элемент | значение |
|---|---|
| кадры | `viewer-before.png`, `viewer-after_walk.png`, оба 1444×1061, один и тот же прогон |
| различие | bbox (419,674)–(1085,1026) — область земли у актёра; 9582 пикселя выше порога 8 |
| позиции | [1029,1461] → [1053,1449] px (две клетки вправо, одна вверх) |
| гейт | 4 запрошено / 4 доставлено, 4 перечитывания управления, отказов нет, `viewer_returned: true` |

## Приёмка

Тест `test_viewer_mode_drives_the_real_viewer_through_the_gate` теперь дополнительно требует: оба
кадра присутствуют по тегам, ошибок захвата нет, байты кадров различаются.

Набор: **822 OK** — число тестов не выросло, тест стал строже.
<!-- /re-report -->

<!-- re-start {"iteration": 1654, "iteration_id": "Iteration1654", "cycle_id": "RE-C151", "started_utc": "2026-11-04T20:41:26.000562+00:00"} -->

<!-- re-report {"iteration": 1654, "iteration_id": "Iteration1654", "cycle_id": "RE-C151", "outcome": "completed", "body_sha256": "c2913b0c998b28b788162593059d9e25bb1fd4970b5cacbc4f0172c603175965"} -->
# Iteration1654 — RE-C151 r2 (документ по безопасности ввода)

Сохранённый инструмент без документации — это снова «код, который следующий harness скопирует
неправильно». Написана одна страница: `docs/INPUT_SAFETY.md`.

## Что в ней

- правила записей управления (STOP / нет владельца / нечитаем / не active → отказ; активный → допуск);
- семантика гейта окна (`GetForegroundWindow` + владелец PID);
- три режима инструмента (`refuse`, `admit`, `viewer --intervene`) и что каждый пишет в JSON;
- таблица «утверждение → измерение → итерация» для всех заявлений 1649–1653;
- раздел «не заявлено»: настоящий маркер STOP не выставлялся (только оператор), поэтому граница
  доказана исполненными отказами на временных каталогах и тестами, а не живым STOP; зритель — порт,
  не нативная игра.

Docstring инструмента теперь ссылается на документ. Продуктовый код не менялся; приёмочные тесты
прогнаны — 5 OK.
<!-- /re-report -->

<!-- re-start {"iteration": 1655, "iteration_id": "Iteration1655", "cycle_id": "RE-C151", "started_utc": "2026-11-04T20:48:06.157998+00:00"} -->

<!-- re-report {"iteration": 1655, "iteration_id": "Iteration1655", "cycle_id": "RE-C151", "outcome": "completed", "body_sha256": "72a60a566fbfe6e870805fd4e877641a796eba95f7f306862ae60bc58a4195ba"} -->
# Iteration1655 — RE-C151 r3 (не-объектный owner не падает, а отказывает; владелец пиннится)

## Настоящий дефект

`owner.json`, содержащий валидный JSON, но **не объект** (`[1,2,3]`, `"a string"`, `7`), приводил к
`AttributeError: 'list' object has no attribute 'get'` — то есть к необъявленному падению вместо отказа.

Исправление: такие значения дают `owner_error = 'owner record is not a JSON object (list)'`, и
`require_control_ready` отказывает **по имени**: `owner record is unreadable (owner record is not a
JSON object (list)): refusing input`.

## Пиннинг владельца

`require_control_ready(state, environment=None, session=None)` — при передаче значений отказывает,
если запись называет другое окружение или другую сессию. Потребитель получил
`--require-environment` / `--require-session`, требование записывается в `required` и применяется при
**каждом** повторном чтении.

| прогон | результат |
|---|---|
| `viewer --require-environment OMP` | 4 запрошено / 4 доставлено |
| `viewer --require-environment OPENCODE` | отказ `owner environment is 'OMP', expected 'OPENCODE': refusing input`, **0 запрошено / 0 доставлено** |

## Тесты

`test_control_state.py` — 9 (пол 9): три не-объектных payload, пиннинг окружения и сессии.
`test_viewer_input_consumer.py` — 7 (пол 7): отказ при несовпадении окружения и допуск при верном.
Набор: **827 OK** (было 822).
<!-- /re-report -->

<!-- re-start {"iteration": 1656, "iteration_id": "Iteration1656", "cycle_id": "RE-C151", "started_utc": "2026-11-04T21:17:25.891442+00:00"} -->

<!-- re-report {"iteration": 1656, "iteration_id": "Iteration1656", "cycle_id": "RE-C151", "outcome": "completed", "body_sha256": "8700c41e401640ac93da3c74bc6c5418361b2492d3b2dc659f396592270354e1"} -->
# Iteration1656 — RE-C151 r3 (поток, заголовок окна и «последний ввод» как проверки вмешательства)

Гейт расширен тремя проверками, и потребитель использует все три.

## Что добавлено

- `require_foreground(..., owner_tid=, title_prefix=)` — отказ при несовпадении **потока** окна
  (`window thread is 5, expected 6`) и при неверном **заголовке**
  (`window title '…' does not start with …`).
- `last_input_tick()` + `require_no_new_input(baseline)` — отказ, если на рабочем столе был ввод после
  базовой отметки (`desktop input changed since the run started`).

## Урок, найденный прогоном

`GetLastInputInfo` считает **и наши собственные** инъекции: первый прогон защёлкнулся после первого
нажатия (`baseline 313773953, now 313922593`). Теперь базовая отметка обновляется **после каждой
доставки**, и проверка означает «с момента нашего последнего нажатия ввод пришёл не от нас». Само это
срабатывание — доказательство, что проверка видит реальные изменения.

## Прогоны

| прогон | результат |
|---|---|
| `viewer` | 4 запрошено / 4 доставлено, отказов нет |
| `viewer --intervene` | третье нажатие отказано по смене foreground, `latched: true`, четвёртое подавлено (`keys_requested` 3, а не 4) |

Каждое нажатие проверяет: обновлённую базовую отметку ввода, foreground, PID владельца **и** префикс
заголовка `zlato2re port viewer`, затем записи управления.

`tests/test_input_gate.py` — 11 (пол 11). Набор: **832 OK** (было 827).
<!-- /re-report -->

<!-- re-start {"iteration": 1657, "iteration_id": "Iteration1657", "cycle_id": "RE-C151", "started_utc": "2026-11-04T21:46:03.054581+00:00"} -->

<!-- re-report {"iteration": 1657, "iteration_id": "Iteration1657", "cycle_id": "RE-C151", "outcome": "completed", "body_sha256": "3d46d297a38ae4954c55448c88c76b3ff4088c910d0a53438dfa639667fd96e3"} -->
# Iteration1657 — RE-C151 r3 (клик доказан исполнением; защёлка переживает возврат допуска)

Два последних требования обзора r3.

## 1. Исправленный клик действительно возвращает запись

`automation.render_capture._click_client_point` вызывается на **своём же** окне, поэтому реальный клик
может попасть только в пробу:

```
{'client_x': 20, 'client_y': 20, 'screen_x': 88, 'screen_y': 111, 'owner_pid': 12828}
```

Окно увидело ровно **1** событие Button-1. С чужим PID тот же вызов отказывает:
`refusing click: HWND owner is PID 12828, expected 12829`.

## 2. Защёлка после возврата допуска

`viewer --intervene`: третье нажатие отказано по смене foreground, затем foreground **возвращён**
(`eligible_again: true`), и следующее нажатие всё равно подавлено:

- `keys_requested` 3, `keys_delivered` 2;
- отказы: `suppressed after latch: key Down (after eligibility returned)`,
  `suppressed after latch: key q`.

То есть защёлка терминальна, а не «пока условие не выполнено снова».

## Тесты

`tests/test_viewer_input_consumer.py` — 8 (пол 8). Набор: **833 OK** (было 832).
<!-- /re-report -->

<!-- re-start {"iteration": 1658, "iteration_id": "Iteration1658", "cycle_id": "RE-C151", "started_utc": "2026-11-04T22:19:54.469895+00:00"} -->

<!-- re-report {"iteration": 1658, "iteration_id": "Iteration1658", "cycle_id": "RE-C151", "outcome": "completed", "body_sha256": "64648346960ee0f15588eef0df2ab292de5c48e1e806f8b34dbf82b439d31257"} -->
# Iteration1658 — RE-C151 r4 (пиннинг владельца обязателен, режим и поток записаны, матрица отказов)

Последний старт цикла. Все оставшиеся пункты r3 закрыты одной сгруппированной итерацией.

## Обязательный пиннинг владельца

`viewer` больше не запускается без явных `--require-environment` и `--require-session`:

```
viewer mode requires an explicit owner pin: --require-environment, --require-session
```

код возврата 2, **0 нажатий доставлено**. Принятый прогон записывает
`required {environment: 'OMP', session: '01a11dde-…'}` — оба значения не `null`.

## Что ещё записано и ужесточено

- `mode` читается из `reviews/workflow-status.json` (active_cycle `RE-C151`), а не подразумевается;
- `owner_tid` пиннится (8672) и передаётся в каждый пресс;
- сбой чтения `GetLastInputInfo` теперь **фатален** — проверка вмешательства больше не может быть
  тихо отключена;
- `--intervene` больше не возвращает фокус сам: возврат — отдельная явная проба
  `--restore-foreground`, поэтому базовое доказательство защёлки — «нажатие подавлено, и harness
  после этого фокус не трогал».

## Матрица отказов (одна, через те же границы)

`refusal-matrix.json`: 13 случаев — не foreground, нулевой foreground, чужой PID, чужой поток, чужой
заголовок, внешний ввод на рабочем столе, STOP, нет записи владельца, нечитаемая запись,
не-объектная запись, неактивный владелец, несовпадение окружения, несовпадение сессии — **все
отказали**; активный совпадающий владелец допущен.

Принятый прогон: 4 запрошено / 4 доставлено, 4 перечитывания, отказов нет, два кадра одного прогона.

Набор: **834 OK** (было 833), пол `test_viewer_input_consumer.py` 9.
<!-- /re-report -->
