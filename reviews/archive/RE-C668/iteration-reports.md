<!-- re-reports {"cycle_id":"RE-C668","revision":3,"review_baseline":3007,"N":6} -->

# Active autonomous RE iteration reports

<!-- re-start {"iteration": 3005, "iteration_id": "Iteration3005", "cycle_id": "RE-C668", "started_utc": "2026-12-24T16:56:06.843531+00:00"} -->

<!-- re-report {"iteration": 3005, "iteration_id": "Iteration3005", "cycle_id": "RE-C668", "outcome": "completed", "body_sha256": "2ad3a7a98ba562801b69a9abe98b1a649c08ecd655b57c0eb4242d7e77990823"} -->
# RE-C668 r1, старт 3005 — save после священника с покупкой у Грина

Outcome: отказ воспроизведён дословно и устранён новым строгим профилем schema 35.

**Диагноз:** после `go L0.P741_priest1` + `open` (5224) + `choose 1` (568, закрыто) обычный `save` отказывал: «the trade-purchase checkpoint supports only registry merchants at their market position in their level in RL_5, not l1_2 at [289, 59]» — `select_speaker` сменил target на священника, а schema 34 требует target = позиция торговца в walker-блоке и identity.

**Schema 35** (`calculated-placed-walk-trade-speaker-closed-progress-v1`): identity — закрытый спикер; walker-блок хранит merchant_person_id/position отдельно (реестр-сверка, тот же уровень); packaged entry и schema-33 база переиспользованы, документы schema 34 остаются читаемыми. Writer проверяет packaged placement спикера и закрытый разговор; reader: startup inference, adopt-entry, held load, fresh resume.

**Held load:** guard теперь отказывает только captured session-only ледгеру (`trade_market_initial`); checkpoint-установленный рынок грузится: свой документ resumes, before-документ на священнике отказывает с сохранением состояния, повтор успешен.

**Acceptance на реальном CLI:** свежий процесс только с новым файлом — XY 3402,589, nearest priest (289,59), деньги 720, браслет 1019, топор 325@491, кошелёк Грина 1102, revision 1; возврат к Грину, повторная покупка отказана без мутации, продажа за 44 (764/1058, revision 2), переоткрытие в ещё одном процессе; подмена before-документа на священника — отказ rc2. Новый тест OK; linked walk-trade OK; placed_checkpoint 24 OK; placed_terminal 219 OK.

Evidence: `evidence/rl5-c668-speakertrade-3005-20261224.json`. Далее по плану C668 — остальные acceptance-границы при необходимости и ревью после накопления стартов.
<!-- /re-report -->

<!-- re-start {"iteration": 3006, "iteration_id": "Iteration3006", "cycle_id": "RE-C668", "started_utc": "2026-12-24T17:04:21.716943+00:00"} -->

<!-- re-report {"iteration": 3006, "iteration_id": "Iteration3006", "cycle_id": "RE-C668", "outcome": "completed", "body_sha256": "1b88eb9b56919773859a6838bd78115c7065b94c66ed8322f4a09f5557b4c68c"} -->
# RE-C668 r1, старт 3006 — негативные границы schema 35

Outcome: батарея отказов подтверждена на реальном CLI и запинена тестом; дефектов продукта не найдено, код не менялся.

**Writer:** save при открытой странице 5224 отказывает («cannot save while a page is open»), предсуществующий sentinel-файл остаётся байт-в-байт; после закрытия reply 568 save в отсутствующий путь успешен (schema 35).

**Tamper (каждый — свежий процесс, rc=2, без публикации Walker):** walker x вне решётки; merchant_position не реестровая; merchant_person_id неизвестен; entry.name не уникальная packaged entry; identity.target заменён на торговца; walker.target заменён на торговца; schema понижена до 34; market revision обнулён (некупленный ледгер).

Тест `test_open_page_refusal_and_tamper_battery` OK (2 теста, 33,8 с). Evidence: `evidence/rl5-c668-speakerneg-3006-20261224.json`, пробы в `runs/re-3006/`.

