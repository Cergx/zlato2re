# Iteration1637 — RE-C149 r1 (the live status line, captured)

**Достигнуто.** Живая строка статуса работающего зрителя для закрытия с эффектом:

```
PORT_ONLY placed dialogue: Слуга Чернобога (L93_2.P292_Chernobogs_Guardian2), page 10082, 2 replies. Digits choose a reply; Escape dismisses.
placed dialogue: reply closed the conversation and 1 variable write(s): soul_povtor=2
```

Первая строка — после настоящей клавиши `p`, вторая — после настоящей клавиши `2` (реплика 568).

## Дефект, найденный живым прогоном

`configured_session_inputs('RL_5')` возвращает `random_seed: None`, поэтому реплика 568 отказывала:
`no random stream source for the range [1, 7]`. Это не ошибка harness — это реальный разрыв между
живым путём и корпусом.

**Исправление**: `input_play.PORT_ONLY_RANDOM_SEED = 12345` с docstring, который прямо говорит, что
это порт-конвенция (нативное зерно живёт в блоке потока и из сохранения не восстанавливается);
`placed_session_inputs()` передаёт его, и оба живых пути (открытие и ответ) используют его — значит
зритель отвечает то же, что и измеренный корпус.

## Вмешательство (объявлено)

Позиция актёра выставлена в процессе на (103,122), чтобы можно было нажать собственные клавиши
зрителя `p` и `2`; сам путь ответа не менялся.

Артефакты: `runs/iteration1637-c149/status.json`, `window.png`, `live_status_capture.py`.

Тесты **803 OK**, `--slice` и корпусные пины (352/857, 269/338/0/0) неизменны.

Interval 3/3: review due at this boundary.
