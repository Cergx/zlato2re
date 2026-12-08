---
name: zlato2re-game-command
description: Read the original GoldenLand combat log without focus or input, or execute a short operator-requested command in the already open disposable game window.
---

# Game commands

Use the OMP tool `game_window`. `mode: "status"` shows which disposable window is open. `mode: "run"` executes up to five explicit steps in order. Example: `{"mode":"run","steps":[{"action":"key","key":"J"},{"action":"wait","seconds":0.4},{"action":"frame"}]}`. Available actions are `frame`, `key`, `hover`, `click` and `wait`; mouse coordinates are inside the client. A final frame can be returned with the tool result.

For combat, start with `{"mode":"combat_log","limit":15}`. Add `"watch":5` to collect only new native messages. This reads the client's 40-record history with the game in the background. It retains repeated lines and labels misses, damage, parries, spells and deaths. A miss line establishes an unsuccessful attack by its named actor even when LIFE is unchanged. Read `CALL_CALC` or `SKIP_CALL` from a server trace when the exact target or attempt before its outcome matters. The terminal equivalent is `python -m automation.native_combat_log --limit 15 --watch 5`.

Use the coordinate click for a requested point or a confirmed UI control. For targeting a live actor use the existing actor-aware driver and verify the current game target under the cursor. Follow the project rule for dialogue scroll bursts. A tool refusal after starting an input calls for observing its effect before any further input.

The Python entry point for terminal use and small fixes is `python -m automation.game_command`. Input requires the active OMP session ID and obeys STOP. If an input step needs focus, the driver requests it for the verified game window and rechecks focus for up to ten seconds. When focus returns, use the fresh frame to re-evaluate and retry the pending unsent action yourself. If focus is still unavailable, repeat the focus check while the action is useful. Ordinary desktop activity and idle time do not gate this workflow. The driver writes one structured result and requested frames under `runs/game-command/`.

Keep small operator commands in task mode. No cycle plan, specialist dispatch or separate narrative artifact is needed. If a capability is missing, make the smallest change to the Python implementation and verify the affected path. The Python process is new on each call, so its edits take effect on the next call.
