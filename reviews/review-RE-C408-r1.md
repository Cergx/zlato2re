# RE-C408 r1 review — CLOSED PARTIAL; select real RL_5 terminal acceptance

**CLOSED PARTIAL (PORT_ONLY).** Baseline/review baseline2445; starts2446–2447 count (2/10), final interval2/3. No failed, interrupted or unfinished starts. The eight unused ceiling starts do not transfer. `acceptance_met:false`; `project_complete:false`.

## What plays now

`configured_source_snapshot` now carries explicit `day_night`, `days_from_beginning` and `random_seed` keys, file name, payload SHA-256, canonical derived SHA-256 and deep copies (`replay/dialogue_entry.py:685–736`). Ordinary `PlacedSession` uses it by default for every area and deep-copies rows/counts/session (`replay/placed_session.py:129–153`). The no-area terminal selects `RL_5`, has no `--configured-source-snapshot` option, and catches `PlacedSessionRefused` at the process boundary (`replay/placed_terminal.py:4660–4748`).

The recorded real no-area subprocess reaches packaged Guardian page10082 with replies10086/568. Missing and ambiguous guarded source faults exit nonzero with named refusals and no `Page ` output; the clean child exits zero. Recorded checks, not rerun: 4 OK6.612s; assignment records commits `416f284623`, `d3a3b0eeba`. This is calculated PORT_ONLY behavior, not native/captured/graphical parity or physical input.

## First unmet predicate

**The required accepted real-terminal lifecycle and one-read/stable-identity join are absent.** The clean retry sends `inspect\nquit\n`; it does not choose an offered reply, close/dismiss and re-open. `runs/iteration2447-c408/manifest.json` records that initial inspect only. It contains no configured-save resolution count, payload-read count, save/file/payload/derived identity sequence, or actual post-reply/post-reopen state populations. The implementation appears to resolve and read once, but no focused assertion counts either operation.

## Remaining acceptance gaps and corrections

- The refused child receives `quit\n`, while the restored child receives `inspect\nquit\n` (`tests/test_c408_terminal_source_fault.py:16–31`). The manifest's `same_command_retry` label and report wording are therefore unsupported; argv is the same, stdin is not.
- The ambiguous arm has no restored unique-source retry. Missing/ambiguous checks assert nonzero, named stderr and no `Page `, but do not join every declared publication field before/after refusal.
- No real subprocess changes selector, file or injected snapshot state after accepted open. The C407 in-process L3_3 test patches the two legacy readers; it is not RL_5 terminal source-change evidence.
- The manifest is written by the unittest around real child streams. Its `actions` list is hardcoded, and it omits the accepted reply/close/re-open sequence, read counts, identity joins, resource hashes and the declared owner/script-owner/request/party/policy/Diary comparisons. `current_owner:null`, `script_owners:{}`, `quest_requests:[]`, `party:null` and `calculated_diary:null` in the initial inspect are useful observations, not lifecycle continuity proof.
- No native run, Tk launch, schema expansion, optimization measurement or user action occurred. Native parity, the C407 L3_3 lifecycle tail and C405 P333 movement/control/artifact tail remain parked.

## Decision and distinct successor

Close at the earned production change: one immutable configured snapshot is now the default ordinary RL_5 admission, the opt-in flag is retired, and missing/ambiguous source failures are named process refusals. Do not promote the initial-inspect manifest to C408 acceptance.

RE-C409 r1/G2/N2 is bounded intended-consumer acceptance, not a renamed implementation interval: preserve C408's production contract and prove the real no-area terminal's exact same-command refusal/retry, accepted reply/close/re-open, one-read counts, stable identities, post-admission source isolation and complete state/resource artifact. Repair only defects exposed by that route. C408's two starts and eight unused ceiling starts remain historical and do not transfer. No native/graphical parity, schema expansion, general VM or physical input.

## Default handoff

Verify the specialist bridge receipt/result and `reviews/transitions/RE-C408-to-RE-C409.json` with `verify-transition`. Align factual STATE/NEXT, activate C409, then dispatch and acknowledge one C408 reporter from `reviews/archive/RE-C408/reporter-inputs.json` with a fresh parent-clock `recorded_utc` before begin2448. Preserve starts/reports2446–2447 and immutable finish bodies. Record C408 final r1 CLOSED PARTIAL at2/10. Sole Current NEXT after reporting: **RE-C409 r1/G2/N2 (baseline/review baseline2447; next2448, review by2449): prove exact refusal/retry, accepted lifecycle, one-read identities and source isolation through the real no-area RL_5 terminal. PORT_ONLY.**