Остаётся по плану C668: финальное ревью приёмки (N=6, дедлайн 3010) — на следующем continuation.
<!-- /re-report -->

<!-- re-start {"iteration": 3007, "iteration_id": "Iteration3007", "cycle_id": "RE-C668", "started_utc": "2026-12-24T17:18:35.616388+00:00"} -->

<!-- re-report {"iteration": 3007, "iteration_id": "Iteration3007", "cycle_id": "RE-C668", "outcome": "completed", "body_sha256": "100530b9eede29e80a3d35d85d1cc9f8f9b666c58dbd5d3b7bd14608b7e52706"} -->
# RE-C668 r2, старт 3007 — владение закрытием разговора

Outcome: все находки ревью r1 воспроизведены до фикса и проверены после на реальном CLI.

**False close:** введён `_speaker_close` (target + reply) в placed_session — ставится только при фактическом закрытии у текущего спикера (open-close и choose-close), сбрасывается при публикации страницы и dismiss. Writer schema 35 требует close именно у текущего спикера: dismiss страницы 5224 без выбора 568 больше не проходит по устаревшему reply Грина (файла нет).

**Lost close:** schema-35 load восстанавливает `closed_view`/`_speaker_close` для восстановленного спикера — немедленный save на священнике после resume успешен.

**Held Load:** оба walk-trade reader'а отказывают при открытой странице до любой установки; после dismiss тот же load проходит.

**Integrity:** декодер trade purchase при complete buyer inventory требует точного равенства мультисета (reference, amount) buyer known_records и decoded Hero owner — owner money +1 при неизменном receipt отклоняется rc2.

**Проекция:** оба trade reader'а переустанавливают calculated diary из requests (после resume `diary` показывает L1_Svetlograd_s1_MainQuest). Help-текст дополнен маршрутом speaker save.

Тесты: speaker-файл 3 OK; linked walk-trade OK; gryn_trade_exchange OK; placed_checkpoint 24 OK; placed_terminal 219 OK.

Evidence: `evidence/rl5-c668-closeown-3007-20261224.json`. Далее — финальное ревью приёмки r2.
<!-- /re-report -->

<!-- re-start {"iteration": 3008, "iteration_id": "Iteration3008", "cycle_id": "RE-C668", "started_utc": "2026-12-24T17:33:39.366621+00:00"} -->

<!-- re-report {"iteration": 3008, "iteration_id": "Iteration3008", "cycle_id": "RE-C668", "outcome": "completed", "body_sha256": "9be4bd47b169e38de26df77f2eaf354918570c81509a759de0bacd49c01d9d4d"} -->
# RE-C668 r3, старт 3008 — транзакционные walk-trade readers

Outcome: оба дефекта ревью r2 устранены и запинены тестом на реальном CLI.

**Late-refusal origin:** reader'ы schema 34/35 больше не присваивают `walk_start` до поздней валидации. Новый origin считается локально (`new_start`), mismatch по-прежнему отказывает до установки, а `walk_start` и `entry_point` устанавливаются вместе в install-блоке после blocked-проверки и diary prepare. Сценарий ревьюера воспроизведён: tamper-документ (entry null, start = текущий XY, заблокированная клетка 3330,535) отказывает по blocked; следующий held load хорошего postclose-файла проходит без origin mismatch.

**Stale projection:** held load с пустыми requests теперь замещает проекцию целиком (quests/diary/rows очищаются), а не оставляет предыдущие 482/483 — `diary` после такой загрузки печатает «state: empty», как свежий resume тех же байт. Успешный direct import также очищает устаревший `entry_point`.

Тесты: speaker-файл 4 OK (58,1 с); linked walk-trade OK; gryn_trade_exchange OK; placed_terminal OK (219).

Evidence: `evidence/rl5-c668-txnread-3008-20261224.json`. Далее — финальное ревью приёмки r3.
<!-- /re-report -->
