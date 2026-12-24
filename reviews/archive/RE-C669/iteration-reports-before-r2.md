<!-- re-reports {"cycle_id":"RE-C669","revision":1,"review_baseline":3008,"N":6} -->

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
