# Iteration1682 — RE-C154 r2 (полная обычная команда под корректным стоком; видимость пропусков)

## 1. Последний безусловный корень Tk закрыт

`tests/test_save_r2_legs.py`: `setUpClass` больше не создаёт корень; `_root()` создаёт скрытый корень
только внутри дела с opt-in (скрытый корень — всё равно окно). Без opt-in: 3 теста, 2 пропуска; с
`ZLATO2RE_LIVE_DESKTOP=1`: 3 теста, 0 пропусков, OK.

## 2. Сток перехватывает те же объекты, что используют инструменты

Сток патчил **новый** экземпляр `ctypes.WinDLL('user32')`, а инструменты создают свой. Теперь
оборачивается сама фабрика `ctypes.WinDLL` и кэш `ctypes.windll.user32`, а `tkinter`/`PIL.ImageGrab`
патчатся через `sys.meta_path` **после** выполнения модуля. Шесть положительных контролей срабатывают:
`tkinter_Tk`, `win_dll_keybd_event`, `win_dll_foreground`, `windll_cached`, `send_input`, `screen_grab`
— `every_entry_point_guarded: true`.

## 3. Сток не делает каждый процесс «Tk-процессом»

Импортирующий сток ломал четыре модуля (`terminal Kotar refuses a process that has imported Tk`).
С ленивым meta-path стоком `test_kotar_terminal_checkpoint.py` снова проходит (49 тестов).

## 4. Полная обычная команда

Реальный `python tests/run_all.py` (pid **12112**) без opt-in, со стоком в `PYTHONPATH` для раннера и
всех детей:

```
exit_zero: true, sink_not_tripped: true, skips_visible: true, green_total: true
TOTAL 880 tests OK
SKIPPED skipped=8 (test_save_r2_legs.py:2, test_viewer_input_consumer.py:6)
```

Пины (живые записи управления, продукт) до/после совпадают.

## 5. Пропуски видны

Раннер печатает `M SKIPPED` в строке файла и отдельную строку `SKIPPED skipped=D (…)` над итогом —
зелёный итог больше не скрывает невыполненные живые дела.

Набор: **880 OK**, пропусков 8. `docs/INPUT_SAFETY.md` обновлён.