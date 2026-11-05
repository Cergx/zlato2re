# Iteration1669 — RE-C153 r1 (чекпойнт прогресса стража переживает реальный выход процесса)

## Что добавлено

`replay/placed_checkpoint.py` — маленький **отдельный** профиль (`schema 1`,
`calculated-placed-guardian-closed-progress-v1`, `boundary closed`), а не копия с Kotar-схемой: он
хранит только то, что нужно этому маршруту — идентичность `{level, target, area_key, seed}`,
числовые `committed`-переопределения и `resource_sha256` по члену `.lvl` и по упакованному диалогу.
Ни `view`, ни presentation-кэшей, ни delivery, ни `last_reply`, ни PID/таймингов не пишется.

## Запись и чтение — разные процессы

| роль | argv / pid | результат |
|---|---|---|
| writer | `--checkpoint-path …`, pid **4164** | `568` → `committed soul_povtor=2`; `Saved 447 bytes …`; exit 0 |
| reader | `--resume-checkpoint …`, pid **22448** | **Page 10090**, ответ [568], `"committed_overrides": {"soul_povtor": 2.0}` |
| обычный запуск | без resume | **Page 10082** (страница не подменяется) |

sha256 `5c3423d0…`, размер 447 — **до и после** чтения одинаковы: resume не перезаписывает файл.

## Отказы (все — до публикации, без отката на 10082)

- сохранение при открытой странице → `cannot save while a page is open`, файл не создаётся;
- битые байты → exit 2 `checkpoint is not complete UTF-8 JSON`;
- чужой профиль → exit 2 `profile 'calculated-kotar-closed-session-v1' is not supported`;
- несовпадение ресурса → exit 2 `resource identity does not match the configured sources`;
- несовпадение идентичности → exit 2 `does not match this target`.

## Сбой записи при существующем файле

Одноразовый сбой в реальной точке записи: байты прежнего файла сохранены, `committed` жив,
**точный** вызываемый восстановлен (`retry_used_original: true`), та же команда `save` проходит
(447 байт, содержимое идентично). `quit`/EOF ничего не пишут (закреплено).

Набор: **859 OK** (было 850), новый пол `test_placed_checkpoint.py` 9.