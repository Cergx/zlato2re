# Действия пользователя

Сейчас помощь пользователя не требуется.

**RE-C380 r2/G5/N2 — сохранение и обычное возобновление post-8390:**
C380 r1 не закрыт: starts2347–2349 сохранены как partial (3/10). Оба закрытых
post-8390 состояния получены in-process, но schema26, ordinary Save, fresh/held
resume и доказательство отсутствия повторного grant ещё отсутствуют. R2
объединяет реализацию schema26 и earning обычных closed Save в2350, затем
distinct fresh/held acceptance и точные refusals в2351. Production Tk и desktop
отложены. Помощь пользователя не требуется.

Результаты предыдущих циклов: [AUTONOMOUS_RE_RESULTS_RU.md](AUTONOMOUS_RE_RESULTS_RU.md).

- STOP/mode/ownership/роли неизменны; STOP снимает только оператор.
- **UA-C023-ATTACH — отложено, необязательно.** PID не разрешает ввод.
- **UA-OMO-VERSION — выполнено.** OmO4.14.1 сохранена.
