<!-- re-reports {"cycle_id":"RE-C667","revision":6,"review_baseline":3003,"N":1} -->

# Active autonomous RE iteration reports

<!-- re-start {"iteration": 2998, "iteration_id": "Iteration2998", "cycle_id": "RE-C667", "started_utc": "2026-12-23T19:34:20.422942+00:00"} -->

<!-- re-report {"iteration": 2998, "iteration_id": "Iteration2998", "cycle_id": "RE-C667", "outcome": "completed", "body_sha256": "37523ad069da15b592e36c79e4c8fb50a6a3977977e171b755d25320bf382285"} -->
# RE-C667, старт 2998 — двойной клик бежит по открытой земле Journey

Outcome: первый milestone плана выполнен и проверен на реальном Tk.

**Жест:** второе нажатие на ту же открытую наземную цель в пределах 500 мс (ручное окно по монотонным часам — Tk `<Double-Button-1>` не используется: синтетические события несут time=0 и в harness спаривались ложно) переиздаёт маршрут с интервалом 600 мс вместо 1200 мс; прежний токен retired, таймер отменён — один маршрут, без перезапуска и телепортов. Медленная пара (>500 мс) и другая цель остаются шагом; actor/exit/door движения не ускорены. Статусная строка показывает `pace=run/walk`. Темп локален для приказа: следующее обычное приказание идёт шагом.

**Измерение (real-Tk lattice harness, generated widget events):** клетка (279,76), 5 шагов, один endpoint (3354,688): walk 6.46 с против double-click run 3.48 с (отношение 0.54); slow-pair контроль — интервал 1200. Нативное соотношение ~2:1 (2984) поддерживает выбор темпа; утверждается PORT_ONLY-модель расписания, не паритет реального времени.

**Доставка:** регрессия `goto` из закрывающего ревью C666 покрыта durable-тестами (delivered-arrive, unsent-no-poll, stationary→reissue→arrive).

**Честное ограничение:** гигантский gated-сценарий `test_zzzzzzzzzzz_exit_markers` в этом окружении падает на `set_journey_path` идентично на HEAD (parent-swap экзаoneration) — предсуществующее, не от 2998; доказательство перенесено в lattice harness, который здесь проходит.

Тесты: lattice OK (real Tk), test_exit_goal 20 OK, journey_actor_marker 7 OK, tk_journey_panel 64 OK (62 gated skip), native_delivery_order 5 OK.

Evidence: `evidence/rl5-c667-doubleclickrun-2998-20261224.json`.
<!-- /re-report -->

<!-- re-start {"iteration": 2999, "iteration_id": "Iteration2999", "cycle_id": "RE-C667", "started_utc": "2026-12-23T19:43:46.213775+00:00"} -->

<!-- re-report {"iteration": 2999, "iteration_id": "Iteration2999", "cycle_id": "RE-C667", "outcome": "completed", "body_sha256": "fbc9f42331ec0da6c93ecc52074431d5c46fa786e63632b170f23fa38d8f8d62"} -->
# RE-C667, старт 2999 — контроли жеста бега

Outcome: все дискриминирующие контроли плана r1 закрыты в lattice harness (реальный Tk, generated events).

**Stop посреди бега:** токен STOPPED на index=1, `after_id=None`, позиция неподвижна 1.4 с после остановки. **Retarget во время бега:** старый токен STOPPED (`retargeted`, таймер отменён — stale tick инертен), новый маршрут доходит до своего endpoint. **Scheduling failure:** `panel.after` падает на быстрой второй публикации — прежний MOVING walk-токен не тронут и доходит до того же endpoint (отказ не теряет валидный маршрут и не течёт таймером). **Дверь:** добавлен гард в `journey_ground_move` — быстрое второе нажатие на `door_interact` цель игнорируется; ровно один toggle, дверь открыта. **Маркер:** путь маркеров не входит в ground_move, темп к нему не применяется.

Перемерено: walk 6.47 с против run 3.47 с, тот же endpoint (3354,688).

Тесты: lattice OK; test_exit_goal OK; test_tk_journey_panel 64 OK (62 gated skip).

Evidence: `evidence/rl5-c667-runcontrols-2999-20261224.json`. Далее по плану — acceptance review (review early on achieved outcome) перед следующими стартами.
<!-- /re-report -->

<!-- re-start {"iteration": 3000, "iteration_id": "Iteration3000", "cycle_id": "RE-C667", "started_utc": "2026-12-23T19:52:21.412583+00:00"} -->

<!-- re-report {"iteration": 3000, "iteration_id": "Iteration3000", "cycle_id": "RE-C667", "outcome": "completed", "body_sha256": "d0283bd6c5e3d9251590a5471e8b378b18df4f710e02fa3df34400701f830ebe"} -->
# RE-C667 r2, старт 3000 — закрыты пробелы ревью r1

