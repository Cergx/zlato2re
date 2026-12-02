<!-- re-plan {"cycle_id":"RE-C526","revision":1,"status":"active","type":"bounded background observer-READY qualification","global_milestone":"G3","baseline_iteration":2648,"review_baseline":2648,"N":1,"latest_review":"reviews/review-RE-C525.md","execution_status":"bounded","authorized_starts":1,"authorized_game_sessions":0,"game_launch_allowed":false,"planned_game_sessions":0,"next_iteration":2649,"review_by_iteration":2649,"carry_over_starts":0,"carry_over_sessions":0,"reporter_required":true} -->
# RE-C526 r1/G3 — Qualify the C524 observer READY gate offline

Both baselines 2648, N1. **2649 is the sole authorized start and review deadline.**
Default verifies and binds the strategist result, verifies
`reviews/transitions/RE-C525-to-RE-C526.json`, aligns STATE at 2648 and
activates C526 without a C525 reporter or C524 redispatch. Recheck live
STOP/ownership/accounting gates and durably begin 2649 before substantive work.
Authorization: `runs/c525-c526/assignment.md`. No game launch or game session.

## Outcome and dependent work

1. Copy `runs/iteration2648-c524/Observe.cs` to an isolated project-local run
   directory. Keep C524 source and its recorded runtime artifacts unchanged.
   Bind readiness and capture to the managed hero key independently confirmed by
   the load journal and passed by the driver for the owned PID. Use C524
   `live/hero.json` and `c524.py` as the retained key-producer/argument join:
   loaded hero key 1, LIFE 80. Do not rely on a default key or treat the
   observer's own READY as load confirmation.
2. Replace the fixed occupancy checks for keys 22 and 2 with the actual hero's
   own bitmap bit. Keep world/table/capacity, actor record key and flag, positive
   LIFE, and the managed client proxy type and matching key checks. Publish
   current-session scene confirmation instead of `LOAD_SLOT0`/`C490_LOAD`.
   Bind the confirmation to the owned PID/session, actual key, world, table,
   hero record and proxy. READY still requires two consecutive equal valid
   scene reads; a refused sample breaks the pair. Do not bypass the gate.
3. Compile the isolated `Observe.cs` as x86. Use its `ready-fixture`/
   `ready-test` modes on a synthetic child mapping client/server globals at
   `0x12000000`/`0x14000000`. Test the same `ReadyActors()` and stability
   decision used by game capture, not a reconstruction or the ordinary factor
   test's READY shortcut. Any reader refactor must keep one shared game/fixture
   read path; record how both call it. Use only owned synthetic processes.

## Offline acceptance

- Positive: independently supplied hero key 1, own slot occupied and valid
  record/proxy, slots 22 and 2 not required (keep both empty in the control);
  stable reads qualify. Negative: incomplete load (world absent and proxy
  absent as separate cases), and a valid-looking proxy for actor key 2 with
  the rest of the hero-1 scene valid. No READY on a lone valid sample, changed
  snapshot, or valid reads separated by refusal. Record each check's result
  per condition, distinguishing unreached checks, false predicates and read
  errors; show a real bounded synthetic read failure refuses without READY.
- Independently assert `TargetKey=1`, `IsTarget(1)` true and `IsTarget(2)` false.
  Run the existing six-case target-1 factor preflight from
  `runs/iteration2648-c524/preflight.py` against the same rebuilt executable,
  in the isolated copy. Retain the command lines, paths, build/ABI result,
  source/executable hashes, per-case output and cleanup for review.
- Any failed required control: retain the exact failure and do not claim
  qualification. Passing is offline observer qualification only, not a
  diagnosis of C524's exact native refusal, live READY, input delivery, combat
  entry, a reverse strike or native/port parity.

## Close and boundaries

No product edits, game/DXWnd launch, game/save writes, real-game attach, input,
desktop capture, INT3, retry or `/loop`. No process writes outside the
synthetic fixture; keep source and protected roots unchanged. No new playable,
admitted or PORT_ONLY behavior, nor measured optimization. G3/G4 stay PARTIAL;
RL_24, P55 and Diary stay parked; `UA-C023-ATTACH` stays optional.

Finish/review at 2649 and close C526 by actual result, then activate C527 r1/G3
paused administrative (both baselines 2649, schema-only N1, zero starts and
sessions, no carry-over/own reporter). Acknowledge one verified C526 reporter
using archived inputs and fresh parent-clock `recorded_utc`; remain paused.
No live diagnostic is scheduled; `project_complete:false`.
