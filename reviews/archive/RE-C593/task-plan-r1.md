<!-- re-plan {"cycle_id":"RE-C593","revision":1,"status":"active","type":"bounded native combat continuation","global_milestone":"G3","baseline_iteration":2683,"review_baseline":2683,"N":1,"latest_review":"reviews/review-RE-C592.md","cycle_hard_max":10,"execution_status":"bounded","operator_session_authorization_required":false,"authorized_starts":1,"counted_iterations":0,"new_begin_allowed":true,"next_iteration":2684,"review_by_iteration":2684,"authorized_game_sessions":1,"planned_game_sessions":1,"game_sessions_max":1,"resume_only":true,"resume_game_pid":25728,"resume_dxwnd_pid":12148,"initial_combat_entry_allowed":false,"game_launch_allowed":false,"game_launches_max":0,"save_reload_allowed":false,"ordinary_shots_max":5,"prior_shot_attempts":2,"additional_shot_attempts_max":3,"combat_reentries_max":2,"pre_attach_dr_gate_required":true,"graceful_detach_required":true,"detach_control_required":true,"carry_over_starts":0,"carry_over_sessions":0,"reporter_required":true,"loop_allowed":false,"retry_allowed":false,"relaunch_allowed":false,"successor_execution_allowed":false} -->
# RE-C593 r1/G3 — One resume-only session in live combat

Both baselines 2683; N1 under hard max10. This fresh grant authorizes
only iteration 2684. After verified activation and the normal gates,
default records exactly one `begin --iteration 2684` before substantive
work. C592 contributes no start, session allowance or reporting obligation.

## Outcome and acceptance

Record the actual target of Ilon's first observed native response. Accept
the equipped-hero contract only if one retaliation calculator call binds
that target as the managed hero → equipment handle → resolved resource
string → calculator addend. For a non-hero target or a missing link,
retain the actual observation and report the gap. Do not join across calls
or provoke another response to obtain a different target.

C591 admitted already-live combat but refused existing breakpoint state
before READY; zero input, shots or retaliation observations. A later
read-only sample found clean threads, not how the registers were cleared.
C593 seeks native evidence only: no new playable port behavior, admission,
PORT_ONLY acceptance or parity is established. G3/G4 stay partial;
RL_24/P55/Diary stay parked.

## Checkpoints and boundaries

1. Reuse the C591 driver and retained fixture controls. Add an
   instance-scoped `stop.request` check to `Observe.cs` in all modes:
   break the loop on STOP, run observer-owned graceful debug-register
   cleanup and debugger detach, emit `DETACHED`, and exit 0 on stop.
   Rebuild x86 and keep fixture preflight green. Make the live
   `stop_observer`, including its `finally` path, use module-level
   `drive.detach_observer_proc`: STOP → `DETACHED` → exit 0 → DR readback
   → target still alive. `terminate()` or process disappearance is not
   a substitute. Before game input, prove the exact driver detach path
   on a non-game WOW64 test process with matching READY, observed ARM,
   clean post-detach DR address/enable state and the target still alive.
   If this fails, do not spend the game session.
2. Keep the exact live strike-path fixtures green: confirmed hit with
   `ammo_unknown` → `accepted-ammo-unknown`; unconfirmed result with
   `ammo_unknown` → `unconfirmed` and stop. Retain AP, LIFE and hostility
   observations even when ammo is unknown. Neither verdict resends the
   click or refunds an attempt.
3. Resume only the already-open GoldenLand 25728 / DXWnd 12148 pair.
   Verify executable and creation identities, disposable work provenance,
   owned window and STOP/ownership/away/idle/foreground gates. Reconfirm
   already-live combat from fresh managed party, Server-row Ilon identity
   and LIFE, hero AP and visible combat bar. Missing combat or identity
   means stop: no initial combat-entry Space, launch, load menu, save
   reload, fallback process or second session. Before attaching, use the
   read-only DR gate; on busy breakpoints of unknown origin, record the
   thread and registers and stop without clearing or attaching.
4. Attach exactly one retaliation `Observe.exe`, not `ObserveCost.exe`;
   require its fresh session-owned READY before any combat input. Carry
   both C589 attempts against the five-attempt ceiling; at most three
   more attempts. Keep the two in-session reentry limit; no reset of the
   shot count, and no reentry to salvage initial admission. Gate every
   action on fresh turn/actor/aim and input state. At hostility, stop all
   combat input and observe without another shot or yield key. Stop at
   the first unresolved live gate or operator activity.
5. After capture or blocker, if an observer was started, use the same
   proven detach path and confirm the original game remains alive.
   Record any unverified cleanup as a blocker; do not call it detached.
   No save or equipment changes. Leave GoldenLand and DXWnd open.
6. Finish 2684 once, distinguishing offline qualification, game
   observations and any refusal. After one C593 outcome review, publish
   and acknowledge one short Russian result with preparation, live
   session and iteration-closing times, marking unavailable or unspent
   phases explicitly. Then pause with `/loop` off. No retry, relaunch
   or successor execution.

Administrative transition record: `reviews/review-RE-C592.md`.
Authorization: `runs/iteration2683-c591/setup-c593-assignment.md`.
`UA-C023-ATTACH` stays optional; no further user action is required.
