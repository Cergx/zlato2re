# Действия пользователя

Сейчас помощь пользователя не требуется.

- **C244 открыт; r4/G1/N3, ревью на2022.**
  Пять стартов2018–2022 сохранены; поздние begin2020–2022 раскрыты.
  Close-only/delta/no-op lifecycle исправлен; calculated diary установлен.
- Исправление оценки2022: main получает заранее записанные choose1, читает diary
  один раз и выходит до Restart. Post-exception snapshot ещё до terminal catch;
  Load проверен с mock базового resume, не с реальным checkpoint.
- Далее2023: один main-loop с выбором по выведенным предложениям, первым
  post-refusal input-boundary, немедленным повтором, diary/reentry/Restart/fresh.
  Ревью до2026; N3 — максимум, не обязательные три итерации.
- Родитель проверяет bridge/verify-revision, выравнивает STATE и применяет revise,
  не activate. Цикл не закрыт; REPORTS не сбрасывается; reporter не нужен.
- Native timing/Journal открыты. PORT_ONLY; оптимизация UNMEASURED; полный
  terminal suite не запускался, проект не завершён. Новые native-пробы,
  схема checkpoint и отдельный proof-framework не нужны.
- STOP/mode/ownership/роли неизменны; только оператор снимает STOP.
  Авторитативные/legacy корни неизменны.
- **UA-C023-ATTACH — отложено, необязательно.** PID не разрешает ввод.
- **UA-OMO-VERSION — выполнено.** OmO4.14.1 сохранена.
