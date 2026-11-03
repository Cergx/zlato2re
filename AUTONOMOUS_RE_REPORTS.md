<!-- re-reports {"cycle_id":"RE-C144","revision":1,"review_baseline":1617,"N":3} -->

# Active autonomous RE iteration reports

C144 r1/G6/N3 (DARE short-stream slot-clear -- find the code that ends short streams early), baseline 1617, review baseline 1617; counted 0/10, interval 0/3, next 1618/review by 1621, hard 10. r1 inputs of C143 archived BEFORE the genuine-cycle close: final r1 plan `reviews/archive/RE-C143/task-plan-r1.md`, all three reports `reviews/archive/RE-C143/iteration-reports-before-close.md`, disposition `reviews/archive/RE-C143/closure.json` (cycle_closed:true). Review: `reviews/review-RE-C143-r1.md` (close_partial, cycle closed). No REPORTS reset by reviewer beyond this next-cycle header; 1615 COMPLETED, 1616 COMPLETED, 1617 COMPLETED preserved verbatim in the archives with their body_sha256/started_utc markers.
C143 CLOSED PARTIAL finalr1 at 3/10, acceptance_met:false (1615 names the -1 read with bytes and fixes the location defect — suite 790 OK; 1616 re-measures the corpus through the fix — 61/7 unchanged, no product change; 1617 joins finished-vs-aborted to the consumer — suite 790 OK; seven ceiling starts unused).
Review: reviews/review-RE-C143-r1.md.
Archives/closure/reporter inputs: reviews/archive/RE-C143/.
Recovery: `reviews/transitions/RE-C143-r1-to-RE-C144.pre-transition.json`.
Ready genuine-cycle receipt LAST: `reviews/transitions/RE-C143-r1-to-RE-C144.json`.
Default verifies authentic completed bridge/verify-transition, aligns sole STATE/NEXT at 1617 preserving 1615-1617/1411/history/lessons/all accounting, activates, then ONE verified existing @task C143 reporter with fresh parent-clock UTC/unique complete result/ack BEFORE 1618. No reviewer activation/dispatch.
C142 CLOSED COMPLETED finalr1 at 3/10 preserved; C141 CLOSED COMPLETED finalr2 preserved; C140 CLOSED COMPLETED finalr1 preserved; C139 CLOSED PARTIAL finalr1 preserved; C138 CLOSED COMPLETED finalr1 preserved; C137 CLOSED COMPLETED finalr1 preserved; C136 CLOSED COMPLETED finalr1 preserved; C135 CLOSED COMPLETED finalr1 preserved; C134 CLOSED COMPLETED finalr1 preserved; C133 CLOSED COMPLETED finalr1 preserved; C132 CLOSED COMPLETED finalr1 preserved; C131 CLOSED PARTIAL finalr1 preserved; C130 CLOSED COMPLETED finalr1 preserved; C129 CLOSED COMPLETED finalr1 preserved; C128 CLOSED PARTIAL finalr1 preserved; C127 CLOSED PARTIAL finalr1 preserved; C126 CLOSED PARTIAL finalr1 preserved; C125 CLOSED PARTIAL finalr2 preserved; C124 CLOSED PARTIAL finalr5 preserved; C123 CLOSED PARTIAL finalr1 preserved; C122 CLOSED PARTIAL finalr1 preserved; C121 CLOSED COMPLETED finalr1 preserved; C120 CLOSED COMPLETED finalr1 preserved; C119 CLOSED PARTIAL finalr1 preserved; C118 CLOSED PARTIAL finalr2 preserved; C117 CLOSED PARTIAL finalr2 preserved; C116 CLOSED COMPLETED finalr1 preserved; C115 CLOSED PARTIAL finalr2 preserved; C114 CLOSED PARTIAL finalr1 preserved; C113 CLOSED PARTIAL finalr3 preserved; C112 CLOSED PARTIAL finalr1 preserved; C111 CLOSED PARTIAL finalr1 preserved; C110 CLOSED PARTIAL finalr2 preserved; C109/C108/C107/C106/C105 PARTIAL preserved; C104 COMPLETED preserved; C103 PARTIAL preserved; C102 COMPLETED preserved.

<!-- re-start {"iteration": 1618, "iteration_id": "Iteration1618", "cycle_id": "RE-C144", "started_utc": "2026-11-03T22:40:52.664073+00:00"} -->

<!-- re-report {"iteration": 1618, "iteration_id": "Iteration1618", "cycle_id": "RE-C144", "outcome": "completed", "body_sha256": "6bd882ed6ae6bbfca4174ea6f9f1481fe9a2f24f6d4d2eddc5e33a9f53ab076f"} -->
# Iteration1618 — RE-C144 r1 (the slot teardown located; the cursor demoted)

Intended: find the code that clears a stream slot.

Actual:
- **Static**: the clearing site is `0x100017C0–0x10001819` — a **teardown** routine. It calls
  vtable slot `+8` on the objects at `+0x1002F08C`, `+0x1002F094` and `+0x1002F090`, zeroes those
  fields, then `mov [esi+0x1002F030], 0` and `mov [esi+0x1002F034], 0`. That is exactly the slot
  `_DARE_StreamGetFilePosition@8` tests for emptiness, which is why a torn-down stream yields `-1`
  with error 5.
