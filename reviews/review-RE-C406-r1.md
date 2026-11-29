# RE-C406 r1 review — CLOSED PARTIAL; select default one-source admission

**CLOSED PARTIAL (PORT_ONLY).** Baseline/review baseline2441; starts2442–2443 count (2/10), final interval2/3. No failed, interrupted or unfinished starts. The eight unused ceiling starts do not transfer. `acceptance_met:false`; `project_complete:false`.

## What plays now

`PlacedSession` accepts an injected `source_snapshot`, requires identity/file name/rows/counts/session, retains identity plus file name, and refuses an incomplete snapshot (`replay/placed_session.py:129–143`). The focused session test reaches P333 page1283, reply10721→544, close committing `shantazhist_povtor=3.0`, re-open4648 and reply4649 with one `set-tribes-relation` while retaining snapshot identity. The real foreground-free terminal now accepts `--configured-source-snapshot`, calls `configured_source_snapshot(area_key)` and passes the result into `PlacedTerminalSession` (`replay/placed_terminal.py:4741–4750`). Its focused subprocess test reaches the same page/reply chain and records `last_reply=4649`.

Recorded checks, not rerun: C406 session 1 OK1.494s; C406 terminal 1 OK1.435s. Commits `c14d21e8ee`, `bc19c00cb3`. This is calculated PORT_ONLY behavior, not native/captured/graphical parity or physical input.

## First unmet predicate

**One configured save resolution and one payload read still do not supply all ordinary `PlacedSession` inputs.** The new path is opt-in: without `source_snapshot`, construction still calls `configured_area_save_inputs` and `placed_session_inputs` separately (`replay/placed_session.py:140–143`), preserving two configured-save reads. No read-count assertion proves the injected path's count.

## Remaining acceptance gaps and corrections

- `configured_source_snapshot` hardcodes `day_night=1.0`, `days_from_beginning=None`, `random_seed=None` and other session values (`replay/dialogue_entry.py:685–718`); explicit ordinary session values and a separate derived snapshot SHA-256 are absent. `identity` is only the payload SHA-256.
- Snapshot admission shallow-copies `session` and directly retains `rows`/`counts`; no test mutates the source object after admission. File-source changes cannot affect the already decoded object, but in-memory snapshot isolation is unproven.
- `restart` and the sibling checkpoint-load constructor do not receive the admitted snapshot (`replay/placed_session.py:2314–2318,2403–2407`), so existing lifecycle paths can re-resolve configured input.
- Missing/ambiguous configured-source admission, pre-publication state preservation, restore-and-same-command retry, and post-open source-change isolation are not exercised by the terminal test. The session test covers only an incomplete injected object.
- The terminal artifact does not join resolution/read counts, save/payload/derived identities, argv/PID or the full declared state populations. `runs/iteration2443-c406/stdout.txt` contains `Refused: a page is already open; state unchanged.` and therefore is not the clean accepted command sequence described by evidence2443; the passing test's captured stdout is not retained separately.
- No native run, Tk launch, schema expansion, optimization measurement or user action occurred. The C405 P333 movement/control/artifact tail remains parked.

## Decision and distinct successor

Close at the earned opt-in snapshot injection and terminal flag. RE-C407 r1/G2/N3 changes the default ordinary consumer contract: one generalized snapshot supplies constructor and lifecycle inputs, remains immutable after admission, refuses missing/ambiguous selection before publication, and proves retry plus source-change isolation through the real terminal with a non-vacuous artifact. This adds default production behavior; it is not a rename of the C406 proof tail. Native parity and the C405 P333 tail stay parked.

## Default handoff

Verify the specialist bridge receipt/result and `reviews/transitions/RE-C406-to-RE-C407.json` with `verify-transition`. Align factual STATE/NEXT, activate C407, then dispatch and acknowledge one C406 reporter from `reviews/archive/RE-C406/reporter-inputs.json` with a fresh parent-clock `recorded_utc` before begin2444. Preserve starts/reports2442–2443 and immutable finish bodies. Record C406 final r1 CLOSED PARTIAL at2/10. Sole Current NEXT after reporting: **RE-C407 r1/G2/N3 (baseline/review baseline2443; next2444, review by2446): make one configured source snapshot the default immutable ordinary PlacedSession/terminal admission and prove fail-closed retry/source isolation. PORT_ONLY.**
