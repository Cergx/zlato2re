<!-- re-plan {"cycle_id":"RE-C406","revision":1,"status":"active","type":"ordinary PlacedSession configured-source snapshot admission","global_milestone":"G2","baseline_iteration":2441,"review_baseline":2441,"N":3,"latest_review":"reviews/review-RE-C405-r2.md"} -->
# RE-C406 r1 — Admit one configured source through ordinary placed dialogue

## Outcome and accounting

C406 baseline/review baseline2441; next2442, review by2444 (N=3, hard
maximum10 unique starts). No C406 starts yet. RE-C405 final r2 is CLOSED
PARTIAL at5/10; its starts/reports2437–2441 and five unused ceiling starts do
not transfer. Verify the C405 transition, activate C406 and acknowledge its
one reporter before begin2442, subject to STOP/ownership/workflow gates.

Ordinary `PlacedSession` still calls `configured_area_save_inputs` and
`placed_session_inputs` separately; the latter calls
`configured_session_inputs`, so construction resolves and reads the same
configured save twice (`replay/placed_session.py:129–131,85–94`). C405 added a
one-read producer only for the L3_3 P333 special path. Generalize that producer
to ordinary configured placed sessions and prove the actual foreground-free
terminal consumer. Do not revive the C405 P333 rollback/control/artifact tail.

## Dependent work

1. Extend `configured_source_snapshot` to ordinary area keys and explicit
   session values (`day_night`, `days_from_beginning`, `random_seed`) without
   a second save read. Resolve the unique configured save once, read its bytes
   once, derive rows/counts/session from that payload, and retain stable save
   identity, payload SHA-256 and a derived snapshot SHA-256. Missing or
   ambiguous selection must raise the existing fail-closed admission error.
   Preserve C405's L3_1 behavior and add focused read-count/identity tests.
2. Make ordinary `PlacedSession` admit that snapshot once and retain its
   identity plus rows/counts/session for `open`, `choose`, re-open and any
   existing same-session target/sibling transition. Remove the separate
   configured rows/session reads from this constructor path. Admission failure
   must occur before page/effect/committed/owner/request publication. A
   selector or source change after admission must not alter continuation.
   Keep this session-local; do not expand checkpoint schemas.
3. Drive the real `python -m replay.placed_terminal` ordinary consumer through
   one supported packaged person: open, choose an offered reply, dismiss or
   close, and re-open. Exercise missing and ambiguous configured-source
   admission before publication, restore the source and retry the same command,
   then change the source after admission and prove the accepted continuation
   is unchanged. Retain a fresh run-local artifact joining resolution/read
   counts, save/payload/derived identities, page/reply keys, actual committed,
   Hero-owner, script-owner, request, party/policy and calculated Diary fields
   where present, refusal/retry evidence, argv/PID and product/test/resource
   hashes. Run only the focused producer, PlacedSession/terminal and directly
   affected dialogue tests; no full suite, native run or Tk launch.

## Observable acceptance

- One configured save resolution and one payload read supply all ordinary
  PlacedSession inputs. Save identity, payload SHA-256 and derived identity
  remain equal at open, reply and re-open; no second configured read occurs.
- Missing/ambiguous admission publishes no page, effect, committed value,
  owner/script-owner/request/party/policy/Diary mutation and exits nonzero
  with a clear refusal. Restoring a unique source and retrying the same
  terminal command succeeds.
- After accepted open, a selector/source change cannot alter the admitted
  continuation; reply and re-open retain the original identity and expected
  packaged page/reply behavior.
- The terminal artifact joins actual existing state fields and explicitly
  distinguishes absent/`None` from source-backed empty values. It contains no
  vacuous `.get`-only continuity claim and agrees with final source hashes.

Review by2444 or earlier only for achieved outcome, material route/scope
invalidation, necessary protected-file change, repeated equivalent failure
without an in-plan alternative, or immediate safety stop. PORT_ONLY only:
no physical Win32 input, native launch/UAC, native/captured/graphical parity,
new general pathfinder, guessed trigger, teleport, checkpoint/schema expansion,
quests, commerce or combat. C405 P333 and C400/C401/C402 proof tails stay
parked. No user action; optimization UNMEASURED. G2/G4 PARTIAL;
`project_complete:false`.
