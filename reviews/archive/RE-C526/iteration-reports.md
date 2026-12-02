<!-- re-reports {"cycle_id":"RE-C526","revision":1,"review_baseline":2648,"N":1,"execution_status":"bounded","authorized_starts":1,"authorized_game_sessions":0,"game_launch_allowed":false,"planned_game_sessions":0,"next_iteration":2649,"review_by_iteration":2649,"carry_over_starts":0,"carry_over_sessions":0,"reporter_required":true} -->

# Active autonomous RE iteration reports

RE-C526 r1/G3: one authorized background observer-READY qualification,
sole start and review deadline 2649; no game launch or session.
Initially empty. C525 has no starts or reports; its plan and REPORTS
are archived verbatim. No C525 reporter or C524 redispatch.

<!-- re-start {"iteration": 2649, "iteration_id": "Iteration2649", "cycle_id": "RE-C526", "started_utc": "2026-12-02T19:24:14.775645+00:00"} -->

<!-- re-report {"iteration": 2649, "iteration_id": "Iteration2649", "cycle_id": "RE-C526", "outcome": "completed", "body_sha256": "9704c2d4920c781d08c1e9effdba5f755c72557da8c5476d21c8938bd5190a83"} -->
# Iteration 2649 (RE-C526) — offline qualification of the patched observer READY

## Scope

Background fix and verification of the C524 observer game-mode READY; no game launch, no input, no product change.

## Fix (isolated copy of `runs/iteration2648-c524/Observe.cs`)

- `TargetKey` default 0; the game mode requires the actual managed hero key from the independent load confirmation (the C524 `live/hero.json` key 1 passed by `c524.py`); no default 22.
- `ReadyActors`: the occupancy bitmap bit of the actual key (byte `key>>3`, bit `1<<(key&7)`); the fixed slot-22 (0x40 at byte 2) and slot-2 (0x4 at byte 0) checks are removed. Kept: world/table/capacity, actor record key, alive flag, positive LIFE, managed client proxy vtable+key, and the two-consecutive-equal stability used by game capture.
- The inherited `LOAD_SLOT0`/`C490_LOAD` signal is replaced by a current-session scene confirmation (`SCENE_QUALIFY` note and message with the actual key/pid; `ready.json` carries target and `scene:"current-session"`).
- Read errors are recorded (`READ_ERROR` note; the test's per-condition log).

## Offline controls

The test calls the same `ReadyActors()` the game mode calls, against a synthetic child mapping the client/server globals at `0x12000000`/`0x14000000`; the executable is a new x86 build. Results (`runs/iteration2649-c526/ready-results/summary.json`):

- positive (hero key 1, own bitmap bit set, slots 22 and 2 empty): READY true, stable true; `TargetKey=1`, `IsTarget(1)` true, `IsTarget(2)` false.
- load incomplete (`world` absent): no READY (`world0`).
- proxy absent: no READY (`proxykey:0`); proxy pointing at another actor (key 2): no READY (`proxykey:2`).
- synthetic read error at the record: no READY; error `ReadProcessMemory @15000004` recorded.
- lone valid sample: no READY; changed snapshot: no READY (`life:0`); valid/refusal/valid: no READY.
- The first positive attempt observed a transient synthetic read at `0x14088dc4`; the same test re-run passed; the dedicated read-error case refuses.
- The six-case target-1 factor preflight against the rebuilt executable passed (full/empty 7→1 and 3→1, bad-context and wrong-pair refusals); the capture binding is unchanged.

## Not done

No game launch, input, live readiness claim, or product change. The live slot1/hero-1 READY remains to be validated in a separately authorized session.

## Next

Future separately authorized session: load with the fixed observer, verify its live READY and scene for hero key 1, then the predeclared hybrid Space diagnostic and only on confirmed combat one reverse strike. No relaunch, retry or `/loop`.
<!-- /re-report -->
