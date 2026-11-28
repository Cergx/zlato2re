# Действия пользователя

Сейчас помощь пользователя не требуется.

**RE-C380 r3/G5/N3 — сохранение и обычное возобновление post-8390:**
C380 r1/r2 не закрыты: starts2347–2351 сохранены как partial (5/10). Schema26,
ordinary Save, fresh/held resume и отсутствие повторного grant ещё не доказаны.
R2 воспроизвёл отказ schema25 при открытой странице. R3 использует существующий
`dismiss` без ответа: сохраняет earned branch state с `last_reply`, затем
реализует schema26 и обычные Save в2352; distinct fresh/held acceptance и точные
refusals — в2353. 2354 резервирован для конкретного дефекта. Production Tk и
desktop отложены. Помощь пользователя не требуется.

Результаты предыдущих циклов: [AUTONOMOUS_RE_RESULTS_RU.md](AUTONOMOUS_RE_RESULTS_RU.md).

- STOP/mode/ownership/роли неизменны; STOP снимает только оператор.
- **UA-C023-ATTACH — отложено, необязательно.** PID не разрешает ввод.
- **UA-OMO-VERSION — выполнено.** OmO4.14.1 сохранена.
