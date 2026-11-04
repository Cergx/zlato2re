# Iteration1643 — RE-C150 r2 (настоящий ввод, продолжение, видимый выход)

Обзор r1 требовал три вещи: настоящий target-gated ввод (не синтетический `event_generate`),
продолжение взаимодействия после закрытия и видимый Quit. Всё три выполнены.

## Ввод

`user32.keybd_event(VK, 0, 0/2, 0)` в реальное окно; перед каждым нажатием — `root.lift()`, короткий
topmost, `SetForegroundWindow`, и **гейт**: `GetForegroundWindow()` обязан совпасть с ручкой нашего
окна (`root.wm_frame()`). Иначе нажатие не отправляется, в `errors` пишется отказ.

Сначала механизм доказан изолированным `probe_keys.py`: простое Tk-окно получило `Right` и `p` через
`keybd_event` при `foreground match True` и осталось живо.

## Маршрут (реальный ввод)

| шаг | что показало окно |
|---|---|
| 48 клеток стрелками | (83,162) → (103,122), `walk_arrived_103_122` |
| `p` | `PORT_ONLY placed dialogue: Слуга Чернобога (L93_2.P292_Chernobogs_Guardian2), page 10082, 2 replies…` |
| `2` | `placed dialogue: reply closed the conversation and 1 variable write(s): soul_povtor=2` |
| `p` снова | та же страница открылась заново (продолжение interaction) |
| `Escape` | `PORT_ONLY placed dialogue dismissed` |
| `q` | зритель уничтожил root, mainloop вернулся — видимый выход |

`errors: []`. `debug.log` фиксирует последовательность до `press 'q' done`.

## Урок

Первый прогон не записал `status.json`: `q` уничтожает окно раньше запланированного писателя. Теперь
запись делается после **каждой** фазы.

Продукт не менялся; последний полный прогон 805 OK.
