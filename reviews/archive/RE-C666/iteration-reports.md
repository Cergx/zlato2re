<!-- re-reports {"cycle_id":"RE-C666","revision":2,"review_baseline":2995,"N":4} -->

# Active autonomous RE iteration reports

<!-- re-start {"iteration": 2990, "iteration_id": "Iteration2990", "cycle_id": "RE-C666", "started_utc": "2026-12-23T16:47:17.865484+00:00"} -->

<!-- re-report {"iteration": 2990, "iteration_id": "Iteration2990", "cycle_id": "RE-C666", "outcome": "completed", "body_sha256": "4400d1f80142392b1a165d27244e51f92a46513c1b337b4a0e7b9ba3008a18dd"} -->
# RE-C666 start 2990 — outbound consumer fixed; reverse leg boundary

Outcome: completed with named boundary on the reverse leg.

**(1) Outbound consumer (fixed + pinned).** The ordinary `exit-go` planner goals mask-cell *centers*; for asset36/45 the nearest centers are inactive pixels ((1434,2605), (2382,2776)), which would not fire under the bound native rule. Edge-flagged feet entry for those two edges now restricts candidates to mask cells whose center is an active pixel — endpoints (1446,2605) / (2394,2776); assets 26/33 already active and unchanged. Pin `test_walk_exit_go_feet_goals_c665_edges` green (FLOORS 198→199), arrival pins re-verified.

**(2) Reverse L1_2_6→L1_2 (boundary).** Census: reverse script tg_exit_L1_2.scr (asset18), entry cell (123,294) into L1_2, rect in tl2 space (942,688,160×104). Outbound repro reached the interior (deep1 click (1446,2618) after feet1/feet2 inert anchors — outbound anchor sensitivity noted). The separating reverse legs then all failed to move the hero from the landing anchor (1002,697): hover (cursor-only ✓), closed-phase feet control delivered but inert, rep/feet_b/feet_c void-skipped at black derived pixels, corridor/doorway/leaf/double-clicks delivered but the hero never moved — the landing anchor is collision-pinned for the native walker, and the port walker likewise blocks the whole neighbourhood (0 walker-free active pixels). This is a named departure-mechanics boundary, not a no-trigger claim. Per plan contingency the next candidate (L1_2_10 return) is eligible next start.

Evidence: `evidence/rl5-c666-return36-2990-20261223.json`. Cleanup: service stopped, reset verified.
<!-- /re-report -->

<!-- re-start {"iteration": 2991, "iteration_id": "Iteration2991", "cycle_id": "RE-C666", "started_utc": "2026-12-23T17:07:57.755490+00:00"} -->

<!-- re-report {"iteration": 2991, "iteration_id": "Iteration2991", "cycle_id": "RE-C666", "outcome": "completed", "body_sha256": "2daad9d5a7038e3f5258ba858f0507d8d4780acacfcc2aff010afdf6c72d2bd8"} -->
# RE-C666 start 2991 — return L1_2_10→L1_2 confirmed + admission + pin

Outcome: completed. First reverse edge bound end-to-end.

**Native leg:** outbound repro reached the tl29 interior (714,625). Separating reverse legs: hover cursor-only; closed-phase feet control, rep click and goto all delivered but the hero stayed pinned at the landing anchor (direct orders inert, as in 2990). The interior door `door_to_street` route worked: sprite click (641,540) walked the hero to the door stand, passage clicks through the doorway reached (703,634) — inside the reverse rect, 2 px north of the active bbox — and micro-step (720,650) **fired the transition to L1_2 grid (203,313), pos (2442,2821)**. Tosast foreground thefts interrupted the session twice (ShellExperienceHost restarted, focus restored, follow-ups attached live; mechanism refused all input while unfocused).

**Port:** tuple `('l1_2_10', 'tg_exit_L1_2.scr', 'l1_2')` admitted; round-trip probe lands pixel-identical (2442,2821). Pin `test_walk_return_asset45_l1_2_10_to_l1_2` green, FLOORS 199→200. Per plan no second return edge this start; the L1_2_6 boundary (2990, interior-door route untried there) remains open.

Evidence: `evidence/rl5-c666-return45-2991-20261223.json`. Cleanup: service stopped, reset verified.
<!-- /re-report -->

<!-- re-start {"iteration": 2992, "iteration_id": "Iteration2992", "cycle_id": "RE-C666", "started_utc": "2026-12-23T17:27:19.318748+00:00"} -->

<!-- re-report {"iteration": 2992, "iteration_id": "Iteration2992", "cycle_id": "RE-C666", "outcome": "completed", "body_sha256": "22214e9e1de24cdfdadfa4a4f8f7b4f73755b674a4a7386e2115c127fefad224"} -->
# RE-C666 start 2992 — return L1_2_1→L1_2 confirmed + admission + pin

Outcome: completed. Second reverse edge bound end-to-end in a single clean driver run.

