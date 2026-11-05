# Iteration1677 — RE-C153 r3 (матрица идентичности из 15 измерений)

Обзор r2 сомневался, что идентичность действительно связывает потреблённый снимок оценки. Ответ —
по каждому измерению отдельно, реальными процессами читателя.

| измерение (по одному) | exit | страница | сообщение |
|---|---|---|---|
| контроль (без изменений) | 0 | **Page 10090** | — |
| `Saves\slot1.sav` | 2 | нет | `checkpoint resource identity …` |
| `levels\lvl\l93_4.lvl` | 2 | нет | то же |
| `scripts\dialogs\scen2\37_1_soul.age.cs` | 2 | нет | то же |
| `sdb\dialogs\dialogsphrases.sdb` | 2 | нет | то же |
| `day_night` | 2 | нет | `checkpoint session 'day_night' …` |
| `days_from_beginning` | 2 | нет | то же |
| `dialog_enabled` | 2 | нет | то же |
| `seed` | 2 | нет | то же |
| identity `level` / `target` / `area_key` / `seed` | 2 | нет | `checkpoint identity …` |
| `evaluation_sha256` | 2 | нет | `checkpoint evaluation snapshot …` |
| `profile` | 2 | нет | `checkpoint profile …` |
| `schema` | 2 | нет | `checkpoint schema 1 is not supported` |

`all_refused: true`, `every_dimension_named: true`. Контроль доходит до Page 10090 без отказа.

## Исправленный дефект зонда

Первый прогон передавал в stdin литерал `quit\n` (обратный слэш-n), из-за чего контроль записал
ложный отказ `unknown command`. Теперь контроль читает `inspect` + `quit` и чист.

Матрица закреплена тестом **в процессе** — все четыре ресурса, все четыре поля идентичности, дайджест
и схема. Набор: **874 OK** (было 873), пол `test_placed_checkpoint.py` 24.