<!-- re-plan {"cycle_id":"RE-C534","revision":1,"status":"active","type":"bounded unattended native input","global_milestone":"G3","baseline_iteration":2652,"review_baseline":2652,"N":1,"latest_review":"reviews/review-RE-C533.md","execution_status":"bounded","authorized_starts":1,"authorized_game_sessions":1,"game_launch_allowed":true,"game_launch_condition":"offset_picker_accept_refuse_and_exact_HEAD_preflight_and_live_unattended_gates","planned_game_sessions":1,"next_iteration":2653,"review_by_iteration":2653,"carry_over_starts":0,"carry_over_sessions":0,"reporter_required":true} -->
# RE-C534 r1/G3 — Qualify the slot1 picker and one unattended input sequence

Both baselines 2652, N1. The sole authorized iteration and review deadline
is **2653**; at most one unattended disposable session, conditional on
preflight. Nothing carries over from C533. Latest review:
`reviews/review-RE-C533.md`; operator scope: `runs/c533-c534/assignment.md`.

## Entry and acceptance

Default verifies and binds the strategist bridge result, verifies the
transition, aligns STATE at 2652 and activates C534. C533 gets no reporter;
C532 reporting is already acknowledged. After the live STOP, ownership and
accounting gates, run `python tools/re_workflow.py begin --iteration 2653`
before substantive work. This is a bounded operator turn, not `/loop`.

1. **Offline picker gate.** Use C532's `live/01-picker.png`,
   `live/02-picker-selected.png`, `live/result.json` and `load-alignment.json`
   under `runs/iteration2652-c532/` with their retained pins. Record the
   screen-space outer window and client rect, the actual capture bounds,
   origin and raster size, and stable menu-anchor positions separately
   (e.g. title and confirmation-control edges, not the changing preview).
   Show that the capture transform maps stationary landmarks and sampled
   rows to the same client coordinates, including the recorded `(8,31)`
   origin delta. Exercise the actual pre-confirmation gate: ACCEPT the
   offset frame with slot1 selected and foreground valid; REJECT the
   Quick save-selected frame with identical valid foreground metadata; and
   independently REJECT the same otherwise-passing slot1 frame with the
   foreground identity lost. Retain the gate decision and reason for each.
   The unchanged old grayscale rule accepts both reindexed frames; merely
   fixing the origin or widening its threshold fails. The contrasting
   green outlines are an observed selection signal, not a focus signal.
2. **Exact-build preflight before launch.** Bind the gate run and focused
   safety/input controls to the exact code, dependencies, executable,
   configuration and invocation to be used in the session. Record HEAD
   and compare the bytes for relevant committed files directly to
   `HEAD:<path>` blobs. Do not rely on unit-level commit reconstructions.
   Pin the actual runtime inputs/build outputs and check their identities
   again at launch; the tested build and invocation must match. Preserve
   unrelated and foreign worktree changes. If the intended invocation
   would consume unverified bytes, refuse rather than overwrite them or
   launch a different build.
3. **One live sequence, only if both preflights and safety gates pass.**
   Reuse disposable `work` and content-identified `slot1.sav` copy,
   C532's guarded pointer/activity path and the retained release controls.
   Verify operator absence before launch and throughout. Once the window
   exists, verify owned identity and foreground before capture and every
   input; abort on change. Prove the selected slot before
   one confirm and verify the loaded scene independently of the picker.
   In that scene, choose one harmless HUD button that leaves a safe
   baseline for the key checks. Deliver one guarded click (one down/up);
   require its expected visible effect, the actual cursor clear of all
   edge-scroll zones throughout, and fixed world landmarks before,
   during and after the gesture. Packet insertion alone is not acceptance.
   Then, once, send a confirmed harmless binding (e.g. J only if the
   active configuration binds it to a demonstrable panel action from
   this baseline). Require its visible game reaction and a verified
   release. Only then, in a verified safe baseline, send Space separately
   once without an attack and observe its own game-side response. No
   actor targeting, turn-pass/attack action in active combat, or additional
   key/click attempt to rescue a failed observation.

Stop at the **first** unmet condition; retain the frame and exact refusal
reason. If no fresh target frame can safely be captured, retain the last
safe target frame and the refusal metadata, not the operator's foreground.
Record subsequent gates as not reached. Verify unchanged save sources and
slots, input release and owned teardown; record any unverified cleanup
explicitly. Store retained artifacts under `runs/`.

## Close and boundaries

Finish 2653 by observed outcome and review once at 2653, even if an offline
refusal used no session. Close with a paused administrative handoff, one
verified and acknowledged C534 result, then stay paused. No second launch,
retry, extension, carry-over, successor RE or `/loop`. No actor click,
attack, damage capture, save writes or port implementation. Runtime writes
only in disposable `work`; authoritative and legacy roots immutable. No
gameplay/port claim beyond observed behavior; effect unmeasured unless
measured. G3/G4 stay PARTIAL; RL_24/P55/Diary stay parked. Mode, STOP, owner
and roles unchanged. `UA-C023-ATTACH` optional; `project_complete:false`.
