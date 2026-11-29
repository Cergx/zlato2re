<!-- re-plan {"cycle_id":"RE-C408","revision":1,"status":"active","type":"default immutable RL_5 configured-source admission for the ordinary placed terminal","global_milestone":"G2","baseline_iteration":2445,"review_baseline":2445,"N":3,"latest_review":"reviews/review-RE-C407-r1.md"} -->
# RE-C408 r1 — Make one configured source the default RL_5 terminal input

## Outcome and accounting

C408 baseline/review baseline2445; next2446, review by2448 (N=3, hard
maximum10 unique starts). No C408 starts yet. RE-C407 final r1 is CLOSED
PARTIAL at2/10; its starts/reports2444–2445 and eight unused ceiling starts
do not transfer. Verify the C407 transition, activate C408 and acknowledge
its one reporter before begin2446, subject to STOP/ownership/workflow gates.

C407 made the snapshot default only for L3_3/L3_1. The ordinary no-area
`python -m replay.placed_terminal` still selects `RL_5` and reaches the
separate `configured_area_save_inputs`/`configured_session_inputs` path.
Make one immutable configured snapshot the default RL_5 terminal input and
prove the actual subprocess consumer. Keep the accepted C407 L3_3 chain;
do not reopen its lifecycle/deep-isolation tail or the C405 P333 movement
tail.

## Dependent work

1. Extend `configured_source_snapshot` with explicit `day_night`,
   `days_from_beginning` and `random_seed` values, deep immutable copies of
   rows/counts/session, the save file name, payload SHA-256 and a canonical
   derived snapshot SHA-256. Preserve the existing L3_1 result shape. Make
   ordinary `PlacedSession` use the snapshot by default for RL_5 and remove
   the separate configured rows/session reads from that constructor path.
   Add focused resolution/read-count/identity tests using project-local
   fixtures; never mutate authoritative or legacy roots.
2. Migrate the ordinary terminal, including the no-area default, to the
   default snapshot contract and retire `--configured-source-snapshot`
   after its callers/tests move. Catch the named admission refusal at the
   process boundary so missing or ambiguous selection exits nonzero with a
   clear message before page/effect/committed/owner/request publication.
   Keep the admitted snapshot stable across open, choose and re-open when
   selector, file or injected-object state changes after admission.
3. Drive the real `python -m replay.placed_terminal` subprocess with no
   `--area-key` and no opt-in flag through its existing supported RL_5
   packaged person: open, choose an offered reply, close/dismiss and re-open
   where authored. Exercise missing and ambiguous configured-source
   admission, restore a unique source and retry the same command, then
   change source state after accepted open and prove the admitted
   continuation is unchanged. Use a guarded project-local source/fault
   seam; never modify protected inputs. Retain stdout/stderr and a fresh
   structured artifact joining argv/PID, resolution/read counts, save/file/
   payload/derived identities, observed page/reply/action keys, actual
   committed, Hero-owner, script-owner, request, party/policy and calculated
   Diary fields where present, refusal/retry/source-change evidence and
   final product/test/resource hashes. Distinguish absent/`None` from
   source-backed empty values. Run only focused producer, PlacedSession/
   terminal and directly affected dialogue tests; no full suite, native run
   or Tk launch.

## Observable acceptance

- Default no-area RL_5 terminal and ordinary RL_5 `PlacedSession`
  construction perform one configured-save resolution and one payload read.
  Save/file/payload/derived identities remain equal at open, reply and
  re-open; no second configured read occurs.
- Missing/ambiguous admission publishes no page, effect, committed value,
  owner/script-owner/request/party/policy/Diary mutation and exits nonzero
  with a clear named refusal. Restoring a unique source and retrying the
  same command succeeds.
- After accepted open, selector/file/injected-object changes cannot alter
  the admitted continuation; reply and re-open retain the original identity
  and expected packaged page/reply behavior.
- The retained artifact comes from the real terminal subprocess, not a unit
  test's hardcoded action labels. It joins actual existing state fields,
  explicitly distinguishes absent/`None` from source-backed empty values,
  records the clean accepted sequence and refusal/retry/source-change
  controls, and agrees with final source hashes.

Review by2448 or earlier only for achieved outcome, material route/scope
invalidation, necessary protected-file change, repeated equivalent failure
without an in-plan alternative, or immediate safety stop. PORT_ONLY only:
no physical Win32 input, native launch/UAC, native/captured/graphical parity,
new general pathfinder, guessed trigger, teleport, checkpoint/schema expansion,
quests, commerce or combat. C407 L3_3 lifecycle/deep-isolation and C405 P333
movement/control/artifact tails stay parked. No user action; optimization
UNMEASURED. G2/G4 PARTIAL; `project_complete:false`.
