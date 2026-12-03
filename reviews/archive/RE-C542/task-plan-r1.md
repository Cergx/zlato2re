<!-- re-plan {"cycle_id":"RE-C542","revision":1,"status":"active","type":"bounded picker-geometry fix and unattended native J-check","global_milestone":"G3","baseline_iteration":2656,"review_baseline":2656,"N":1,"latest_review":"reviews/review-RE-C541.md","execution_status":"paused","operator_session_authorization_required":true,"authorized_starts":0,"counted_iterations":0,"authorized_game_sessions":0,"game_launch_allowed":false,"planned_game_sessions":1,"next_iteration":2657,"review_by_iteration":2657,"carry_over_starts":0,"carry_over_sessions":0,"reporter_required":true} -->
# RE-C542 r1/G3 — Picker geometry fix and one native J-check

Both baselines 2656, schema-only N1 under hard max 10. Only **2657**
is planned; review by 2657. Exactly one picker-geometry fix and at
most one unattended disposable game session, only after explicit
operator session authorization. **No start, fix or launch now.**
Administrative activation or a computed `execute`/next ID is not
authorization. Scope: `runs/c541-c542/assignment.md`.

## Outcome and acceptance

Replace C540's discovery geometry at the slot verdict boundary, not
the raster-size gate. In the one session, confirm `slot1` load
independently, prove a single timed scan-only J by a closed-before /
open-after diary frame pair and confirmed release, prove the standard X
closure, then check one Space without attacking. For Space, require a
game-side response to claim delivery, not insertion counts. Retain the
first refusal and prove saves/settings preservation and owned exit
even if live acceptance is not reached.

## Single pass after explicit authorization

1. **Entry.** Default independently verifies and binds the strategist
   bridge, verifies the transition, aligns STATE at 2656 and applies
   the administrative handoff only. No C541 reporter or C540
   redispatch. Stay paused. If separately authorized, check live
   STOP, mode, owner, unattended safety and workflow/accounting;
   durably begin 2657 before substantive work.
2. **One fix and offline launch gate.** Reuse `runs/iteration2656-c540/`
   and the C540 build/menu/key qualification gates in a new run
   directory. At the slot verdict measure the client area of the
   very HWND/PID used to capture, revalidate the owned process and
   actual foreground HWND/PID against expected identity, and compare
   the fresh client rect/size with captured bounds and raster sizes.
   Never derive the expected client size from the raster, assert a
   foreground flag without observation, or fall back to discovery
   geometry. Keep discovery data for diagnostics. Exercise the
   corrected caller-to-verdict path offline with C540's `live/01-picker.png`
   and `live/02-picker-selected.png`: discovery 1040×807, fresh
   independent client measurement 1024×768, raster 1024×768; show the
   consumer receives the fresh value and accepts second-row selection.
   With the same rasters and identity/focus but a deliberately
   different fresh size, show the raster-vs-fresh mismatch itself
   refuses, not an earlier unrelated guard. Refuse mismatched
   HWND/PID or unconfirmed foreground. Record actual inputs and
   verdicts. A manual override of `client_size` at the picker alone
   is not this proof. Requalify exact build, menu, diary/X and
   scan-release gates on the session closure; preserve foreign bytes.
   **Any offline failure means zero launches.**
3. **One unattended session at most.** Only in disposable `work`,
   with all ownership, idle, focus and capture gates intact. Use the
   already-foreground arm; no reliance on C540's unqualified
   activation/wait arm. Unconfirmed foreground means no input.
   Use proven client points Load `(770,235)`, second row `(210,222)`,
   then only on picker `ACCEPT`, resource-object-2 confirm `(618,693)`.
   Keep the post-confirm frame and independently confirm load via
   scene imagery and the managed hero/party check; row selection is
   not load confirmation. With the diary visibly closed, send one
   timed scan-only J with matching release guaranteed on interruption.
   Retain the visibly open diary frame before one resource-qualified
   X click `(944,719)`; prove the diary closed before the single
   Space. Record paired scene/state observations without acting on
   any target. Stop on first unmet gate; persist the safe refusal
   frame (or the last safely acquired frame and why no new one was
   safe), stage, actual compared values and expected criteria.
   Neither a refused gate nor loss of focus permits another action.
4. **Preserve and close.** Compare full save census and tracked
   config/scoped HKCU preimages (including presence/type); verify
   safe owned exit and any attributable restoration, on success or
   refusal. Finish 2657 with the actual outcome; review at N1 and
   close without carry-over. Acknowledge one verified C542 result
   with fresh parent-clock `recorded_utc` supplied to the reporter,
   then pause.

## Boundaries

No experiment now. No debugger, gameplay or port changes, save
writes, actor clicks, attacks, damage capture, fallback input, retry,
relaunch or `/loop`. No claim of new playable/admitted or PORT_ONLY
behavior, native/port parity or measured optimization. G3/G4 stay
PARTIAL; RL_24/P55/Diary stay parked. Mode, STOP, owner and roles
unchanged. `UA-C023-ATTACH` remains optional. `project_complete:false`.
