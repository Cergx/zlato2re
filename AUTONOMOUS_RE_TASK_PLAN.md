<!-- re-plan {"cycle_id":"RE-C407","revision":1,"status":"active","type":"default immutable configured-source admission for ordinary placed sessions","global_milestone":"G2","baseline_iteration":2443,"review_baseline":2443,"N":3,"latest_review":"reviews/review-RE-C406-r1.md"} -->
# RE-C407 r1 — Make one configured source the default placed-session input

## Outcome and accounting

C407 baseline/review baseline2443; next2444, review by2446 (N=3, hard
maximum10 unique starts). No C407 starts yet. RE-C406 final r1 is CLOSED
PARTIAL at2/10; its starts/reports2442–2443 and eight unused ceiling starts
do not transfer. Verify the C406 transition, activate C407 and acknowledge
its one reporter before begin2444, subject to STOP/ownership/workflow gates.

C406 added opt-in `source_snapshot` injection and a terminal flag, but the
default ordinary `PlacedSession` still calls `configured_area_save_inputs`
and `placed_session_inputs` separately. Make the C405 one-read producer the
default ordinary admission contract, retain immutable save/payload/derived
identity through existing lifecycle preparation, and prove fail-closed
retry plus source-change isolation in the real foreground-free terminal.
Do not revive the C405 P333 movement/control/artifact tail.

## Dependent work

1. Generalize `configured_source_snapshot` to ordinary area keys and explicit
   `day_night`, `days_from_beginning` and `random_seed` values. Resolve the
   unique configured save once, read its bytes once, derive rows/counts/
   session from that payload, and retain stable save identity, file name,
   payload SHA-256 and a canonical derived snapshot SHA-256. Missing or
   ambiguous selection must raise the existing fail-closed admission error.
   Add focused resolution/read-count/identity tests using project-local
   fixtures; never mutate authoritative or legacy roots.
2. Make ordinary `PlacedSession` use that snapshot by default and validate it
   before page/effect/committed/owner/request publication. Retain immutable
   copies of rows/counts/session and all identities for open, choose,
   re-open, restart and existing same-context sibling checkpoint preparation.
   Remove the separate configured rows/session reads from this constructor
   path. A selector, file or injected-object change after admission must not
   alter continuation. Keep this session-local; do not expand checkpoint
   schemas. Migrate the terminal to the default contract and retire the
   C406 opt-in flag once its callers/tests use the default.
3. Drive the real `python -m replay.placed_terminal` ordinary consumer through
   P333: open, choose an offered reply, close, re-open and choose the offered
   repeat reply. Exercise missing and ambiguous configured-source admission
   before publication, restore a unique source and retry the same command,
   then change the selected source after accepted open and prove the admitted
   continuation is unchanged. Retain a fresh run-local artifact joining
   resolution/read counts, save/payload/derived identities, page/reply keys,
   actual committed, Hero-owner, script-owner, request, party/policy and
   calculated Diary fields where present, refusal/retry/source-change
   evidence, argv/PID and final product/test/resource hashes. Run only the
   focused producer, PlacedSession/terminal and directly affected dialogue
   tests; no full suite, native run or Tk launch.

## Observable acceptance

- Default ordinary `PlacedSession` and terminal construction perform one
  configured-save resolution and one payload read. Save identity, file name,
  payload SHA-256 and derived snapshot SHA-256 remain equal at open, reply
  and re-open; no second configured read occurs.
- Missing/ambiguous admission publishes no page, effect, committed value,
  owner/script-owner/request/party/policy/Diary mutation and exits nonzero
  with a clear refusal. Restoring a unique source and retrying the same
  terminal command succeeds.
- After accepted open, selector/file/injected-object changes cannot alter
  the admitted continuation; restart and same-context sibling preparation
  reuse the admitted immutable snapshot. Reply and re-open retain the
  original identity and expected packaged page/reply behavior.
- The terminal artifact joins actual existing state fields and explicitly
  distinguishes absent/`None` from source-backed empty values. It contains
  no vacuous `.get`-only continuity claim, records the accepted command
  sequence without an unrelated open-page refusal, and agrees with final
  source hashes.

Review by2446 or earlier only for achieved outcome, material route/scope
invalidation, necessary protected-file change, repeated equivalent failure
without an in-plan alternative, or immediate safety stop. PORT_ONLY only:
no physical Win32 input, native launch/UAC, native/captured/graphical parity,
new general pathfinder, guessed trigger, teleport, checkpoint/schema expansion,
quests, commerce or combat. C405 P333 and C400/C401/C402 proof tails stay
parked. No user action; optimization UNMEASURED. G2/G4 PARTIAL;
`project_complete:false`.
