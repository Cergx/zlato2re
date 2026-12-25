<!-- re-reports {"cycle_id":"RE-C670","revision":5,"review_baseline":3015,"N":6} -->

# Active autonomous RE iteration reports

<!-- re-start {"iteration": 3012, "iteration_id": "Iteration3012", "cycle_id": "RE-C670", "started_utc": "2026-12-24T18:21:38.216600+00:00"} -->

<!-- re-report {"iteration": 3012, "iteration_id": "Iteration3012", "cycle_id": "RE-C670", "outcome": "completed", "body_sha256": "88879be5be73b544af1b34cd2b87b5ae3aac7a28975f7bea691a55ad9857c96a"} -->
# RE-C670 r1, старт 3012 — save в городе после священника без торговли

Outcome: цепочка interior-resume → town arrival save → priest 568 → answered save работает; найден и исправлен conflation entry/target.

**Диагноз:** после exit-go возврата (mask hit, feet 1218,616, entry L1_2_e_L1_2_1 target [101,68]) оба save — arrival и answered — отказывали в save-context guard: ветка journey требовала target (309,51) прямого town entry, не различая entry target, выбранного спикера и feet.

**Исправление:** bounded schema 37 `JOURNEY_RETURN_DESTINATION` (l1_2/[101,68]) через общий `journey_trio` selector (internalize все точки выбора trio: load identity, decode, adopt, startup inference, dispatch tuples). Save-context допускает оба доказанных town entry точно — на entry target или у спикера, чья беседа закрыта там (`_speaker_close`); dismiss/never-opened не проходит.

**Acceptance (свежие процессы):** arrival save (1218,616) и answered save (3402,589) успешны; open-page save у священника отказан с целым sentinel, 568 отвечен после; resume arrival доходит до священника; resume answered восстанавливает закрытое состояние с деньгами 1000/браслетом/road→road_1/diary 482 без повторной страницы; re-save → resume → exit-go обратно в интерьер (774,688); held A→B→A по реальным центрам карт; direct town маршрут сохраняет schema 16, dismiss-save отказан; tamper answered-копии (cross-trio, false-start, blocked XY) отказывают rc2.

Тесты: return-файл 2 OK (85,6 с); journey_walk OK; interior OK.

Evidence: `evidence/rl5-c670-return-3012-20261224.json`.
<!-- /re-report -->

<!-- re-start {"iteration": 3013, "iteration_id": "Iteration3013", "cycle_id": "RE-C670", "started_utc": "2026-12-25T07:33:32.120095+00:00"} -->

<!-- re-report {"iteration": 3013, "iteration_id": "Iteration3013", "cycle_id": "RE-C670", "outcome": "completed", "body_sha256": "97fbd9d222c38b8047919dda1d3d00d9533b64e9ad570b6588e420950297d6cc"} -->
# RE-C670 r2, старт 3013 — восстановление выбранного священника после ответа 568

Outcome: корректирующая ревизия по ревью r1 (мост `20261225T072324Z-d716d708`) выполнена; before-open, dismissal и answered различаются и восстанавливаются.

**Диагноз (независимый аудит):** before-open и answered сейвы были побайтово идентичны на schema 37 и direct 16; fresh/held load восстанавливал entry target. Ответ 568 durable-эффектов не имеет — только transient выбор священника.

**Исправление:** одно опциональное поле `speaker_close` в существующем journey-кодеке (без новой схемы): `boundary:"speaker_closed"` требует ровно `{person_id L0.P741_priest1, target [289,59], reply 568}` на маршрутах 16/37; legacy `closed` без поля читается как entry-only, на 36 поле запрещено. Общее writer-решение в save-context и writer; dismiss/несогласованное состояние отказывает без понижения до entry. Load устанавливает священника только после валидации; stale marker чистится на travel/Restart/rollback.

**Acceptance (свежие процессы, оба маршрута):** before vs answered различаются только выбором; moved feet сохраняют выбор; dismiss/re-dismiss отказывают; fresh before=entry, fresh after=priest/568; held замены в обе стороны + legacy strip; held blocked late-refusal сохраняет выбор, retry сохраняет; Restart/travel чистят выбор; tamper-копии отказывают rc2 по точным гейтам. Смежные: interior OK, trade35 OK, journey OK, codec OK, guardian OK, genuine 19 resume OK, panel c293 skip по гейту.

