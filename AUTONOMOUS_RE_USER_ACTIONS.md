# Действия пользователя
Сейчас помощь пользователя не требуется.

RE-C405 final r2 закрыт PARTIAL: пять запусков2437–2441 сохранены (5/10).
Добавлен один L3_1 payload с file name/SHA-256 для production P333 open/replies;
первый open выполняется bound P-key, replies — bound digit events, достигнут
reply4649 с одним `set-tribes-relation` и сохранён fresh manifest. Приёмка не
завершена: production возвращает начало маршрута при blocked failure, тест на
первом шаге не доказывает rollback позиции перед шагом; re-open использует
прямой callback, continuity-поля отсутствуют и сериализуются как `"null"`;
полный per-step/state/lifecycle/provenance артефакт не получен.

RE-C406 final r1 закрыт PARTIAL: два запуска2442–2443 сохранены (2/10).
Добавлен opt-in `source_snapshot` для обычного PlacedSession и флаг
`--configured-source-snapshot` для foreground-free placed terminal; цепочка
P333 page1283→544→4648/reply4649 проходит с одним `set-tribes-relation`.
Приёмка не завершена: default constructor всё ещё читает configured save
дважды; explicit session values, derived identity, lifecycle reuse,
missing/ambiguous retry, source-change isolation и полный артефакт не доказаны.

RE-C407 final r1 закрыт PARTIAL: два запуска2444–2445 сохранены (2/10).
Для L3_3/L3_1 обычный PlacedSession теперь использует configured snapshot
по умолчанию; цепочка P333 проходит без opt-in флага, ошибка источника
получает named refusal. Приёмка не завершена: default RL_5 terminal всё ещё
читает configured save дважды; derived identity, deep isolation, lifecycle
reuse, terminal missing/ambiguous retry/source-change и реальный joined
артефакт не доказаны. Manifest2445 создан unit-тестом с hardcoded actions.

RE-C408 r1/G2/N3 делает один immutable configured snapshot стандартным для
обычного no-area RL_5 placed terminal и проверяет named refusal, retry и
source isolation через реальный subprocess. C407 L3_3 lifecycle tail и C405
P333 movement tail остаются parked. PORT_ONLY.

Запуск оригинала и действия в пользовательском интерфейсе не требуются.
STOP может снять только оператор.

Результаты предыдущих циклов: [AUTONOMOUS_RE_RESULTS_RU.md](AUTONOMOUS_RE_RESULTS_RU.md).

- **UA-C023-ATTACH — отложено, необязательно.**
- **UA-OMO-VERSION — выполнено.**
