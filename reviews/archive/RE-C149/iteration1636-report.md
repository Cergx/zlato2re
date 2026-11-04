# Iteration1636 — RE-C149 r1 (two movement strategies, both blocked)

Intended: walk the live actor to the l93_4 guardian so `p` opens a page whose reply closes with an
effect.

Actual — **PARTIAL**, with the limiter pinned for each strategy:

| стратегия | результат |
|---|---|
| settle-aware клавиши (нажимать только когда `state['walking']` снят) | 256 тиков, ошибок нет, статус не изменился — ветка `player.step` не выполняется, значит флаг `walking` не был ограничителем |
| click-to-move по экранной позиции целевой клетки | 423 тика, ошибок нет, статус не изменился; `live_movement()` (объект с `command_screen`, `controlled`, `camera`) через `gc` не нашёлся, поэтому клик фактически не отправлялся |

Живой статус из 1635 остаётся в силе: `p` в работающем окне даёт
`placed dialogue: nobody is placed within reach of (89, 150)`.

Вывод: актёра нельзя довести до NPC этими двумя способами из данного harness. Нужен либо объект
mover'а (чтобы кликнуть реальную клетку), либо сцена, где старт уже рядом с размещённым человеком.

Артефакты: `runs/iteration1636-c149/live_status_capture.py`, `status.json` (errors `[]`),
`walk_ticks.txt` (423), `window.png`.