**Native leg:** outbound repro to the tl19 interior (774,688, inactive landing pixel, port-blocked neighbourhood — the same pin signature as 2990). Separating reverse legs: hover cursor-only; feet-control and rep clicks delivered but inert from the pinned anchor; interior door `door_1` sprite click (705,578) walked the hero to the door stand (702,579); passage clicks (740,630)/(760,670) brought him to (763,671), 1 px north of the active bbox; step **(774,704) fired → L1_2 grid (101,68), pos (1218,616)**. Sampler continuous in-driver throughout.

**Port:** tuple `('l1_2_1', 'tg_exit_L1_2.scr', 'l1_2')` admitted; round-trip probe pixel-identical (1218,616). Pin `test_walk_return_asset26_l1_2_1_to_l1_2` green, FLOORS 200→201; asset45 return pin re-verified.

Evidence: `evidence/rl5-c666-return26-2992-20261223.json`. Cleanup: service stopped, reset verified.
<!-- /re-report -->

<!-- re-start {"iteration": 2993, "iteration_id": "Iteration2993", "cycle_id": "RE-C666", "started_utc": "2026-12-23T17:35:20.373752+00:00"} -->

<!-- re-report {"iteration": 2993, "iteration_id": "Iteration2993", "cycle_id": "RE-C666", "outcome": "completed", "body_sha256": "c97425960426d7c650172e769556e55be81f4879a486277c8189912b3d30af47"} -->
# RE-C666 start 2993 — return L1_2_2→L1_2 confirmed on feet control + pin

Outcome: completed. Third reverse edge bound; the direct-departure case contrasts with the pinned tl29/tl19 landings.

**Native leg:** outbound repro to the l7_2_1 shop interior (354,643) — feet2 fired this session where 2989 needed aim2 (anchor sensitivity again). Separating reverse legs: hover cursor-only; the **closed-phase feet-control click (315,664) itself fired the transition** — the hero walked from the (port-free) landing onto active mask en route, arriving **L1_2 grid (89,196), pos (1074,1768)** within ~2 s, before any rep/sprite click. One toast-focus runner failure recovered by shell restart before launch; no input while unfocused.

**Port:** tuple `('l1_2_2', 'tg_exit_L1_2.scr', 'l1_2')` admitted; round-trip probe pixel-identical. Pin `test_walk_return_asset33_l1_2_2_to_l1_2` green, FLOORS 201→202; P570 merchant pins re-verified.

Evidence: `evidence/rl5-c666-return33-2993-20261223.json`. Cleanup: service stopped, reset verified.
<!-- /re-report -->

<!-- re-start {"iteration": 2994, "iteration_id": "Iteration2994", "cycle_id": "RE-C666", "started_utc": "2026-12-23T17:41:53.852539+00:00"} -->

<!-- re-report {"iteration": 2994, "iteration_id": "Iteration2994", "cycle_id": "RE-C666", "outcome": "completed", "body_sha256": "359b5027748e418939ccf1606a2edd220f7411b39e2df8275665dca99a83287f"} -->
# RE-C666 start 2994 — L1_2_6 return retry: boundary refined, no admission

Outcome: completed with refined boundary; the reverse trip is **not** bound and no port tuple was admitted.

