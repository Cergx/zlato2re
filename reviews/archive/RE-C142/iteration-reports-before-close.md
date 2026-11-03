<!-- re-reports {"cycle_id":"RE-C142","revision":1,"review_baseline":1611,"N":3} -->

# Active autonomous RE iteration reports

C142 r1/G6/N3 (why one packaged placed Ogg does not decode in DARE -- reference-decoder Vorbis-setup comparison), baseline 1611, review baseline 1611; counted 0/10, interval 0/3, next 1612/review by 1615, hard 10. r2 inputs of C141 archived BEFORE the genuine-cycle close: final r2 plan `reviews/archive/RE-C141/task-plan-r2.md`, all five reports `reviews/archive/RE-C141/iteration-reports-before-close-r2.md`, disposition `reviews/archive/RE-C141/closure-r2.json` (cycle_closed:true). Review: `reviews/review-RE-C141-r2.md` (close_completed, cycle closed). No REPORTS reset by reviewer beyond this next-cycle header; 1607 COMPLETED, 1608 COMPLETED, 1609 COMPLETED, 1610 COMPLETED, 1611 COMPLETED preserved verbatim in the archives with their body_sha256/started_utc markers.
C141 CLOSED COMPLETED finalr2 at 5/10, acceptance_met:true (1607 wired the missing placed-audio consumer through the DARE backend with the honest not-heard limit, suite 789 OK; 1608 measured the real worker failure and withdrew the unwitnessable suffix, suite 789 OK; 1609 diagnosed two-layout no-progress and refused the exited-0 relaxation, no product change; 1610 carried audio_commands through view_effects into BOTH viewer views verified against the actual view, suite 790 OK, floor 22; 1611 rescoped audibility with the tak_vot.ogg positive control 0->176400 and the anchor-scoped started-but-unheard reason, no product change; three ceiling starts unused at r1 plus two more at r2, five unused total).
Review: reviews/review-RE-C141-r2.md.
Archives/closure/reporter inputs: reviews/archive/RE-C141/.
Recovery: `reviews/transitions/RE-C141-r2-to-RE-C142.pre-transition.json`.
Ready genuine-cycle receipt LAST: `reviews/transitions/RE-C141-r2-to-RE-C142.json`.
Default verifies authentic completed bridge/verify-transition, aligns sole STATE/NEXT at 1611 preserving 1607-1611/1411/history/lessons/all accounting, activates, then ONE verified existing @task C141 reporter with fresh parent-clock UTC/unique complete result/ack BEFORE 1612. No reviewer activation/dispatch.
C140 CLOSED COMPLETED finalr1 at 3/10 preserved; C139 CLOSED PARTIAL finalr1 at 3/10 preserved; C138 CLOSED COMPLETED finalr1 at 3/10 preserved; C137 CLOSED COMPLETED finalr1 preserved; C136 CLOSED COMPLETED finalr1 preserved; C135 CLOSED COMPLETED finalr1 preserved; C134 CLOSED COMPLETED finalr1 preserved; C133 CLOSED COMPLETED finalr1 preserved; C132 CLOSED COMPLETED finalr1 preserved; C131 CLOSED PARTIAL finalr1 preserved; C130 CLOSED COMPLETED finalr1 preserved; C129 CLOSED COMPLETED finalr1 preserved; C128 CLOSED PARTIAL finalr1 preserved; C127 CLOSED PARTIAL finalr1 preserved; C126 CLOSED PARTIAL finalr1 preserved; C125 CLOSED PARTIAL finalr2 preserved; C124 CLOSED PARTIAL finalr5 preserved; C123 CLOSED PARTIAL finalr1 preserved; C122 CLOSED PARTIAL finalr1 preserved; C121 CLOSED COMPLETED finalr1 preserved; C120 CLOSED COMPLETED finalr1 preserved; C119 CLOSED PARTIAL finalr1 preserved; C118 CLOSED PARTIAL finalr2 preserved; C117 CLOSED PARTIAL finalr2 preserved; C116 CLOSED COMPLETED finalr1 preserved; C115 CLOSED PARTIAL finalr2 preserved; C114 CLOSED PARTIAL finalr2 preserved; C113 CLOSED PARTIAL finalr3 preserved; C112 CLOSED PARTIAL finalr3 preserved; C111 CLOSED PARTIAL finalr1 preserved; C110 CLOSED PARTIAL finalr2 preserved; C109/C108/C107/C106/C105 PARTIAL preserved; C104 COMPLETED preserved; C103 PARTIAL preserved; C102 COMPLETED preserved.

<!-- re-start {"iteration": 1612, "iteration_id": "Iteration1612", "cycle_id": "RE-C142", "started_utc": "2026-11-03T20:17:26.094498+00:00"} -->

<!-- re-report {"iteration": 1612, "iteration_id": "Iteration1612", "cycle_id": "RE-C142", "outcome": "completed", "body_sha256": "4df7992ac9295122c2ed2463732643913e8969fb6b708a318addbd318503329c"} -->
# Iteration1612 — RE-C142 r1 (reference decoder: the file is fine, DARE is not)

Intended: compare the undecodable resource against a playing one with a reference decoder.

Actual:
- **libsndfile (`soundfile` 0.14.0) decodes the failing file**: `Canceler\vy_po_delu.ogg` gives
  **44747** samples at 44100 Hz, peak **31050**. `Kotar\tak_vot.ogg` gives 1176000 and
  `King\pered_toboj.ogg` 359386. The resource is neither corrupt nor truncated.
