<!-- re-plan {"cycle_id":"RE-C544","revision":1,"status":"active","type":"bounded native combat-entry observation","global_milestone":"G3","baseline_iteration":2657,"review_baseline":2657,"N":1,"latest_review":"reviews/review-RE-C543.md","execution_status":"paused","operator_session_authorization_required":true,"authorized_starts":0,"counted_iterations":0,"authorized_game_sessions":0,"game_launch_allowed":false,"planned_game_sessions":1,"next_iteration":2658,"review_by_iteration":2658,"carry_over_starts":0,"carry_over_sessions":0,"reporter_required":true} -->
# RE-C544 r1/G3 — One native combat-entry observation after Space

Both baselines 2657, schema-only N1 under hard max 10. Only **2658**
is planned, with preparation and at most one unattended disposable
session. **No start, preparation or launch until explicit operator
session authorization.** Administrative activation and a computed
`execute`/next ID are not authorization. Scope: `runs/c543-c544/assignment.md`.

## Outcome and acceptance

From the independently confirmed `slot1` scene, without first opening
the diary or another in-game panel, observe the native result of one
released Space. Keep the pre-frame and managed-hero state and a timed
post-input sequence. Give two separate verdicts: (1) **combat mode on
or off by the combat AP display**, with hero flags reported alongside
it as an independent channel; (2) **hero turn passed or did not pass**
only on a reliable hero-specific sign. Use **unconfirmed** where
coverage or sign semantics do not support either verdict, naming the
missing sign (for turn pass, an independently recognizable transition
from the hero's turn to a passed turn). A numbered ruler, a flag change
or a Windows insertion count does not prove turn pass.

## Single pass after explicit authorization

1. **Entry and preparation.** Default verifies and binds the strategist
   bridge, verifies the transition, aligns STATE at 2657 and applies the
   accounting handoff only. C543 has no reporter; C542's is settled.
   When separately authorized, pass live STOP, ownership, mode,
   unattended safety and workflow gates; durably begin 2658 before
   substantive preparation. Bind the exact disposable closure and
   reuse C542's menu, picker, load-scene, read-only hero and release
   gates (`runs/iteration2657-c542/`, `reviews/review-RE-C542.md`).
   Qualify observation against retained C530 pre/post and C542 strip-only
   frames before launch. The C530 AP display includes actionable HUD
   context (e.g. `Требуется очков действия 25`); the shared ruler and
   `38` marker and C542's crop-distance change alone are not sufficient.
   Record what the capture and read can distinguish and the sampling
   plan. If a required offline gate fails, do not launch.
2. **Proven C542 load prefix.** Use only the disposable working copy,
   with C542's already-foreground arm and idle/ownership gates. Open
   the Load picker and select the second row: require the actual same
   owned foreground HWND/PID and fresh independent client geometry at
   the slot verdict, matching capture bounds and rasters. Confirm
   `slot1` using the proven resource click only after picker acceptance.
   Independently verify the loaded scene and managed hero/party; row
   selection is not confirmation. No diary, inventory or other panel.
   Take and timestamp the unobscured pre-Space frame and same-hero
   sample (identity, LIFE, raw flags and combat bit); require the known
   qualifying noncombat baseline before input.
3. **One Space, passive observation.** Use C542's `scan_pulse` Space
   (`0x39`, scan-only, 150 ms), with gate-checked hold, unconditional
   release on interruption and key-up verification. No second press or
   fallback. On a shared monotonic timebase log down/release, then
   capture and read for up to **10 seconds after release**, with no
   further game input. Record the first visible combat AP bar and first
   hero-flag change separately: timestamp their samples, bound each
   onset by the last valid prior and first changed sample, or record
   not observed with actual coverage. Note a turn-ready sign only if
   reliably recognizable, and an hourglass cursor only if actually
   visible in retained capture. State any AP/flag disagreement and
   compare the sequence with C530's manual AP/tint/formation and flags
   66→2114; the C530 pair does not establish fine-grained order or
   latency. Stop on the first failed safety gate; keep the last safe
   frame/state, elapsed coverage and refusal reason without renewed
   input or focus attempts.
4. **Preserve and close.** On completion or refusal compare the full
   save census, source/work/backup `slot1` hashes, tracked settings
   and scoped HKCU with preimages and verify owned exit. Finish 2658
   honestly, including both verdicts and unresolved signs or any
   prelaunch refusal. Review at N1 and close without carry-over;
   verify and acknowledge exactly one C544 result with fresh parent-
   clock `recorded_utc`, then stay paused.

## Boundaries

No experiment now. In the future authorized session: no attacks,
actor clicks, second Space, save writes, debugger, game/product
changes, retry, relaunch or `/loop`. No new playable/admitted or
PORT_ONLY behavior, native/port parity or measured optimization.
G3/G4 stay PARTIAL; RL_24/P55/Diary stay parked. Preserve mode, STOP,
owner and roles. `UA-C023-ATTACH` stays optional. `project_complete:false`.
