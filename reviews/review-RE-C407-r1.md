# RE-C407 r1 review — CLOSED PARTIAL; select default RL_5 terminal admission

**CLOSED PARTIAL (PORT_ONLY).** Baseline/review baseline2443; starts2444–2445 count (2/10), final interval2/3. No failed, interrupted or unfinished starts. The eight unused ceiling starts do not transfer. `acceptance_met:false`; `project_complete:false`.

## What plays now

For `level='l3_3', area_key='L3_1'`, ordinary `PlacedSession` now calls `configured_source_snapshot` by default, retains the payload identity and file name, and wraps source failures in `PlacedSessionRefused` (`replay/placed_session.py:129–152`). The focused session chain reaches P333 page1283, reply10721/page544, close committing `shantazhist_povtor=3.0`, re-open4648 and reply4649 with one `set-tribes-relation`. The recorded terminal subprocess test reaches the same chain without `--configured-source-snapshot` (`tests/test_c406_terminal_snapshot.py:29–43`).

Recorded checks, not rerun: C406 terminal/session plus C407 3 OK4.685s; C407 1 OK1.566s. Assignment records commits `1df1a32cbf`, `cfee3a5d9b`. This is calculated PORT_ONLY behavior, not native/captured/graphical parity or physical input.

## First unmet predicate

**Default one-read admission is still an L3_3/L3_1 special case, not the ordinary terminal contract.** `PlacedSession` auto-loads a snapshot only when `area_key == 'L3_1'` and the level folds to `l3_3`; every other ordinary constructor still calls `configured_area_save_inputs` and `placed_session_inputs` separately (`replay/placed_session.py:129–151`). The default no-area terminal selects `RL_5` (`replay/placed_terminal.py:4683–4686`), so that real default consumer remains on the two-read path. No focused assertion counts configured-save resolution or payload reads.

## Remaining acceptance gaps and corrections

- `configured_source_snapshot` has no explicit `day_night`, `days_from_beginning` or `random_seed` parameters and no separate derived snapshot SHA-256 (`replay/dialogue_entry.py:685–718`). `identity` is only the payload SHA-256.
- Admission directly retains `rows`/`counts`, shallow-copies `session`, and stores only identity/file name in `self.source_snapshot` (`replay/placed_session.py:138–148`). Patching the two legacy readers after construction cannot prove isolation from later mutation of the injected snapshot object.
- `restart` and the sibling owner-checkpoint constructor do not receive the admitted snapshot (`replay/placed_session.py:2323–2327,2412–2416`), so those lifecycle paths can re-resolve configured input.
- Missing/ambiguous terminal admission, pre-publication preservation, restore-and-same-command retry and post-open source-change isolation are not exercised. The C407 test covers only an `OSError` at session construction. `main` does not catch `PlacedSessionRefused` (`replay/placed_terminal.py:4752–4754`), so the new named session refusal is not yet a clean terminal exit.
- The C406 opt-in flag remains in the parser and caller (`replay/placed_terminal.py:4675–4676,4742–4750`); the planned retirement is incomplete.
- `runs/iteration2445-c407/manifest.json` is written by `tests.test_c407_default_snapshot`, with unittest argv/PID and hardcoded action labels (`tests/test_c407_default_snapshot.py:42–63`). It is not a real terminal artifact. It omits resolution/read counts, payload/derived identity joins, owner/script-owner/request/party/policy/Diary populations, refusal/retry/source-change evidence and resource hashes. Its `committed` and `last_reply` fields are useful but do not satisfy the declared artifact contract.
- No native run, Tk launch, schema expansion, optimization measurement or user action occurred. Native parity and the C405 P333 movement/control/artifact tail remain parked.

## Decision and distinct successor

Close at the earned narrowed L3_3/L3_1 default snapshot and named session-refusal milestone. Do not promote the unittest manifest to terminal acceptance.

RE-C408 r1/G2/N3 targets a different ordinary consumer: the default no-area `python -m replay.placed_terminal` route in `RL_5`. Make one immutable configured snapshot its default input, retire the opt-in flag after caller migration, prove named missing/ambiguous refusal plus same-command retry and post-admission source isolation, and retain an actual subprocess artifact with read counts and real state populations. The C407 L3_3 lifecycle/deep-isolation tail and C405 P333 movement tail stay parked. No native/graphical parity, schema expansion, general VM or physical input.

## Default handoff

Verify the specialist bridge receipt/result and `reviews/transitions/RE-C407-to-RE-C408.json` with `verify-transition`. Align factual STATE/NEXT, activate C408, then dispatch and acknowledge one C407 reporter from `reviews/archive/RE-C407/reporter-inputs.json` with a fresh parent-clock `recorded_utc` before begin2446. Preserve starts/reports2444–2445 and immutable finish bodies. Record C407 final r1 CLOSED PARTIAL at2/10. Sole Current NEXT after reporting: **RE-C408 r1/G2/N3 (baseline/review baseline2445; next2446, review by2448): make one immutable configured snapshot the default RL_5 placed-terminal input and prove fail-closed retry/source isolation through the real subprocess consumer. PORT_ONLY.**
