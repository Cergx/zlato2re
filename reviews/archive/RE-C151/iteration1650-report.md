# Iteration1650 — RE-C151 r1 (граница состояния управления: одна, fail-closed, отказы исполнены)

Обзоры C150 повторяли один и тот же упрёк: проверки STOP/владельца писались внутри конкретного
harness, поэтому следующий harness получал слегка другую копию. Здесь они вынесены в модуль и
проверены исполнением.

## Правила (`automation/control_state.py`)

| ситуация | вердикт |
|---|---|
| маркер `STOP` | **отказ** (всегда) |
| записи владельца нет | **отказ** — неизвестный владелец не то же самое, что отсутствие владельца (это был пробел C150 r5) |
| запись нечитаема | **отказ** |
| `status` не `active` | **отказ** |
| читаемый активный владелец | допуск |

## Исполнено (не только тесты)

`runs/iteration1650-c151/control_refusal.py` строит временные каталоги управления и спрашивает ту же
границу, что и потребитель перед первым нажатием:

```
active owner     -> admitted
stop marker      -> refused: STOP marker present: no input is permitted
missing owner    -> refused: owner record is missing: refusing input
unreadable owner -> refused: owner record is unreadable (…)
inactive owner   -> refused: owner status is 'stopped', expected 'active': refusing input
```

## Потребитель зрителя

`viewer_short.py` теперь вызывает `read_control_state` + `require_control_ready` до первого нажатия и
записывает живое состояние управления (`owner 01a11dde…`, `active`, `OMP`); прогон проходит маршрут с
`errors: []`.

## Тесты

`tests/test_control_state.py` — 6 (пол 6), включая чтение **настоящего** каталога управления и
проверку наличия записи владельца. Набор: **817 OK** (было 811).