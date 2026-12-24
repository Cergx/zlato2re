<!-- re-reports {"cycle_id":"RE-C669","revision":2,"review_baseline":3010,"N":6} -->

# Active autonomous RE iteration reports

<!-- re-start {"iteration": 3009, "iteration_id": "Iteration3009", "cycle_id": "RE-C669", "started_utc": "2026-12-24T17:49:04.903828+00:00"} -->

<!-- re-report {"iteration": 3009, "iteration_id": "Iteration3009", "cycle_id": "RE-C669", "outcome": "completed", "body_sha256": "ce6303f64de8eb26187328858637b667cf282c4acc368b0133c777269e704bfa"} -->
# RE-C669 r1, старт 3009 — save внутри L1_2_1

Outcome: ноги 1–3 плана. Отказ 2997 воспроизведён и устранён отдельным bounded профилем schema 36.

**Диагноз:** внутри L1_2_1 (landing 1182,580, entry L1_2_1_e_L1_2) save отказывал по nearest-speaker guard. Профиль при этом уже был `journey`, но: `_journey_snapshot_identity` жёстко требовал level l1_2; walker-блок journey-кодека пинил destination l1_2/[309,51]; resource blobs требовали собственный .lvl (у интерьера его нет — геометрия родителя l1_2).

**Исправление:** journey кодек параметризован trio (destination/schema/profile) с дефолтами schema 16 без изменений поведения; schema 36 `JOURNEY_INTERIOR_DESTINATION` l1_2_1/[64,76] с точным packaged entry. Gates вместе: snapshot identity обобщён по entry target_level; save-context допускает точный interior entry; blobs биндят parent geometry (как scene_render); save/load/startup/adopt выбирают trio по профилю документа. Help дополнен.

**Acceptance (свежие процессы):** writer сохраняет на landing и после шага в moved XY (786,688); resume только с moved-файлом восстанавливает уровень/XY/entry/origin, деньги 1000, браслет 1019, коммиты Котара и главного квеста, requests road/road_1, diary root 482; немедленный re-save и resume копии — те же значения.

Тесты: новый interior тест OK (14,4 с); test_journey_walk 2 OK (schema-16 регрессия; в ходе исправлена потерянная суффикс-строка в startup inference). Ноги 4–5 плана (exit return к священнику, restart-to-origin, tamper-батарея) — старт 3010.

Evidence: `evidence/rl5-c669-interior-3009-20261224.json`.
<!-- /re-report -->

<!-- re-start {"iteration": 3010, "iteration_id": "Iteration3010", "cycle_id": "RE-C669", "started_utc": "2026-12-24T17:56:32.258808+00:00"} -->

<!-- re-report {"iteration": 3010, "iteration_id": "Iteration3010", "cycle_id": "RE-C669", "outcome": "completed", "body_sha256": "b6e01055c5c7f13da9722b040e75aead546977dfa735282e87ad99ea78c890b7"} -->
# RE-C669 r1, старт 3010 — exit return, restart, tamper-батарея

Outcome: ноги 4–5 плана выполнены на реальном CLI; продукт в этом старте не менялся.

**Leg 4:** с resumed interior-копии `exit-go tg_exit_L1_2.scr` достигает town landing через active-mask hit (source 1218,616); `go` к священнику, страница 5224, reply 568 закрывает разговор — деньги 1000, браслет и diary root 482 сохранены; `restart` возвращает свежий l1_3 (284,68), walker (3354,643), как unearned invocation.

**Leg 5:** tamper-копии schema-36 документа отказывают rc2 без публикации Walker: entry name, identity target, committed Kotar_povtor=0, owner money +1, blocked-but-on-lattice XY (954,607 — клетка 79,67 офлайн подтверждена blocked в упакованной сцене). Coordinated false origin (origin.start + walker.start + XY) отказывает при явном l1_3 invocation context; при checkpoint-only запуске origin авторитетен из документа по дизайну (как schema 16) — честно зафиксировано, не закрыто. Held цепочка: blocked-документ отказан → хороший load проходит → re-save успешен; open-page save у священника отказан с целым sentinel, после чего 568 реально отвечен. Unearned маршрут (без farewell-диалога) отказывает save за отсутствием earned owner, файла нет.

Тесты: interior-файл 2 OK (47,9 с).

Evidence: `evidence/rl5-c669-return-3010-20261224.json`, пробы в `runs/re-3010/`. Остаётся финальное ревью приёмки C669.
<!-- /re-report -->

<!-- re-start {"iteration": 3011, "iteration_id": "Iteration3011", "cycle_id": "RE-C669", "started_utc": "2026-12-24T18:06:27.885556+00:00"} -->

<!-- re-report {"iteration": 3011, "iteration_id": "Iteration3011", "cycle_id": "RE-C669", "outcome": "completed", "body_sha256": "23865720f4a65993e6defdea98f6e151facea5e34d80ba8a4dd3fb8ab7d1c922"} -->
# RE-C669 r2, старт 3011 — привязки origin и trio

Outcome: все три дефекта ревью r1 устранены и запинены на реальном CLI.

**Origin binding:** оба journey loader'а теперь подменяют expected origin start независимо объявленным fresh start (`_declared_origin_start`: packaged producer claim или walk anchor, зеркало entry-free ветки walk_enable) до decode — документ не может сам принять свой start. Coordinated false-start проба (только origin.start и walker.start +12x, XY неизменен на сдвинутой решётке) отказывает rc2 «checkpoint restart origin does not match this invocation»; подлинный документ проходит, restart по-прежнему (3354,643).

**Trio binding:** decode journey требует identity level/target == destination выбранного trio. Перемаркированный interior→town и town→interior документы отказывают rc2 «identity destination does not match the checkpoint profile»; подлинный town schema-16 по-прежнему resumes (3714,463).

**Held две позиции:** в одном процессе held loads moved (786,688) → landing (774,688) → moved — центры карты следуют за каждым load, no-op load исключён.

**Evidence hygiene:** исправленный прогон test_journey_walk сохранён отдельным логом `runs/re-3011/journeywalk-green.log` (2 OK), исходный red log не перезаписан.

Тесты: interior-файл 3 OK (118,7 с), journey_walk 2 OK.

Evidence: `evidence/rl5-c669-originbind-3011-20261224.json`. Далее — финальное ревью приёмки r2.
<!-- /re-report -->