Тесты: return-файл 2 OK (119 с).

Evidence: `evidence/rl5-c670-speakerclose-3013-20261225.json`.
<!-- /re-report -->

<!-- re-start {"iteration": 3014, "iteration_id": "Iteration3014", "cycle_id": "RE-C670", "started_utc": "2026-12-25T07:59:00.963819+00:00"} -->

<!-- re-report {"iteration": 3014, "iteration_id": "Iteration3014", "cycle_id": "RE-C670", "outcome": "completed", "body_sha256": "b184e85517fb03a80cac4488a4694fdaade5e582fa9490c52a777abc8b71eb7b"} -->
# RE-C670 r3, старт 3014 — schema 19 writer и staged door state при held Load

Outcome: оба дефекта ревью r2 исправлены; цикл готов к финальной приёмке.

**Дефект 1 (writer):** 3013 pre-check требовал farewell commitments до ветки schema 19, отклоняя genuine guardian returns. Теперь ожидаемые commitments выбираются по реконструированному entry (returned → `RETURNED_JOURNEY_COMMITTED` с `CryindgGuard_povtor=3.0`). Проверено настоящим session-writer (тот же вызов, что у панели) на genuine C296: новый schema-19 файл корректен; script-owner и missing-flag overwrite отказывают без замены файла; лишний флаг на town journey отказывает; fresh resume OK.

**Дефект 2 (held Load):** загрузка переиспользовала живую сцену и накладывала door delta после collision. Теперь строится приватная destination-сцена из packaged defaults, complete saved door delta применяется один раз до проверки XY; сцена и walker устанавливаются вместе только при успехе (absent doors = defaults). Discriminator `door_durazky` клетка (290,146): open-документ от настоящего writer грузится fresh и held-over-closed и идёт; closed-вариант (один факт) отказывает fresh rc2 и held с полным сохранением состояния.

Тесты: return-файл 3 OK (182 с); journey/interior/trade35/codec OK; panel c293 честный skip по гейту (writer упражнён через настоящую сессию).

Evidence: `evidence/rl5-c670-r3-3014-20261225.json`.
<!-- /re-report -->

<!-- re-start {"iteration": 3015, "iteration_id": "Iteration3015", "cycle_id": "RE-C670", "started_utc": "2026-12-25T08:17:33.637014+00:00"} -->

<!-- re-report {"iteration": 3015, "iteration_id": "Iteration3015", "cycle_id": "RE-C670", "outcome": "completed", "body_sha256": "4eda73159854a2a2434b9731bfe11ec232b44ec2f0e372689d6dea9f18d0139f"} -->
# RE-C670 r4, старт 3015 — строгая привязка дверей и полный откат panel Load

Outcome: оба дефекта ревью r3 исправлены.

**Двери (leg 1):** кодек отказывает любому присутствующему не-map/пустому `doors` (включая явный `null`) и значениям не exact int 0/1; journey/returned staging применяет двери строго по приватной destination-сцене (неизвестное имя отказывает по имени до collision/install); writer отказывает непредставимой live door delta до замены файла. Смешанный unknown+valid в обоих порядках, unknown-only, null/bool/2/float/empty — все отказывают по своим гейтам fresh rc2 и held с сохранением состояния; omission валидна.

**Panel rollback (leg 2):** ключи отката `journey_load` теперь включают `_save_dir/source_snapshot/rows/counts/session`. На настоящей L1_3 сессии источник переключается 52ab…→a52e… во время production load; контролируемый отказ preparation после switch восстанавливает все пять полей точно; retry сохраняет switch, writer пишет schema 19, fresh resume OK. GUI-метод остаётся gate-skipped (честное ограничение, без visual claim).

Walking help исправлен: различает stored position/answered selection и entry-only.

Тесты: return-файл 4 OK (165 с); codec/journey/interior/guardian/trade35 OK.