**New facts vs 2990:** the landing anchor is not absolutely pinned. A `door_Lux` sprite click (1078,373) walked the hero across the interior to (1074,373), and a corridor passage click (1002,600) brought him into the middle room at (1004,599). But the final street doorway south from the middle room could not be delivered: leaf pixels (1002,672)/(1002,685) were void-skipped (black derived pixels), domain pixels (995,726)/(1002,726) were outside the client rect even after pan attempts (pan saturated), and delivered threshold clicks (1002,660)/(1002,700) left the hero unmoved. Census: no tl2 door CG overlaps the reverse domain; the street door has no SDSC entry in tl2 (it is L1_2's `door_supracseno` seen from inside).

**Boundary statement:** departure needs a deliverable pixel for the street doorway from the middle-room camera (pan-saturated delivery or a non-void leaf pixel), neither found this start. This is a delivery/mechanics boundary, not a no-trigger claim.

Evidence: `evidence/rl5-c666-return36retry-2994-20261223.json`. Cleanup: service stopped, reset verified.
<!-- /re-report -->

<!-- re-start {"iteration": 2995, "iteration_id": "Iteration2995", "cycle_id": "RE-C666", "started_utc": "2026-12-23T18:02:32.136326+00:00"} -->

<!-- re-report {"iteration": 2995, "iteration_id": "Iteration2995", "cycle_id": "RE-C666", "outcome": "completed", "body_sha256": "adc2b3f59f4eba023d5372e63d33d67ed198a0c2811990155f87eaaa77742042"} -->
# RE-C666 start 2995 — L1_2_6 return third attempt: boundary exhausted

Outcome: completed with the boundary now exhausted across three sessions (2990/2994/2995); no admission for the L1_2_6 return.

**Progress this start:** minimap clicks inside tl2 turned out to be hero walk orders, not camera pans (camera unchanged) — they walked the hero across the interior to (1305,397); a leaf click (1002,672) brought him to the street-door threshold (1002,670), and south3 (1002,710) crossed into the reverse rect at (1002,705), grid (83,78) — an inactive hole. From there every southward step failed: (1002,726)/(1002,740) void-skipped, delivered (995,726) inert, and a leaf click (1002,700) walked him back to the landing cell (83,77). The street-door leaf from inside tl2 has no SDSC entry and no deliverable toggle pixel was found.

**Boundary (final form):** the hero point can reach the doorway cells but cannot be put onto an active mask pixel south of the threshold by any delivery found in three sessions. Returns for asset45/26/33 remain bound; asset36 return stays open for a future cycle (e.g. door-state manipulation from the L1_2 side, or an outbound door state that leaves the street door open from inside).

Evidence: `evidence/rl5-c666-return36third-2995-20261223.json`. Cleanup: service stopped, reset verified. Review due after this start (6/6).
<!-- /re-report -->

<!-- re-start {"iteration": 2996, "iteration_id": "Iteration2996", "cycle_id": "RE-C666", "started_utc": "2026-12-23T18:50:32.317292+00:00"} -->

<!-- re-report {"iteration": 2996, "iteration_id": "Iteration2996", "cycle_id": "RE-C666", "outcome": "completed", "body_sha256": "8f91bbc4822deb18ceff72c6715965ebdebe1caa5ac633194fdad4b1566369c5"} -->
# RE-C666 r2, старт 2996 — корректирующая ревизия: строгий обычный exit-go возврат

Outcome: исправление принято по коду и тестам; требуется интервальное ревью r2 (acceptance) перед новыми стартами.

**Что исправлено (подтверждённые пробелы ревью):** (1) Кортежи возвратов 2991–2993 теперь несущие: `walk_exit_plan` выбирает строгое правило по точному совпадению (source, script, target) — кандидаты только центры ячеек, сами являющиеся активными пикселями маски и свободные для ходока; план без `approach_cells`, поэтому существующий гейт `walk_exit_go` (равенство endpoint + native hit) при промахе отказывает без handoff и без fallback. Удаление кортежа возвращает край к генерической stored-goal ходьбе. (2) Новые тесты гоняют обычный `exit-go` туда-обратно, а не только exit-select: `TestStrictReturnExitGo` — strict hit + нативные arrival cell/pos для 10/1/2, minus-tuple контроль теряет уход по каждому краю, интерьер 6 остаётся генерическим PORT_ONLY (endpoint (954,688), как прежде). (3) Вызывающая сторона доставки: `NativeDelivery.order_or_watch` различает неотправленное (outside/void, без ожидания) от доставленного без перехода; защиты ввода не ослаблены.

**Дискриминация check.py:** current active_hits 2/1/3 против minus_three 0/0/0 со старыми endpoint; интерьер 6 идентичен в обоих режимах.

**Save:** на earned walk маршруте `save` отказывает точно («no earned calculated Hero owner…») — документированная ветка плана; checkpoint-сьюты зелёны отдельно.

**Остаток (честно):** feet-vs-order для 10/2 нативно не разделены (нет непрерывного финального сэмплера в 2991/2993); строгое правило — scoped PORT_ONLY модель захваченных возвратов, интерьер 1 якорён контрастом 2992. Тесты: test_exit_goal 20 OK, gryn 202 OK, kotar checkpoint 50 OK.

Evidence: `evidence/rl5-c666-strictreturn-2996-20261224.json`.
<!-- /re-report -->

<!-- re-start {"iteration": 2997, "iteration_id": "Iteration2997", "cycle_id": "RE-C666", "started_utc": "2026-12-23T19:14:25.807677+00:00"} -->

<!-- re-report {"iteration": 2997, "iteration_id": "Iteration2997", "cycle_id": "RE-C666", "outcome": "completed", "body_sha256": "c88cc2bee0f793b762b70edc73de32ef8a86cdfe4889210b9a091ead3f05dfa8"} -->
# RE-C666 r2, старт 2997 — закрывающие замечания: earned-owner save и проводка order_or_watch

Outcome: оба дополнительных замечания доведены до фактического результата; цикл готов к закрывающему ревью.

**1. Save/resume с earned Hero owner (критерий плана r2).** Сквозной earned-маршрут выполнен фактически: earn() у Котара в L1_3 (owner присутствует в progress) → обычный `walk_exit_go` в L1_2 → в L1_2_1 (774,688). Команда `save` отказала точно и повторяемо: «save requires the l10_1 commander, the journey P552 end, or the closed Zemfira companion boundary within reach; nearest is none; state unchanged» — progress (identity/level/walker/owner/committed) идентичен до/после. Это ветка документированного отказа именно с earned owner (не прежний ownerless): L1_2_1 не является save-capable контекстом; эти контексты покрыты своими зелёными сьютами.

**2. order_or_watch в production.** У механизма теперь есть продакшн-вызывающий: `NativeDelivery.goto` (первичное приказание и stall-reissue) идёт через `order_or_watch`; неотправленное возвращается сразу с событием `order_unsent`, в poll-цикл не входит. Регрессия `tests/test_native_delivery_order.py`: unsent никогда не ждёт, delivered ждёт ровно один watch, goto при unsent не поллит.

Evidence: `evidence/rl5-c666-closeout-2997-20261224.json`, `runs/re-2997/earned-save.txt`. Далее — закрытие цикла по штатному workflow.
<!-- /re-report -->
