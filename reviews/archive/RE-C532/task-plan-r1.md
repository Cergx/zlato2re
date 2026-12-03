<!-- re-plan {"cycle_id":"RE-C532","revision":1,"status":"active","type":"bounded unattended native input","global_milestone":"G3","baseline_iteration":2651,"review_baseline":2651,"N":1,"latest_review":"reviews/review-RE-C531.md","execution_status":"bounded","authorized_starts":1,"authorized_game_sessions":1,"game_launch_allowed":true,"game_launch_condition":"safe_input_preflight_and_live_unattended_gates","planned_game_sessions":1,"next_iteration":2652,"review_by_iteration":2652,"carry_over_starts":0,"carry_over_sessions":0,"reporter_required":true} -->
# RE-C532 r1/G3 — Bounded unattended native input

Both baselines 2651; N1. **Only iteration 2652, also the review deadline;
at most one unattended disposable game session, including a refused launch.
No carry-over.** Authorization: `runs/c531-c532/assignment.md`. Confirm a
safe, observable ordinary pointer path and determine whether one different
automated keyboard route produces the intended native game actions. No
combat work beyond observing the separate Space test.

## Entry and preflight

1. Default independently verifies and binds the strategist dispatch, verifies
   `reviews/transitions/RE-C531-to-RE-C532.json`, aligns STATE at 2651 and
   activates C532. Expect `activated`, `reporting:null`. C531 has no reporter;
   C530 is already acknowledged. Before substantive work pass live STOP,
   owner, mode and workflow/accounting gates, then durably begin 2652.
2. Reuse the disposable launch/load and input guards. Confirm unattended mode,
   the existing physical-idle threshold and armed operator-activity monitor,
   and game HWND/PID/foreground immediately before every new input. On loss
   of a gate, stop new input immediately; release only inputs already held
   by this run and clean up verified owned processes. Do not mask activity,
   retake focus after a refusal, or substitute manual input. Work only in
   `runtime/disposable/work`; capture game-window evidence under `runs/`.
3. Before launch, pin the source save, working copy, and any source backup
   by hash; plan a known safe, out-of-combat scene. Predeclare a harmless HUD
   target and its hover/click reactions, safe client interior, fixed scene
   landmarks for camera checks, the configured harmless panel binding and
   expected panel state, and independent Space observables. Verify focused
   foreground-free cases for target mapping, no corner reset/overshoot,
   refusal before sends, and release on a fault during a hold. If a safe
   path, key release, or observable control is not supportable, do not launch.

## One-session acceptance, in order

1. Verify the intended scene is loaded and the owned game window is settled.
   For ordinary hover and single click, remove the corner warp in the shared
   path used by the run, not just at a single HUD coordinate. Resolve
   client-to-screen once; sample the **actual** cursor position in both
   spaces before and after each move. First use one direct hover on the
   predeclared harmless HUD button, no press. Record the visible highlight
   or tooltip and compare stable world landmarks before/after to rule out
   camera scroll; cursor position or API success alone is not a pass.
2. Only if direct placement correctly lands but does not produce native
   hover, try one bounded sweep from the actual current cursor, using a safe
   local waypoint if already on target. Keep the whole path and every
   measured step inside the safe interior, never in edge-scroll zones.
   Derive each remaining move from the observed position; do not send a
   blind relative-delta batch or overshoot the final target. If no safe
   route or visible reaction, record refusal; do not click. After hover
   acceptance, recheck cursor, HUD hit region and gates, then issue one
   down/up click without moving away. Verify the expected harmless HUD
   action in a fresh frame, no unintended click or camera scroll.
3. Use **one keyboard method**: timed split scan-only `SendInput` down/up
   (`wVk=0`, `KEYEVENTF_SCANCODE`, plus `KEYEVENTF_KEYUP` on release).
   Separate down and up by one predeclared bounded, poll-visible dwell.
   This is not C520's same-batch scan pair or C528's timed hybrid VK
   injection. Do not reuse the scan helper's timed-path synthetic success
   count: record actual down/up results and timestamps. Key must start up;
   release in `finally` on every accepted down, including refusal or fault,
   and verify release before any further phase. Apply the same cleanup
   rule to mouse holds. No second press, sender, method or retry.
4. First prove this method with one harmless panel action bound in the
   disposable game's actual configuration (do not assume `I`). Record the
   binding and paired settled screenshots showing the panel was initially
   absent and opened because of the one key press, without an intervening
   click. Windows insertion, a posted message or key state alone does not
   prove delivery. If panel action or release is unconfirmed, withhold Space.
5. After the panel proof, restore and capture a fresh out-of-combat baseline
   with all modal panels closed, pointer over a harmless actor-free area and
   no hostile in contact. If not safely attainable, withhold Space. Send
   one separate Space via the same method. Record paired before/after game
   frames and an independent read-only game-state sample (e.g. C530's
   combat HUD plus the same managed hero's combat flag). Report key release,
   game-side response, and combat entry as distinct observations. Do not
   treat an unchanged key-binding object's bytes or inserted event count
   as delivery. Stop after observation: no further gameplay input.

**Moving actors:** no actor click in C532. For a future authorized click,
require a fresh same-scene join of stable actor key/identity, alive/visible
state, current screen footprint, and the actual cursor's intended hit point
immediately before mouse-down. Reacquire after movement, camera change or
stale samples; refuse ambiguity or occlusion instead of clicking a cached
coordinate. Identity is not inferred from the previous hover alone.

## Close

Preserve the measured pointer/keyboard results, paired frames, gate or
refusal reason and cleanup record. Verify released inputs, unchanged save
source/copy/backup and no owned game, DXWnd or run helper remains. Finish
2652 by the actual outcome, with a precise missing stage if acceptance was
not met. Request mandatory review; do not extend or retry. Close C532,
activate paused administrative **C533 r1/G3** (both baselines at factual
high-water, schema-only N1, zero starts, sessions or carry-over, no own
reporter), verify and acknowledge exactly one C532 result, then stay paused.

No `/loop`, second launch, attack, turn-pass, damage capture, debugger,
game memory writes, save writes, or port changes. Keep mode, STOP, owner
and roles unchanged. Native harness acceptance is not new playable/admitted
or PORT_ONLY behavior, native/port parity or measured optimization. G3/G4
stay PARTIAL; RL_24, P55 and Diary stay parked. `UA-C023-ATTACH` remains
optional; `project_complete:false`.