Outcome: все четыре замечания интервального ревью r1 устранены и проверены.

**Stop сбрасывает pairing:** `journey_cancel_motion` clears `last_ground_click`; контроль: клик → Stop → немедленный клик той же цели идёт шагом (1200 мс) и доходит. **Подсказка на панели:** «Click open ground to walk; double-click it to run (PORT_ONLY pace). Right-click selects a marker.» — жест теперь обучаем прямо на карте. **Ablation темпа:** та же пара кликов с интервалом >500 мс теряет ускорение полностью (slow > 1.4×run по времени при том же endpoint) — различение темпа несущее. **Видимый маршрут:** реальные скриншоты панели посреди бега и по прибытии различаются (mid/end PNG в артефакте harness). **Цепочка goto:** тест гоняет реальную цепочку goto→order_or_watch→click_world со стабами только на уровне экрана (6 тестов OK).

Тесты: lattice OK (65 с, real Tk), native_delivery_order 6 OK.

Evidence: `evidence/rl5-c667-r2gaps-3000-20261224.json`. Далее — ревью приёмки r2 по достижении результата.
<!-- /re-report -->

<!-- re-start {"iteration": 3001, "iteration_id": "Iteration3001", "cycle_id": "RE-C667", "started_utc": "2026-12-23T20:00:32.461876+00:00"} -->

<!-- re-report {"iteration": 3001, "iteration_id": "Iteration3001", "cycle_id": "RE-C667", "outcome": "completed", "body_sha256": "d24172bf8fec70f49678d506982c24aeb89f9828f8fb30c4fea241435f547055"} -->
# RE-C667 r3, старт 3001 — пробелы ревью r2 закрыты

Outcome: все замечания приёмки r2 устранены и проверены.

**Подсказка видима:** в r2 метка упаковывалась в grid-управляемое окно, Tk бросал исключение, оно глоталось try/except — скриншоты показывали старую инструкцию. Теперь подсказка пакуется в pack-managed actions frame; lattice утверждает нахождение текста на панели. **Pairing через чужие действия:** не-ground публикация и marker-select сбрасывают `last_ground_click` — контроль клик→right-click→немедленный клик той же цели идёт шагом. **Ablation темпа на том же входе:** env-контроль `ZLATO2RE_JOURNEY_RUN_DISABLE=1` (только тест, без игрокского UI) на идентичной быстрой паре даёт время шага (>0.8×walk) при том же endpoint — различение темпа несущее. **Цепочка goto:** добавлены тесты prep-run double-click, pan-once-then-deliver и skipped-reissue-стоп (всего 9 OK).

Тесты: lattice OK (79 с), native_delivery_order 9 OK, test_exit_goal OK.

Evidence: `evidence/rl5-c667-r3gaps-3001-20261224.json`. Далее — повторное ревью приёмки.
<!-- /re-report -->

<!-- re-start {"iteration": 3002, "iteration_id": "Iteration3002", "cycle_id": "RE-C667", "started_utc": "2026-12-23T20:10:33.071207+00:00"} -->

<!-- re-report {"iteration": 3002, "iteration_id": "Iteration3002", "cycle_id": "RE-C667", "outcome": "completed", "body_sha256": "6690fb3f81adb53e8eb851efaef5596b7f5cb80a95a461a8ec22c37d022111d1"} -->
# RE-C667 r4, старт 3002 — единое ownership-правило жеста

Outcome: пробелы приёмки r3 закрыты одним структурным правилом вместо списков сбросов.

**Ownership:** pairing-tree действителен только когда предыдущее наземное нажатие — живой MOVING ground-токен панели, та же клетка/endpoint и та же door-идентичность. Любая другая публикация, retirement, key-action или selection токен заменяет/сбрасывает — pairing рвётся структурно. Дверь: на MOVING-подходе быстрый второй клик игнорируется (токен владеет единственным toggle); zero-step REACHED pairing не вооружает — немедленный второй намеренный клик по той же двери togglит снова, а не выбрасывается. Подсказка показывается только когда у сессии есть ходок (nonwalking панель бег не рекламирует). Env-ablation из production убран: тот же вход аблируется observer-часами recognizer'а (дельта 5 с между быстрыми нажатиями → шаг). M-key интервенция ломает pairing. Delivery-тесты усилены геометрией pan и точными счётчиками reissue.

Тесты: lattice OK (86 с), native_delivery_order 9 OK, test_exit_goal OK.

Evidence: `evidence/rl5-c667-r4ownership-3002-20261224.json`. Далее — ревью приёмки r4.
<!-- /re-report -->

<!-- re-start {"iteration": 3003, "iteration_id": "Iteration3003", "cycle_id": "RE-C667", "started_utc": "2026-12-23T23:20:00.468282+00:00"} -->

