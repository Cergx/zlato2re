# Действия пользователя

Сейчас помощь пользователя не требуется.

**C371 r3/G5/N2 — playable native-fixture L1_3 consumer:** явно открыть
native save в обычном l1_3 terminal, исправить фазу `closed_initial` и
проверить все переменные повторного диалога, включая MainQuest. Восстановить
только объявленную wallet-проекцию без выдуманных RNG/world/item metadata;
неизвестные поля блокируют неподдерживаемые операции. Отдельный процесс
должен открыть authored repeat и сыграть его без изменения wallet или записи
checkpoint. Native Save/reload остаётся незакрытым; desktop re-probe в r3
запрещён. Полный native world restore и parity не заявляются.

Результаты предыдущих циклов: [AUTONOMOUS_RE_RESULTS_RU.md](AUTONOMOUS_RE_RESULTS_RU.md).

- STOP/mode/ownership/роли неизменны; STOP снимает только оператор.
- **UA-C023-ATTACH — отложено, необязательно.** PID не разрешает ввод.
- **UA-OMO-VERSION — выполнено.** OmO4.14.1 сохранена.
