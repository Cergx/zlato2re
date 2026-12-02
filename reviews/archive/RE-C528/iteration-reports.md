<!-- re-reports {"cycle_id":"RE-C528","revision":1,"review_baseline":2649,"N":1,"execution_status":"bounded","authorized_starts":1,"authorized_game_sessions":1,"game_launch_allowed":true,"game_launch_condition":"full_offline_qualification_pass","planned_game_sessions":1,"next_iteration":2650,"review_by_iteration":2650,"carry_over_starts":0,"carry_over_sessions":0,"reporter_required":true} -->

# Active autonomous RE iteration reports

RE-C528 r1/G3: both baselines 2649, N1, sole authorized start and review
deadline 2650. At most one unattended disposable session after full
offline qualification of the same observer; no retries, carry-over or
`/loop`. Finish/review by actual result, activate paused administrative
C529, acknowledge one C528 report and stay paused. C527 has no reporter.

<!-- re-start {"iteration": 2650, "iteration_id": "Iteration2650", "cycle_id": "RE-C528", "started_utc": "2026-12-02T20:25:20.161928+00:00"} -->

<!-- re-report {"iteration": 2650, "iteration_id": "Iteration2650", "cycle_id": "RE-C528", "outcome": "partial", "body_sha256": "2cb2edc4d7b63391b13d282e61cefcae367943231d74984d3d101547803637ca"} -->
# Iteration 2650 (RE-C528) — same-build offline gate green; live READY fired; Space delivered nothing

## Scope

Operator-authorized: full offline qualification of the exact game-bound observer build as the launch gate, then at most one unattended disposable slot1-copy session only if all green. No /loop, no retries. C527 stayed zero-start administrative.

## Offline gate (build `eeafbd702c0e44bce1157943859f254245985295285c7d745f611a6fe998d386`)

`Observe.cs` `fa1dfe91ec611cd167a25e1a730d376980861cfea40180aff469b5ab51837a74`, x86. Game-mode stability now calls a shared `PairReady(prev,cur)` predicate also used by the offline harness; no forced verdicts. The offline `ReadyTest` records a per-sample tuple/reason trace.

- `positive` (two+ equal valid hero-1 snapshots, slots 22/2 empty): READY true, stable true, reasons ok/ok/ok.
- `one_sample` (exactly one valid sample): READY false, stable false; sample itself valid.
- `different_valid` (two valid snapshots differing in the managed proxy handle): READY false, pair12 false.
- `null_proxy` (literal null proxy pointer): READY false, reasons proxy0 x3.
- `refused_between` (valid/refused/valid via record-key intervention): READY false, pairs false.
- Target binding on every case: `TargetKey=1`, `IsTarget(1)` true, `IsTarget(2)` false.
- Six retained target-1 factor preflights on the same binary: PASS (full/empty 7→1 and 3→1 factor 22; bad-context and wrong-pair refused); `preflight.json` pins the same SHA-256 pair.

## Session (nonce `e10718d68ea98fe1`, PID 19700)

- Load: second-row gate passed; hero key 1/LIFE 80, world `0x3f5a510`, table `0x3f61170`, record `0x40e5b8c`, proxy `0x1045f150`; companions key 2 Zemfira LIFE 44 and key 3 LIFE 99.
- Worn gear live via 8 s tooltips: Платиновый арбалет зимы, Серебряная кольчуга ловкости, Облегченные золотые поножи интеллекта. No console/cheats/gear change.
- Live READY fired (`C490_READY: 19700`; `ready.json` target 1, actors world/table/record/proxy, scene `current-session`) — first live READY for the fixed observer.
- One hybrid Space (`wVk=0x20`, `wScan=0x39`, 180 ms hold, explicit key-up), foreground verified, insertion 1/1 each.
- Delivery: UNCONFIRMED — `vk_skip_turn` client object (ptr `0x30a7120`) byte-identical before/during/after; baseline vs post-Space actor rows identical.
- Combat: UNCONFIRMED — paired pre/down/post frames show the same travel scene and HUD with no combat/turn display; state agrees.
- First blocker `combat_entry_unconfirmed`: stopped with no target click, no strike, no forecast. Teardown clean (observer terminated, no remaining game/DXWnd); slot1 and backup unchanged (`a52e2e80…`).

## Not done

No strike, populated resource row, factor or forecast; the hybrid Space path produced no game-side effect. No product change, parity or measured optimization.

## Next

Review the actual outcome; activate paused C529; acknowledge one C528 Russian report; stay paused. Any future combat-start work needs a different proven input method; no relaunch/retry/`/loop`.
<!-- /re-report -->
