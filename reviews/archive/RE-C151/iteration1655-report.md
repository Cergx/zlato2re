# Iteration1655 — RE-C151 r3 (не-объектный owner не падает, а отказывает; владелец пиннится)

## Настоящий дефект

`owner.json`, содержащий валидный JSON, но **не объект** (`[1,2,3]`, `"a string"`, `7`), приводил к
`AttributeError: 'list' object has no attribute 'get'` — то есть к необъявленному падению вместо отказа.

Исправление: такие значения дают `owner_error = 'owner record is not a JSON object (list)'`, и
`require_control_ready` отказывает **по имени**: `owner record is unreadable (owner record is not a
JSON object (list)): refusing input`.

## Пиннинг владельца

`require_control_ready(state, environment=None, session=None)` — при передаче значений отказывает,
если запись называет другое окружение или другую сессию. Потребитель получил
`--require-environment` / `--require-session`, требование записывается в `required` и применяется при
**каждом** повторном чтении.

| прогон | результат |
|---|---|
| `viewer --require-environment OMP` | 4 запрошено / 4 доставлено |
| `viewer --require-environment OPENCODE` | отказ `owner environment is 'OMP', expected 'OPENCODE': refusing input`, **0 запрошено / 0 доставлено** |

## Тесты

`test_control_state.py` — 9 (пол 9): три не-объектных payload, пиннинг окружения и сессии.
`test_viewer_input_consumer.py` — 7 (пол 7): отказ при несовпадении окружения и допуск при верном.
Набор: **827 OK** (было 822).