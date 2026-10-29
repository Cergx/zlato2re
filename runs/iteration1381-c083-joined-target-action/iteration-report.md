# Iteration1381 — C083 joined fresh-point/action-input stage

Outcome: PARTIAL. Start9/10, interval2/3. Original C083 acceptance remains unchanged and unmet. No product source, tests, or documentation changed.

## Acceptance crosswalk

1. **Native-backed nonlethal LIFE consequence in the existing RL_5 viewer — UNMET.** Iter1375 records the viewer's unsupported attack command as an expected capability gap, not a reproduced regression. Iter1380's calculator/result evidence remains conditional: the selected target and ordinary action path were not established, `FUN_14055c58` has no proven upper bound, and `FUN_1401ccac` subtracts LIFE only in its output-flag `0x400` path. This iteration recorded no distinct native target, action, LIFE result, or target-specific nonlethal bound.
2. **Same-session settled walk and current-camera Zemfira entry/close after the attack — UNMET.** The attack prerequisite remains unmet; no separate movement/dialogue defect was reproduced.
3. **Invalid/stale refusal and single-application fault coverage — UNMET.** No supported attack boundary exists to exercise combat-specific refusal or application-retry behavior. No unrelated refusal matrix or test floor was added.

## Joined runtime capture

R1 loaded a fresh RL_5 baseline (PID7856, SHA-256 `1f584e8749e777872ee6866bdc6ea225f025d5283e0bfa0bd333dccd23c084f5`) and accepted a point-selection file, but the legacy whole-scene gameplay gate rejected a later frame after ordinary in-game scene movement (scores `[15.6118,22.8089,3.1258]`, threshold18). R1 sent no hover or action. Its failure is an observer/checker issue, not product evidence.

R2 used a corrected same-process gate. The point was selected from R2's own baseline (PID11416, SHA-256 `b2771f10fcbe136679127629e8e468ce5988d353a1c4a9f9c96f29531e6ac108`) at client `(709,350)`, over the visible armored sprite; identity and hostility were unknown. The same-baseline bottom-HUD score was `2.7977` against threshold18 and foreground verification passed. One pointer-only hover followed; `target_hover_performed=true`, `target_action_attempted=false`, and `target_button_events_sent=0`.

The same-session baseline bound selected Client ID1 (`Cergx`) to Server type2 key1 at LIFE80; source `+0x109c=3` selected occupied row3, type21, with null `+0x68` pointer and fallback bytes `wpn_gun`. Other captured Client/Server keys were ID2/Zemfira (LIFE44) and ID3/Ilon (LIFE99); no screen-coordinate-to-actor identity was established. At the hover sample, owner hit target `+0x418` was zero, hit IDs were empty, cursor manager current/pending remained raw1, source `+0x2660` remained raw33686018 (`0x02020202`), and action dwords were all zero. The post-hover screenshot shows the actors no longer at the baseline point. This is one time-varying point miss, not a global target-absence or hostility claim. The HUD-only freshness gate did not establish actor stationarity.

Both R1 and R2 disposable runs completed cleanup: baseline hashes matched, HKCU was restored, disposable runtime reset, no game artifacts or external writes, and no cleanup errors. R2's inner menu-input run completed all four planned steps and restored the runtime.

## Static input trace and limits

Read-only Ghidra query of `FUN_1401d690` (range `1401d690..1401d74d`) found the store `this+0x2660 = *(argument+4)` at `1401d725`; direct callers include `FUN_14019b84` and candidate path `FUN_14017aa4` (call sites `1401a08c` and `14017e47`). In `FUN_14017aa4`, a candidate object passes a `(flags & 0x3e)==2` check and a distance branch before reaching this setter. This is static producer evidence only; it does not establish that the path ran in RL_5, represents a hostile/legal target, or caused an action.

A targeted `FuncAt` query at `FUN_14017aa4` reports no direct callers and one data reference at `0x1408e4b0`; the data reference's role and any indirect dispatch remain unresolved. The query passed positive-control, query-verifier, cleanup, and unchanged-project-hash checks. The current raw `0x02020202` field is uninterpreted; it is not treated as a target key, a negative index, or an executed guard result. No attack was sent because neither an ordinary supported input path nor a target-specific safe upper bound was proven.

The upstream `find` service returned HTTP402 for file-judgment requests; local exact-file reads/searches were used instead, and no negative conclusion relies on `find`. R1's scene-reference gate failure and R2's point-specific miss are observer/timing limitations, not product regressions.

## Next

Iter1382 is the final C083 start. If useful after live status revalidation, make it one bounded, no-action trace from the `0x1408e4b0` data reference through the ordinary target-input path and the selected result/LIFE branch, resolving whether a target-specific nonlethal bound can be established. Implement and exercise the unchanged acceptance only if ordinary support and a safe bound are proven; do not repeat point hovers or send an unsafe action otherwise. Mandatory `re-strategist @slow` review follows start10/10 and must assess evidence completeness, verification proportionality, repeated fragmentation/no-product starts, and gameplay value of the next direction. No C083 start11; close honestly and select the next gameplay-blocker task under standing authorization.
