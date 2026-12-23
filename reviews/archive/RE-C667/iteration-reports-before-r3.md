<!-- re-reports {"cycle_id":"RE-C667","revision":2,"review_baseline":2999,"N":6} -->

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