- **Measured, immediate polling** (0/5/10/20/40/80/160/320 ms):
  - `Canceler\vy_po_delu.ogg` — 0 at every sample, never nonzero (`-1` later);
  - `Ra_Town_Smith\a2.ogg` — **46508** at 0 ms, then **0** for every later sample;
  - `Canceler\togda_izvinite.ogg` — 88200 at 0 ms, **176400** from 5 ms on.
- So the file cursor is a decoder-internal quantity that can **reset or disappear**. The 61/7 split
  of 1613/1616 is a split of **cursor behaviour**, not of audibility, and the seven files are those
  that never report a stable position.

Consequence, applied honestly: the port's floor message said "expected to abort", which implied a
failure mode the data does not support. It now says **"expected not to report a stable position"**,
and the constant's docstring states what was measured instead of implying silence. No claim of
audible playback exists anywhere in this path.

Verification: suite **790 OK**, `--slice` unchanged, evaluator splits unchanged.
<!-- /re-report -->

<!-- re-start {"iteration": 1619, "iteration_id": "Iteration1619", "cycle_id": "RE-C144", "started_utc": "2026-11-03T23:12:18.622637+00:00"} -->

<!-- re-report {"iteration": 1619, "iteration_id": "Iteration1619", "cycle_id": "RE-C144", "outcome": "completed", "body_sha256": "01e1c8a684266ab9cd139b7ba60592983ea12534ded65623d1077ca719469892"} -->
# Iteration1619 — RE-C144 r1 (controlled tones: the boundary is duration, not size)

Intended: test whether the cutoff is a byte count or a duration.

Design: six tones encoded by the **same** encoder (libsndfile OGG/Vorbis, 440 Hz, 44100 Hz mono), so
content and encoder are constant and only duration varies.

| длительность | байт | 5 мс | 50 мс | 200 мс | 500 мс |
|---|---|---|---|---|---|
| 0.5 s | 4564 | 0 | 0 | 0 | 0 |
| 1.0 s | 5353 | 88200 | 0 | 0 | 0 |
| 1.6 s | 6302 | 88200 | 0 | 0 | 0 |
| 2.0 s | 6826 | 88200 | **176400** | 176400 | 176400 |
| 2.5 s | 7636 | 88200 | **176400** | 176400 | 176400 |
| 4.0 s | 9820 | 88200 | **176400** | 176400 | 176400 |

Вывод: граница лежит между **1.6 с и 2.0 с** (70560 и 88200 сэмплов), а не между размерами в
байтах. Все синтезированные файлы намного меньше 34303 байт, которые разделяли упакованный
корпус, — значит корреляция 1613 по байтам была **прокси**, а не причиной. Длинный файл с низким
битрейтом может быть меньше 43279 байт и всё равно играть.

Применено: docstring константы теперь описывает измерение по длительности и прямо называет
`MEASURED_PLAYBACK_FLOOR_BYTES` прокси; статус зрителя говорит
`measured DARE byte proxy for the ~2 s duration floor`; неиспользуемый импорт убран.

Тесты **790 OK**, `--slice` и сплиты неизменны. Синтезированные тона жили в
`runtime/disposable/work/game/_dare_synth` и удалены в том же прогоне; остатков `_dare*` нет.
<!-- /re-report -->

<!-- re-start {"iteration": 1620, "iteration_id": "Iteration1620", "cycle_id": "RE-C144", "started_utc": "2026-11-03T23:43:46.908519+00:00"} -->

<!-- re-report {"iteration": 1620, "iteration_id": "Iteration1620", "cycle_id": "RE-C144", "outcome": "completed", "body_sha256": "700799a9833a3ac6a5fc6530ebabf807d19f8ad31d92b560ededf8a6738b3861"} -->
# Iteration1620 — RE-C144 r1 (the corpus split is a duration split)

Intended: check the duration reading against the packaged corpus itself.

Method: every one of the 68 placed references decoded with libsndfile, joined to the 1616
play/fail result.

| файл | длительность |
|---|---|
| `Ra_Town_Smith\a2.ogg` | 0.53 s |
| `Ra_Town_Smith\bud_zdorov.ogg` | 0.66 s |
| `NaviaQ\govori.ogg` | 0.72 s |
| `Canceler\vy_po_delu.ogg` | 1.01 s |
| `Low_Rebel_Leader\togda_ty_umresh.ogg` | 1.41 s |
| `Piven\novosti_to_est.ogg` | 1.43 s |
| `Shurba_Hals_Girlfriend\zdravstvuj_eshe_raz.ogg` | **1.678 s** — самый длинный сбойный |
| `Canceler\togda_izvinite.ogg` | **2.313 s** — самый короткий играющий |

Перекрытия нет: ни один сбойный не достигает 1.678 с, ни один играющий не опускается до 2.313 с.
Это согласуется с синтетической границей (1.6 с падает, 2.0 с играет) и окончательно делает
байтовую константу документированным **прокси**: она сохранена только потому, что порт не
декодирует OGG во время работы.

Тесты не добавлены: декодирование 68 упакованных OGG добавило бы в набор зависимость от
libsndfile. `--slice` и сплиты неизменны.

Interval 3/3: review due at this boundary.
<!-- /re-report -->
