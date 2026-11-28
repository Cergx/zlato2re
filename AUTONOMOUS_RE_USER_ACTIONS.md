# Действия пользователя

Сейчас помощь пользователя не требуется.

**C371 r2/G5/N2 — window-free native L1_3 consumer:** явно передать native
save в обычный l1_3 terminal, восстановить только объявленные переменные и
wallet из pinned fixture; без выбора save старое calculated поведение
сохраняется. Native Save/reload остаётся отдельным незакрытым критерием и
пробуется только при свежем foreground-гейте. Отказ гейта означает ноль
ввода, без отдельного gate-only старта. Полный native world restore и parity
Commander close не заявляются.

Результаты предыдущих циклов: [AUTONOMOUS_RE_RESULTS_RU.md](AUTONOMOUS_RE_RESULTS_RU.md).

- STOP/mode/ownership/роли неизменны; STOP снимает только оператор.
- **UA-C023-ATTACH — отложено, необязательно.** PID не разрешает ввод.
- **UA-OMO-VERSION — выполнено.** OmO4.14.1 сохранена.