- Vorbis headers do not separate them: both version 0, 1 channel, 44100 Hz, nominal 160000,
  blocksize byte 0xB8, framing 1; setup packets differ in size (4250 vs 4119) only.
- cursor trajectories are decisive:
  - `King\pered_toboj.ogg` — play=1; **176400** at 100/300/600 ms, then 264600, 441000, 617400.
  - `Canceler\vy_po_delu.ogg` — play=1; **0** at 100/300 ms, then **-1** for the rest of the run.
- the five smallest placed references (13675, 15758, 16570, 21666, 28957 bytes) all read 0 at
  400 ms, so the abort is **not** unique to the 1607 anchor.

Conclusion: DARE accepts the stream, starts it, and then **aborts** it about 600 ms in for short
resources. A size/duration threshold is the working hypothesis, not yet proven; the packaging,
the headers and the port's copy are all exonerated.

Environment note: `soundfile` was installed into the user-local Python packages to get a reference
decoder. Boundary: every probe copy lived in `runtime/disposable/work/game` and was removed in the
same run (`_dare_small/`, `_dare_traj/` verified absent); `base` untouched.

No product change.
<!-- /re-report -->

<!-- re-start {"iteration": 1613, "iteration_id": "Iteration1613", "cycle_id": "RE-C142", "started_utc": "2026-11-03T20:19:23.851288+00:00"} -->

<!-- re-report {"iteration": 1613, "iteration_id": "Iteration1613", "cycle_id": "RE-C142", "outcome": "completed", "body_sha256": "188daf8307d7ee5b5e8fe35cade85a31a7751f2ee8e1aaf699cd3039622f13c3"} -->
# Iteration1613 — RE-C142 r1 (the threshold is measured, not guessed)

Intended: test the size/duration hypothesis across the whole placed corpus.

Actual — 68 unique placed references, each played once with a 700 ms cursor read:

| группа | количество | границы |
|---|---|---|
| играют | **61** | минимум **102018** сэмплов (2.31 с), **43279** байт |
| обрываются | **7** | максимум **73996** сэмплов (1.68 с), **34303** байт |

Обрывки: `Ra_Town_Smith\a2` (23254), `Ra_Town_Smith\bud_zdorov` (29253), `NaviaQ\govori`
(31722), `Canceler\vy_po_delu` (44747), `Low_Rebel_Leader\togda_ty_umresh` (62258),
`Piven\novosti_to_est` (63033), `Shurba_Hals_Girlfriend\zdravstvuj_eshe_raz` (73996).

Самые короткие играющие: `Canceler\togda_izvinite` (102018), `Bone_Chamber_Wizard\privet_kak`
(108193), `Gertranger\o_pravda_chto` (114772).

**Перекрытия нет**: порог лежит между 73996 и 102018 сэмплами (1.68–2.31 с). Значит DARE
обрывает поток для коротких ресурсов, и граница — длительность/размер, а не семейство ресурса,
путь, дерево или сессия.

Артефакты: `runs/iteration1613-c142/probe_all.py` и `probe-results.json` (68 строк: reference,
bytes, samples, play, pos). Границы: все копии в `runtime/disposable/work/game`, `_dare_all/`
удалён в том же прогоне; `base` не тронут.

Продукт не менялся: порог — измерение, а не повод заявлять воспроизведение.
<!-- /re-report -->

<!-- re-start {"iteration": 1614, "iteration_id": "Iteration1614", "cycle_id": "RE-C142", "started_utc": "2026-11-03T20:21:42.737414+00:00"} -->

<!-- re-report {"iteration": 1614, "iteration_id": "Iteration1614", "cycle_id": "RE-C142", "outcome": "completed", "body_sha256": "ad903eae50aaed5c7f71c20fe2b4b67214d44108c2379bfa03c855f253ddd290"} -->
# Iteration1614 — RE-C142 r1 (the measured floor reaches the consumer)

Intended: turn 1613's measured split into something a user sees, without claiming playback.

Actual:
- `dare_audio.MEASURED_PLAYBACK_FLOOR_BYTES = 43279` — the smallest resource DARE actually
  played (every failing file was at or below 34303 bytes). Its docstring states the measurement,
  the split, and that it is a corpus bound rather than a property of the format.
- `DareAudioBackend.reference_bytes(reference)` reads a packaged size (None when the reference
  does not resolve); `input_play.measured_below_floor` counts the references under the floor.
- the viewer status now says
  `(N voice line(s) started on the DARE worker; K below the measured DARE floor of 43279 bytes,
  expected to abort)` — an expectation derived from the measurement, not a claim that nothing
  was heard, and the count never changes whether a line is attempted.
- checked against the real pak: `Canceler\vy_po_delu.ogg` = 21666 (below), `Kotar\tak_vot.ogg`
  = 506882 (above), unknown reference = None.
- one self-inflicted defect: the new import sat outside its `if`, giving
  `UnboundLocalError: cannot access local variable 'MEASURED_PLAYBACK_FLOOR_BYTES'`; fixed by
  indenting it into the branch, then re-run.
- verification: suite **790 OK**, `--slice` unchanged, evaluator splits unchanged.
<!-- /re-report -->
