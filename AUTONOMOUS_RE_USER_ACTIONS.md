# Действия пользователя

Сейчас помощь пользователя не требуется.

**C371 r1/G5/N4 — native Save/Load и ограниченный port reader:** использовать
существующий slot0/native load route, записать один Save в свободный слот
disposable runtime только при свежем foreground-гейте, перезагрузить его в
отдельном native процессе и декодировать лишь доказанные поля для обычного
l1_3 потребителя. Отказ гейта не разрешает ввод; background-работа продолжается.
Полный native world restore и parity Commander close не заявляются.

Результаты предыдущих циклов: [AUTONOMOUS_RE_RESULTS_RU.md](AUTONOMOUS_RE_RESULTS_RU.md).

- STOP/mode/ownership/роли неизменны; STOP снимает только оператор.
- **UA-C023-ATTACH — отложено, необязательно.** PID не разрешает ввод.
- **UA-OMO-VERSION — выполнено.** OmO4.14.1 сохранена.
