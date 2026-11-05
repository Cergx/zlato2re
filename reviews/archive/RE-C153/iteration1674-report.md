# Iteration1674 — RE-C153 r2 (одна авторитетная запись доказательств чекпойнта)

Доказательства были размазаны по трём артефактам (`checkpoint-probe.json`, `publication-fault*`,
`checkpoint-join.json`). Теперь всё в одном — `runs/iteration1673-c153/checkpoint-join.json`.

## Что в записи

| раздел | содержание |
|---|---|
| writer | pid **18248**, argv с `--checkpoint-path`, exit 0, `Saved …` |
| reader | pid **11936**, argv с `--resume-checkpoint`, exit 0, страницы 10090 ×2, полные inspect-строки |
| control launch | обычный запуск → Page 10082 |
| checkpoint | hash/size до и после — `equal: true`; schema 2, профиль, идентичность, сессия, члены ресурсов |
| refusals | **семь** форм |
| writer edge | сбой через обработчик `save` |

## Семь отказов

`active_page_save` (exit 0, `Refused: cannot save while a page is open`, `file_created: false`),
`corrupt`, `foreign_profile`, `resource_mismatch`, `identity_mismatch`, `session_mismatch`,
`missing_path` — все exit 2 в stderr и **ни одной строки страницы**.

## Сбой записи в той же записи

`Refused: injected writer-edge failure; state unchanged.` → восстановление точного вызываемого
(`restored_is_original: true`, обёртка вызвана один раз) → та же команда `save` печатает
`Saved 748 bytes … (committed: soul_povtor=2)`.

Размер документа — 748 байт (schema 2 с блоком сессии); `replay/README.md` обновлён.

Набор: **869 OK** (продукт не менялся, только консолидация доказательств и документация).