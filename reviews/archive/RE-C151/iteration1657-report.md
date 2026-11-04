# Iteration1657 — RE-C151 r3 (клик доказан исполнением; защёлка переживает возврат допуска)

Два последних требования обзора r3.

## 1. Исправленный клик действительно возвращает запись

`automation.render_capture._click_client_point` вызывается на **своём же** окне, поэтому реальный клик
может попасть только в пробу:

```
{'client_x': 20, 'client_y': 20, 'screen_x': 88, 'screen_y': 111, 'owner_pid': 12828}
```

Окно увидело ровно **1** событие Button-1. С чужим PID тот же вызов отказывает:
`refusing click: HWND owner is PID 12828, expected 12829`.

## 2. Защёлка после возврата допуска

`viewer --intervene`: третье нажатие отказано по смене foreground, затем foreground **возвращён**
(`eligible_again: true`), и следующее нажатие всё равно подавлено:

- `keys_requested` 3, `keys_delivered` 2;
- отказы: `suppressed after latch: key Down (after eligibility returned)`,
  `suppressed after latch: key q`.

То есть защёлка терминальна, а не «пока условие не выполнено снова».

## Тесты

`tests/test_viewer_input_consumer.py` — 8 (пол 8). Набор: **833 OK** (было 832).