<!-- re-report {"iteration": 3003, "iteration_id": "Iteration3003", "cycle_id": "RE-C667", "outcome": "completed", "body_sha256": "0f9df8171ac42b3e44ceb06d14f905b2d2bc5d65d21bced5459b852a533597c2"} -->
# RE-C667 r5, старт 3003 — граница последовательного ввода

Outcome: пробелы приёмки r4 закрыты единым поколением жеста.

**Generation:** `journey_gesture_break()` инкрементит поколение на любом действии Journey, кроме наземного нажатия, вооружающего pairing: Local map кнопка и M, Step-кнопки, close trade preview, re-admit, key dispatch, селекторы, marker-select, cancel/retire, не-ground публикация, отказы margin/ambiguous и ground-plan. Pairing-запись несёт поколение и требует живой MOVING ground-токен, ту же цель и ту же door-идентичность. Контроль Local map кнопкой: клик→кнопка→клик идёт шагом, как с M.

**Дверь:** `last_door_press` по идентичности двери и поколению — один toggle на непрерывный быстрый повтор (включая zero-step REACHED и соседние approach-клетки); после окна новый клик togglit снова. **Ablation:** observer на `panel.after` фиксирует регистрации 600 мс; ablated-рука на том же быстром входе переписывает 600→1200 (теряет ускорение), recovery-рука возвращает 600 и скорость. **Pan-тест** на реальной проекции/границах (`screen_of`/`inside`/`dist` production): точка (1200,500) вне реальных 12..1012 при камере 0, после pan клик в (800,500).

Тесты: lattice OK (101 с), delivery 9 OK.

Evidence: `evidence/rl5-c667-r5gesture-3003-20261224.json`. Далее — ревью приёмки r5.
<!-- /re-report -->

<!-- re-start {"iteration": 3004, "iteration_id": "Iteration3004", "cycle_id": "RE-C667", "started_utc": "2026-12-24T00:35:39.801858+00:00"} -->

<!-- re-report {"iteration": 3004, "iteration_id": "Iteration3004", "cycle_id": "RE-C667", "outcome": "completed", "body_sha256": "73aea699e995b77646b3145380295a0a685401ee9ba4cdfa86f5f09ff0dbd8bf"} -->
Late-recorded start disclosure: the substantive fix and tests for iteration 3004 ran before the durable `re_workflow.py begin` step (the independent audit defect arrived mid-turn and the correction was implemented immediately; the r6 revision was then authored by the acceptance reviewer and applied). The start is recorded now, counted normally; no earlier row was rewritten or renumbered, and the start is not backdated.

# RE-C667 r6, старт 3004 — владение жестом при смене маршрута

Outcome: независимый аудит воспроизвёл дефект r5 — при A→B→B на ходу двойной клик по новой цели не включал бег (1200→1200→1200 вместо 1200→1200→600): `journey_ground_move` запоминал поколение до публикации, а внутреннее завершение предыдущего маршрута при публикации нового инкрементило поколение, и новый жест сохранялся с устаревшим `_gen`.

**Исправление общей семантики:** `journey_retire_token(token, reason, break_gesture=True)` — внутреннее завершение старого маршрута при успешной публикации нового (`retargeted`, все пять сайтов в `journey_publish_motion`) передаёт `break_gesture=False`: оно является частью жеста нового нажатия и не инвалидирует его поколение. Внешние retire (`restart`, `loaded`) по-прежнему рвут пару; отмена, не-ground публикация и отказы плана — тоже. Защита от устаревших событий сохранена: pairing требует живой MOVING-токен, ту же цель, ту же door-идентичность и текущее поколение.

**Последствия для дверей:** тот же устаревший `_gen` сохранялся в `last_door_press`. Ревьюер приёмки r5 нашёл обратную последовательность door→ground→door в окне 500 мс: промежуточный ground-приказ теперь потребляет door-press guard (else-ветка в `journey_ground_move`), и повторная дверь принимается как новый намеренный приказ.

Проверки через реальный Tk: `retarget_pair` интервалы [1200,1200,600,600] с ровно одним stop-событием и снятым таймером у каждого вытесненного токена; `interrupt_reorder_walks` (Stop → повторный приказ снова шагом); `move_door_door` (ground→door идёт шагом, быстрый повтор игнорируется тем же токеном, ровно один toggle); `door_ground_door` (дверь→ground→та же дверь в окне guard принимается, один toggle). Независимая проба после фикса: B→B 1200/600, A→B→B 1200/1200/600. Lattice OK (143,5 с).

Evidence: `evidence/rl5-c667-r6gesture-3004-20261224.json`. Далее — финальное ревью приёмки r6 и закрытие цикла с подготовленным преемником.
<!-- /re-report -->