Evidence: `evidence/rl5-c670-r4-3015-20261225.json`.
<!-- /re-report -->

<!-- re-start {"iteration": 3016, "iteration_id": "Iteration3016", "cycle_id": "RE-C670", "started_utc": "2026-12-25T08:34:42.491002+00:00"} -->

<!-- re-report {"iteration": 3016, "iteration_id": "Iteration3016", "cycle_id": "RE-C670", "outcome": "completed", "body_sha256": "7554777066089b0cb9a9864f544399ce1ed3a73486684d14d57f86f0e33afe62"} -->
# RE-C670 r5, старт 3016 — staged publication в реальной панели

Outcome: поздний отказ panel Load больше не оставляет чужой Journal и уничтоженные controls.

**Фикс:** `prepare_journey_panel` захватывает видимое состояние (Journal/Party тексты+signatures, списки inventory/recipients+selection, detail, total label, backing rows) до мутации; старый choices frame уничтожается и `panel['choices']` переключается только после успеха всех refreshes; при отказе восстанавливаются старые проекции и уничтожается только candidate frame.

**Доказательство на настоящей панели** (withdrawn окна, opt-ins `ZLATO2RE_TK_UI=1` + `ZLATO2RE_TK_IDLE_BYPASS=1`): fault на inventory list update после Journal publication при Load genuine C296 → отказ с диагностикой, Journal без квеста, inventory/choices/source/session целы; retry публикует квест, Save пишет schema 19.

**Door leg 3:** смешанные unknown+valid в обоих сырых порядках (разные дайджесты) отказывают по имени; valid-first held отказ не течёт в live layer (re-save несёт только valid delta); open→omitted→open re-saves доказывают исчезновение/возврат delta.

Тесты: panel-метод OK (12,6 с с opt-ins; без них честный skip); return-файл 4 OK (171 с); journey/interior/codec OK.

Evidence: `evidence/rl5-c670-r5-3016-20261225.json`.
<!-- /re-report -->

<!-- re-start {"iteration": 3017, "iteration_id": "Iteration3017", "cycle_id": "RE-C670", "started_utc": "2026-12-25T08:47:11.940522+00:00"} -->

<!-- re-report {"iteration": 3017, "iteration_id": "Iteration3017", "cycle_id": "RE-C670", "outcome": "completed", "body_sha256": "b0dcb99136836a2a79f5fc0c2b9062fda6ad27a02cbebfa2c3961e1bcaabc397"} -->
# RE-C670 r5, старт 3017 — completion defects из review r5

Outcome: три дефекта публикации из review r5 исправлены в рамках r5; финальная приёмка ожидает verified dispatch после quota.

**Блокер (честно):** dispatch финального ревью `20261225T084314Z-bfb4a451` умер на provider quota (`retry-after=2026-12-25T12:15:37Z`) после записи `reviews/review-RE-C670-r5.md` и before-r6 архивов, без transition. Receipt execution-unverified — transition из него не применяется. Правки ниже реализуют дефекты из того review внутри r5 legs 2–3.

**Дефекты:**
1. `close_journey_inventory` не чистил `inventory_total` — snapshot 3016 падал `cget` на уничтоженном виджете при любом следующем prepare. Фикс: очистка при close + `winfo_exists` guard у всех captures/restores.
2. Refresh actor/exit чистит `window.journey_actor_choice/journey_exit_choice` при miss, rollback их не восстанавливал. Snapshot теперь захватывает оба атрибута окна (с существованием) и восстанавливает.
3. Text restore читал state в момент abort (Journal временно editable). Capture хранит `(text,state)` на момент snapshot.

**Door leg 3:** writer-produced delta при фиксированных priest feet; open→omitted→open at identical feet с re-saves; valid-first mixed отказ из omitted состояния не течёт (re-save без doors).

Panel-тест расширен: выбранный актор переживает отказ; close Inventory → Load успешен. Тесты: panel OK 10,8 с (opt-ins, withdrawn); return-файл 4 OK (187 с).

Evidence: `evidence/rl5-c670-r5fix-3017-20261225.json`.
<!-- /re-report -->
