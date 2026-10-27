<!-- re-plan {"cycle_id":"RE-C065","revision":1,"status":"active","type":"Foreground-free Kotar terminal checkpoint continuity","global_milestone":"G5","baseline_iteration":1282,"review_baseline":1282,"N":3,"latest_review":"reviews/review-RE-C064-r1.md"} -->

# RE-C065 — Keep the earned terminal Kotar session across processes

## Coherent outcome and accounting

Let a user of `python -m replay.kotar_terminal` explicitly save the EXISTING
supported settled Kotar session, quit, reopen that same earned state in a fresh
foreground-free process, perform its one supported retained repeat, save again
and reopen the terminal closed-repeat state. Preserve the same modeled Hero,
money/items, script values, quest/diary date/linkage, closed delivery generation
and supported clock state. Resume must not re-run the initial grant or register
the road again. This is independently useful terminal-session continuity,
explicitly calculated PORT_ONLY; not a native save or whole-world restore.

C065r1/G5/N3, baseline/review1282; zero starts/reports. First eligible1283,
mandatory interval review by1285 or standing early criterion. Normally3–5
dependent starts; N is a maximum, not a quota. Hard ceiling10 unique cycle starts,
including failed/interrupted/research-only work. Preserve every start/report and
failed attempt across any same-outcome revision; do not manufacture three steps.

C064 CLOSED COMPLETED finalr1/G1: three starts1280–1282,1280/1281 PARTIAL and
1282 COMPLETED; none unfinished,7 ceiling starts unused. Its actual terminal
standard/alternate/invalid/EOF/repeat and separate connection/source recovery
acceptance is met. Admission/control/owner/RNG remain calculated PORT_ONLY,
audio unavailable, no native actor/callback/world/save parity. This new outcome
does not alter C063/C062/C060 or older verdicts. C042 RL_5 checkpoint acceptance
remains CLOSED PARTIAL; C058 restart is not resumed. Whole project incomplete.

## Necessary existing producers and caller reuse

- Read `replay/kotar_checkpoint.py`, its actual Tk save/load callers in
  `replay/input_play.py`, `_kotar_checkpoint_resource_blobs`,
  `_kotar_checkpoint_ready`, the current `KotarTerminalSession`, and
  `tests/test_kotar_session_checkpoint.py` before selecting a shared seam.
- Reuse the existing strict `KotarSessionCheckpoint`, encode/decode/load/save,
  atomic replace and exact packaged resource/item-template identity checks.
  Preserve the current format/profile and supported `closed_initial` /
  `closed_repeat` boundaries; no second serializer, terminal-only schema,
  permissive fallback, duplicated validator or general save/command framework.
- Reuse the existing PAK resolver and source-derived resource-binding producer.
  If extracting shared non-UI session conversion/path/resource code is necessary,
  migrate every affected Tk/terminal caller/test and remove obsolete duplicates.
  Do not import/instantiate Tk or construct fake Tk/presentation widgets.
- The codec has synchronized closed presentation/cache fields; represent the
  terminal's nonvisual closed delivery honestly, preserving the same generation
  invariant. Do not fabricate active GUI state or weaken validation to fit it.
- Resolve host inputs with `automation.host_paths`; validate every checkpoint
  read/write destination against project/protected roots before I/O. Checkpoints
  and controlled outputs stay project-local. No native `.sav` write or use of
  configured authoritative/legacy roots as output; no game/DXWnd changes.

## Dependent implementation → actual consumer verification

1. Trace actual closed-session/resource/path producers and caller ownership.
   Share the minimum supported conversion needed by the terminal. Preserve
   existing Tk serialization, close/drain timing, audio and admission contracts;
   exercise affected behavioral regressions. This is not broad VM/UI cleanup.
2. Add documented explicit terminal checkpoint save and startup resume controls
   using the existing path/codec contracts. Fresh launch keeps C064 behavior;
   resume validates everything before publishing state and starts settled, not
   at a fresh initial page. Missing configuration, active dialogue, wrong phase,
   pending effects or invalid input refuse readably without fresh-session fallback.
   Save failure preserves live earned state and any existing checkpoint bytes.
   Quit/EOF do not autosave or alter a checkpoint implicitly.
