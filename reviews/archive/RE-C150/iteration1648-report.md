# Iteration1648 — RE-C150 r5 (состояние управления до ввода, защёлкнутый abort, стартовая позиция)

Последний старт цикла. Все четыре требования обзора r4 закрыты в одном прогоне.

## 1. Состояние управления — до любого действия с окном

Первая запись в `status.json` — `control_before_input`, снятая **до** `SetForegroundWindow`/`lift`:

```
{stop_marker: false,
 owner: '01a11dde-38fe-7171-beb2-a6b56a148bee',
 owner_status: 'active',
 owner_environment: 'OMP'}
```

При наличии `runs/opencode-control/STOP` или неактивного владельца прогон возвращается, **не отправляя
ни одного нажатия**.

## 2. Защёлкнутый abort

`press()` первым делом проверяет `aborted`/`done`: после отказа или маркера ни одно последующее
действие — включая шаги диалога — не нажимает ничего, а в `errors` пишется причина подавления.

## 3. Стартовая позиция до первого ввода

Фаза `initial` записана **до** первого нажатия: клетка **[85, 162]**. Прежняя оценка (83,162) бралась
из текста статуса и была неверной — авторитетно значение из живого объекта.

## 4. Маршрут

| фаза | клетка / строка |
|---|---|
| initial | [85,162] |
| walk_mid | [85,137] |
| walk_settled | [103,122] |
| after_p | `PORT_ONLY placed dialogue: … page 10082, 2 replies` |
| after_reply | `placed dialogue: reply closed the conversation and 1 variable write(s): soul_povtor=2` |
| after_reopen | та же страница |
| after_dismiss | `PORT_ONLY placed dialogue dismissed` |
| after_quit | `alive {before: true, after: false}`, `mainloop_returned: true` |

Вырезки строки статуса на месте и mapped — исправление вёрстки из 1646 держится.

## Что НЕ проверено

Ветки отказа (STOP присутствует / владелец неактивен) **не исполнялись**: создавать STOP может только
оператор. Код написан и читается, но прогоном не доказан.

`errors: []`. Продукт не менялся; последний полный прогон 805 OK.
