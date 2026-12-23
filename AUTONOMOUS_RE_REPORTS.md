<!-- re-reports {"cycle_id":"RE-C667","revision":1,"review_baseline":2997,"N":6} -->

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
