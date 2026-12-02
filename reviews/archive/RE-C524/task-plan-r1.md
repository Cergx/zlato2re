<!-- re-plan {"cycle_id":"RE-C524","revision":1,"status":"active","type":"bounded runtime diagnostic","global_milestone":"G3","baseline_iteration":2647,"review_baseline":2647,"N":1,"latest_review":"reviews/review-RE-C523.md","execution_status":"bounded","authorized_starts":1,"authorized_game_sessions":1,"game_launch_allowed":true,"planned_game_sessions":1,"review_by_iteration":2648,"reporter_required":true} -->
# RE-C524 r1/G3 — One native Space-delivery diagnostic

Both baselines 2647; N1. **One authorized durable start (2648) and at most
one disposable game session. Review deadline 2648.** C523 closed
administrative with zero starts, sessions and reports, no carry-over and no
reporter. Authorization: `runs/c523-c524/assignment.md`. No `/loop`.

## Outcome and acceptance

Determine whether one specified autonomous Space send reaches the game itself
and whether it changes the loaded world from normal mode to combat. Report
Win32 insertion, game-side action delivery and combat entry as separate
observations. A matched game handler hit in normal mode establishes delivery,
not combat entry; a successful Win32 return alone establishes neither.
Only on confirmed combat entry, attempt one ordinary inbound return strike
on the equipped hero; accept the factor capture only when attacker, hero target,
equipment handle, populated resource row and computed term are bound to the
same call. No launch, unresolved delivery, normal mode, missing strike, or
an incomplete join are distinct outcomes, not successful factor capture.

## Preparation — after durable begin, before launch

1. Default verifies and binds the strategist execution and verifies/activates
   the ready transition. After live mode, STOP, owner, accounting and reporting
   gates, record `begin --iteration 2648` before substantive preparation. Use
   the resolved disposable runtime and a content-identified copy of `slot1.sav`;
   pin the source and retained C520 backup SHA-256 before launch
   (`runs/iteration2646-c520/saves-before/slot1.sav`, retained `a52e2e80…`).
2. Select exactly one method: after unattended/idle/STOP checks and
   `BringWindowToTop`/`SetForegroundWindow` on the owned game window (including
   its DXWnd-hosted case), verify `GetForegroundWindow` immediately before
   **one** `SendInput` call with **one** keyboard event: `wVk=VK_SPACE`,
   `wScan=0x39`, `dwFlags=0`. Record the owned HWND/PID, focus calls, actual
   foreground, event fields, insertion result and timestamps. This changes
   foreground acquisition and the input representation: the prior
   `_native_menu_input._send_scan` uses `wVk=0`, `KEYEVENTF_SCANCODE`,
   scancode `0x39` for Space and no explicit focus act, citing the DirectInput
   256-byte scan-code buffer. The earlier failed injected I/Esc/F5 cases
   lacked verified explicit focus and were non-gameplay bindings; C500 did not
   execute its scripted Space. This is a delivery hypothesis, not a proven
   DirectInput route. Check the held-key/cleanup risk before launch; the
   permitted event is a key-down without release. Do not assume process exit
   clears desktop key state, send a second event, or proceed if that effect
   cannot be safely bounded. No alternate sender, retry or manual Space.
3. Trace the actual `DIK_SPACE → vk_skip_turn` action/handler and the
   combat/turn state it consults. `GoldenLand.ini:46` and string occurrences
   (file offsets: `GoldenLand.exe` 327828, `Client.dll` 1081428,
   `Server.dll` 528792) are leads. Bind code and state to verified module
   addresses and record ahead of launch: the delivery observable (matched
   hardware-handler hit and/or attributable read-only state change), the
   normal-vs-combat predicate, and a visible fallback (specific combat
   UI/turn-indicator difference on paired screenshots). Predeclare the baseline,
   post-send sampling/settle window and what counts as ambiguity or
   disagreement. A handler hit alone is never the combat predicate. If the
   handler only advances an existing turn, retain that distinction; don't
   substitute an unrelated action. No launch if the preflight cannot support
   a game-side delivery diagnostic and a distinct combat-entry sign.
4. Reuse the target-parameterized `runs/iteration2645-c518/Observe.cs`.
   Preflight explicit target 1 with a non-hero source, populated and empty
   row branches, same-call return and branch-appropriate terms, wrong-pair
   and context-mismatch refusals, and max four hardware slots. Qualify
   readiness independently of the delivery and factor predicates. Include
   the skip-handler slot if it fits; otherwise declare two hardware-only
   phases in the same game session (delivery then factor), preflight the
   handoff under the four-slot cap, and require factor READY before any
   provocation. Preflight does not send Space to the desktop or game.

## One session — verified gates only

1. Use the C520 second-row load of the content-identified copy. Confirm
   completed load and actual managed hero independently of READY (expected
   key 1) and live wear via the character panel and 8 s slot tooltips.
   Return to the ordinary world via the retained mouse route; no console,
   cheats or equipment change. Bind target to the observed hero key,
   require same-session observer READY and a verified normal-mode baseline,
   then send the one Space by the specified method.
2. Check the predeclared signs before any target click. Preserve the focus
   record, send result, handler/field samples, before/after screenshots and
   mode verdict. If combat entry is missing, unconfirmed, or the observations
   disagree, stop without clicking the target, even on a handler hit. Stop
   equally on failed focus, failed observer/READY, user activity, STOP, or
   a failed send; no retry.
3. Only on confirmed combat entry and factor READY, one provocation click on
   a live companion; observe at most one ordinary inbound return strike on
   the hero. No further click, Space, turn-advance input or repeat. Keep
   same-session/invocation evidence joining attacker, observed hero target,
   handle, populated row and computed term. If inputs suffice, persist the
   forecast before the forecaster can access that call's actual answer, then
   compare by invocation. Otherwise document the first missing input; an empty
   row, miss or unrelated strike is not acceptance.

## Close

Preserve diagnostics in project-local `runs/`; verify source slot1 and backup
SHA-256 are unchanged and observer instrumentation is detached with no owned
game/DXWnd process left. Read-only game memory and hardware breakpoints only;
no INT3, game/process-memory writes, save writes beyond staging the copy, or
product changes. Keep mode, STOP, owner and roles unchanged.

Finish and review at 2648 with the actual delivered/blocked outcome and exact
start/session counts. Close C524, activate C525 paused administrative (both
baselines 2648, schema-only N1, zero starts and sessions, no carry-over or own
reporter), and acknowledge exactly one verified C524 reporter from its later
close inputs with fresh parent-clock `recorded_utc`; remain paused. No new
playable/admitted or PORT_ONLY behavior, parity or measured optimization.
G3/G4 remain PARTIAL; RL_24, P55 and Diary stay parked.
`UA-C023-ATTACH` stays optional; `project_complete:false`.