3. On one final product revision, launch actual processes with real stdin/stdout:
   earn→save closed_initial→quit; fresh resume→inspect same owner/item1019/1,
   money1000 and dated root482/child483→one repeat321A→save closed_repeat→quit;
   another fresh resume→inspect→refuse further repeat/current selection→quit.
   Check supported fields against the persisted structured session and existing
   source-backed references, not output literals or file existence alone.
   Confirm default no-resume, invalid commands and EOF remain effect-free.
4. Join a connection-only restore/application-edge disconnect showing persisted
   earned state is not published as success, exact callable restore and ordinary
   retry. Separately refuse a real corrupt/truncated checkpoint AND a real
   missing/foreign required packaged input using guarded project-local copies;
   exact same-path restoration must allow fresh-process resume without private
   cache reset or whole-resolver replacement. Exercise refused save over an
   existing good checkpoint and prove its bytes/live state remain unchanged.
   Preserve unique attempt transcripts, commands, exit codes, actual field
   comparisons and finite consumed-code/input/checkpoint pins before/after.

Methods/checkpoints may be combined or locally repaired. Fixtures, codec tests
and same-process object roundtrips are intermediate, not cross-process acceptance.
Do not turn local parser/observer errors into review or extra begin IDs.

## Observable acceptance and boundaries

- Ordinary documented terminal controls themselves deliver the complete
  cross-process chain, no Tk, native game, desktop capture/input or foreground
  manipulation. Both closed phases survive and unsupported progression refuses
  without duplicate item, quest, diary, grant or synthetic dialogue.
- Resume preserves supported calendar fields and uses the EXISTING PORT_ONLY
  monotonic-tick rebase policy; process downtime is not charged as native time.
  Clock update at save must be intentional and documented, not silently reset.
- Refusal is distinguishable from success before admission/publication. A missing
  or bad checkpoint never becomes an implicitly fresh successful session.
  Failed explicit save and quit/EOF preserve previously saved bytes.
- Actual OS process boundaries, clean exits, separate dependency/source recovery,
  exact restorations and unchanged immutable originals are evidenced. No cache
  reset, prerecorded output, mocked-only consumer or claimed GUI equivalence.
- Update `replay/README.md` with exact controls, paths, supported boundaries,
  source/profile compatibility, EOF/refusal/audio/time/admission limits and
  exercised verification. Existing affected Tk contracts remain unchanged;
  actual GUI work is gated by real attendance and is not needed to certify
  earlier PARTIALs. Report any shared-change visual limit explicitly.

No new native saves, RL_5 restore acceptance, restart/new-game semantics, movement,
trade/combat/travel/equipment, actor admission, new VM branches, native audio or
unresolved BT_INFO research. No re-opening exhausted acceptance campaigns.
Optimization UNMEASURED; no benchmark/infrastructure objective.

Review early only on achieved outcome, materially invalidated route/scope,
necessary protected-file change or repeated equivalent failures with no useful
in-plan alternative; always review before N exhausted/hard ceiling exceeded.
STOP/pause/mode/single-primary/review/reporting gates stand; only operator clears
STOP. No driver/role/config change, second primary, watcher, new approval gate,
attendance-only start or foreground poll. Safe independent background work is
available; UA-C023-ATTACH optional/dormant, UA-OMO-VERSION fulfilled.

Latest review: `reviews/review-RE-C064-r1.md` (`close_completed`).
Verbatim C064 finalr1 plan, all starts/reports and closure:
`reviews/archive/RE-C064/`; transition:
`reviews/transitions/RE-C064-to-RE-C065.json`; ONE closed-C064 reporter input:
`reviews/archive/RE-C064/reporter-inputs.json`. Default verifies actual strategist
bridge and transition, aligns STATE/sole NEXT at1282, activates, then completes
verified closed-C064 @task result and acknowledges BEFORE begin1283.
Reviewer does not apply activation, edit STATE/status/results/code/evidence/tests,
run tests/RE/game, dispatch agents or commit. No substantive successor work starts
through this planning transition.
