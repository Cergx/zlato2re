<!-- re-plan {"cycle_id":"RE-C538","revision":1,"status":"active","type":"bounded unattended native keyboard check","global_milestone":"G3","baseline_iteration":2654,"review_baseline":2654,"N":1,"latest_review":"reviews/review-RE-C537.md","execution_status":"bounded","authorized_starts":1,"counted_iterations":0,"authorized_game_sessions":1,"game_launch_allowed":true,"game_launch_condition":"C536_slot1_route_offline_PASS_and_exact_HEAD_preflight_and_launch_self_check_and_live_unattended_gates","planned_game_sessions":1,"next_iteration":2655,"review_by_iteration":2655,"carry_over_starts":0,"carry_over_sessions":0,"reporter_required":true} -->
# RE-C538 r1/G3 — Bounded unattended native keyboard check

Both baselines 2654; N1, sole iteration and review deadline **2655**. At
most one unattended disposable game session, conditional on the offline
and live gates. No carry-over. Authorization: `runs/c537-c538/assignment.md`.
Latest review: `reviews/review-RE-C537.md`.

## Outcome and acceptance

In the independently confirmed native `slot1` scene, prove one timed
scan-only J by a closed-before/open-after diary frame pair and confirmed
key release. Then prove standard X closure and check one Space without
attacking. Judge Space by its observable in-game response (e.g. C530's
combat UI and matching hero-state change), not by insertion counters.
Record any unconfirmed response as such. Closure of the authorized
experiment also requires evidence of save and settings preservation
after exit; an unverified restoration is not a pass.

## Single-pass checkpoints

1. **Entry and offline gate.** Default verifies and binds the strategist
   execution, verifies `reviews/transitions/RE-C537-to-RE-C538.json`,
   aligns STATE and activates C538, without a C537 reporter or C536
   redispatch. Check live STOP, owner, mode and accounting; durably
   `begin --iteration 2655` before substantive work. Adapt the proven
   `runs/iteration2654-c536/` slot1 path in a new run directory. Reuse
   the aligned picker and actual-build object-2 confirm binding; qualify
   closed/open diary discrimination and the standard X hit against
   retained frames. Qualify the scan-only release path offline, including
   an interrupted hold. Preflight the exact session import closure
   against HEAD using normalized Git objects; exclude foreign changes
   from the run or prove equivalence on the consumed surface. Preserve
   foreign bytes. Pin the run, resolved runtime/profile, dependencies,
   resource and references, including the live driver's self-check
   before launch. Predeclare key timing, observations and timeouts. Any
   unmet offline condition means zero launches.
2. **Load once.** Keep focus, physical idle, owned process/window and
   client geometry gates through input, waits and captures. Use the C536
   second-row `slot1` path. Require picker `ACCEPT`; issue one click at
   the actual resource-derived confirm point (C536 `(618,693)`), retain
   the immediate frame and independently prove scene load with scene
   imagery and the managed hero/party check. Retain the closed-diary
   baseline in that scene. No HUD-open detour.
3. **Check keys once, in order.** Use the chosen timed split scan-only
   method: one down and matching up for J, with release guaranteed on
   interruption even if a gate drops. Save the before/after frames;
   the actual diary opening is required. Do not gate J on any camera
   comparison. If camera is measured, compare only frames in which the
   same landmarks are visible and report it separately; otherwise say
   unmeasured. Only after J works, click the standard X once and verify
   the diary is closed. Then send/check one Space without attack, with
   confirmed release and paired game-side observations. Stop at the
   first unmet condition; retain the exact reason and refusal frame
   (or last safe frame if capture is refused). No second key press or
   alternate input fallback; an emergency matching release is cleanup
   only, never a new action.
4. **Preserve and close.** Before launch retain the save census and
   config/scoped HKCU preimages (including presence/type); after safe
   owned exit, compare the saves and verify original settings. Restore
   only safely attributable settings changes and re-check. Record any
   ambiguous process, setting or unverifiable restore explicitly; do
   not guess or restore unrelated state. Finish 2655 by actual outcome,
   request review at 2655, close with no carry-over, acknowledge one
   verified C538 result with a fresh parent-clock `recorded_utc` supplied
   to the reporter, then pause. No further experiment is authorized.

## Boundaries

Only the existing disposable work runtime may execute or be changed;
no save writes, actor clicks, attacks, damage capture, retry, relaunch
or `/loop`. No port, gameplay or parity claims beyond observation;
effects unmeasured unless measured. G3/G4 stay PARTIAL; RL_24/P55/Diary
stay parked. Mode, STOP, owner and roles unchanged. No user action
required; `UA-C023-ATTACH` stays optional. `project_complete:false`.
