<!-- re-reports {"cycle_id":"RE-C670","revision":2,"review_baseline":3012,"N":6} -->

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
