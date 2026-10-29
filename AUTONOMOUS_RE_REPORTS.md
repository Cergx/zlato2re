<!-- re-reports {"cycle_id":"RE-C083","revision":3,"review_baseline":1379,"N":3} -->

# Active autonomous RE iteration reports

C083r1/G3/N4, baseline/review1372; zero starts/reports; first1373/by1376.
Outcome: one supported player attack with a native-backed nonlethal LIFE
consequence in the EXISTING RL_5 viewer, followed by ordinary movement and
current-camera Zemfira continuation in that same session. Required legal
actor/target/action inputs remain UNKNOWN; no equip-action dependency,
captured damage replay, detached combat fixture or invented target.

C082 CLOSED PARTIAL finalr3/G3,acceptance_met:false,project_complete:false.
ALL ten PARTIAL starts/reports1363–1372 preserved verbatim; none unfinished.
Original baseline1362,final review1370/N2,final interval2/2,cycle10/10.
Membership/static event leads did not produce an ordinary item transfer,
implementation or any accepted C082 consumer action. Original acceptance
remains unchanged in its final archived plan. No r4/start11/renamed hunt.
C081 remains CLOSED COMPLETED with zero open original gates.

Review: reviews/review-RE-C082-r3.md.
Verbatim final plan/reports/closure: reviews/archive/RE-C082/.
Ready transition: reviews/transitions/RE-C082-to-RE-C083.json.
Default verifies actual bridge/verify-transition, aligns factual1372 and sole
NEXT, activates, then completes ONE verified closed-C082 @task report/ack
BEFORE first C083 substantive start. No new approval gate; common safety,
ownership, reporting and accounting gates remain. Optimization UNMEASURED.

<!-- re-start {"iteration": 1373, "iteration_id": "Iteration1373", "cycle_id": "RE-C083", "started_utc": "2026-10-28T21:30:01.526487+00:00"} -->

<!-- re-report {"iteration": 1373, "iteration_id": "Iteration1373", "cycle_id": "RE-C083", "outcome": "partial", "body_sha256": "0696f5f3bea51701188793debba7ce0f836ee97467a602df7643d9dbb07a209e"} -->
Iteration1373 PARTIAL (RE-C083 r1/G3/N4, interval1/4, start1/10): bounded slot1 RL_5 live-identity attack probe.

Intended: bind one configured RL_5 actor/target/source/action to one native-backed nonlethal LIFE consequence in the existing RL_5 scene.

Actual: two screenshot-content-gated disposable probes completed with read-only memory sampling and verified cleanup. At (672,405), owner+0x418 equaled occupied Client type2 ID2 (pointer 0x1098b1e8, CP1251 Zemfira) joining exactly one Server type2 actor key2 (0x10560d28; LIFE44; event dwords [854016,591120,39979266,197392,722193]); source ID1/key1 present (LIFE80). Cursor current raw was 12 (talk.ani), not attack IDs 2/16, so the fresh gate refused the click; no button input, no event/LIFE delta. At (760,410), owner+0x418 stayed null with cursor raw 1; no Client ID3/Server key3 association at that point, so its gate also refused; no input. Client ID3 (0x1098bc60, Ilon) and Server key3 (0x103f1e08, LIFE99) existed in both sessions but were never hover-joined.

New executable behavior: none. Acceptance unchanged and open.

Native findings: cursor-12 talk association is point-specific evidence that the target2 hover resolves to dialogue, not attack; X=attacktype_toggle remains a static label only, with owner+0x6f0 writer/setter and mode-meaning mapping unresolved per product-iterations 813-816. Target3 screenshot (hover-760-410.png) shows the actor cluster shifted from the stale estimate; fixed-coordinate ID3 targeting is refuted for that point only, not ID3 hittability globally.

Verification: both harnesses exit 0; screenshot gates passed; disposable trees/profile reset; no game/DXWnd processes remain; HKCU restored; no save/debugger/memory writes.

Proposed: next start should recover the live owner+0x6f0/mode or key-binding route to cursor 2/16 at a hover-joined target before any further attack click; do not repeat fixed ID3 coordinates without fresh same-session hit confirmation.
<!-- /re-report -->

<!-- re-start {"iteration": 1374, "iteration_id": "Iteration1374", "cycle_id": "RE-C083", "started_utc": "2026-10-28T22:56:21.380995+00:00"} -->

<!-- re-report {"iteration": 1374, "iteration_id": "Iteration1374", "cycle_id": "RE-C083", "outcome": "partial", "body_sha256": "f4ab6918698e510887a4133554ba3e72cbca69f80bf9377f5a6e554ccf3ad841"} -->
Iteration1374 PARTIAL (RE-C083 r1/G3/N4, start2/10, interval2/4).

Intended: recover the native Client cursor-selection and ordinary target-input route without reopening C082’s parked mode7/8 work.

Actual: read-only Ghidra queries on Client.dll recover `FUN_120292c4`’s gated write to cursor-manager `+0x108`, and `FUN_120c80a4`’s selected-target branches. In numeric owner mode0, its target/owner predicates select cursor IDs12,20,or16; ID16’s static asset is `attack.ani`. The mode0 input branch emits descriptor kind2 on input-interface slots `+0x5c`/`+0x44`. This is cursor/UI and request construction only: no attackability, damage path, or LIFE consequence follows from the cursor label. It does not connect this descriptor to `FUN_1401bbcc`/`FUN_14055c58`; the calculator and receiver remain separate static evidence. No live hover or target action was performed.

New executable behavior: none. C083 acceptance unchanged and open. No product/test/doc changes; no game process or input. Both disposable Ghidra queries passed their positive controls, preserved project hashes and cleaned up. Evidence: `evidence/product-iteration-1374.json`; central entry `C083_ITER1374_NATIVE_CURSOR_SELECTION`.

Next: one joined configured actor/action-to-calculated-LIFE feasibility stage; bind live source/target, prove the ordinary route reaches the native calculator/receiver, resolve enough consumed inputs to guarantee a nonlethal result before any click. Avoid more cursor-coordinate variants. Review remains due by1376. Measured usage/time unavailable.
<!-- /re-report -->

<!-- re-start {"iteration": 1375, "iteration_id": "Iteration1375", "cycle_id": "RE-C083", "started_utc": "2026-10-28T23:08:56.531268+00:00"} -->

<!-- re-report {"iteration": 1375, "iteration_id": "Iteration1375", "cycle_id": "RE-C083", "outcome": "partial", "body_sha256": "b5ce2bb1bdbdf5d47c37bbf6e61061904f9fe7c4d793852f82a3f3de7fb8a5c2"} -->
# Iteration1375 — joined C083 input/action/LIFE feasibility

Outcome: PARTIAL. Start3/10 in RE-C083 r1/G3/N4; interval3/4, scheduled review by1376.

Joined the existing Client mode0 selected-target request to the earlier synthetic Client→host command3→Server selector2 proof, the conditional Server type2 action/animation-cue path, the calculated `FUN_14055c58` event, and the `FUN_1401ccac` LIFE sink. This remains a static/synthetic chain: the route proof stops at the actor-interaction boundary; no live input, accepted action, cue, event, or LIFE delta was observed. Server selector2’s positive-LIFE/type2 gates do not establish hostility. The calculator’s normal output clamps magnitude to at least1, not to a target-specific safe maximum; actual helper, RNG, equipment/status, and mode inputs remain unresolved.

Reused same-session Iter1373 observations: Client ID1/Server key1 LIFE80; hover at (672,405) joined Zemfira ID2/key2 LIFE44 with cursor12 (`talk.ani`); ID3/key3 LIFE99 existed, but (760,410) was a point miss. No target is proved attackable, and no click was sent. Running the actual `replay/zemfira_terminal.py` consumer with `attack` printed `Refused: unknown command; state unchanged.` This confirms the planned product capability gap, not a regression. No product/test/docs changed and no C083 gate was satisfied.

The `find` exploration failed before judging because all 28 provider requests returned 402; direct source reads, grep, and the consumer smoke supplied the evidence. No Ghidra/query failure occurred this iteration; Iter1374’s positive-controlled queries are reused.

Next: obtain one supported configured target/input route and a bounded nonlethal result from its actual consumed inputs before any action; do not repeat cursor-coordinate probes. At the scheduled review by1376, re-strategist must assess evidence completeness, verification proportionality, repeated fragmentation/no-product starts, and the gameplay value of the next direction, without adding requirements or weakening C083 acceptance.
<!-- /re-report -->

<!-- re-start {"iteration": 1376, "iteration_id": "Iteration1376", "cycle_id": "RE-C083", "started_utc": "2026-10-28T23:17:35.214555+00:00"} -->

<!-- re-report {"iteration": 1376, "iteration_id": "Iteration1376", "cycle_id": "RE-C083", "outcome": "partial", "body_sha256": "8f79a0d3206202a8c4074d6b1ee51d279aa8abb3a9a8a3ac3ebd7c89dc0e4bd0"} -->
# Iteration1376 — grouped C083 calculator-input feasibility

Outcome: PARTIAL. RE-C083 r1/G3/N4; start4/10, interval4/4. Scheduled review is due before another start.

One grouped review of existing Server evidence closed the calculator dependency map. `FUN_1401bbcc` supplies source actor key (`+0x04`), target key (`+0x2660`) and selection mode (`+0xf54`). `FUN_14055c58` resolves occupied type-2 actors, checks source `+0x1504`, gates through source vtable `+0x50`, and selects configuration through vtable `+0x14`; branch bounds and outputs also depend on resource rows, helper results, random state, source/target scalars, and status/equipment rows. The normal event clamps magnitude to at least 1; `FUN_1401ccac` subtracts it from LIFE only when flag `0x400` is set. The actual RL_5 configuration, consumed values, and target-specific upper bound remain unbound.

Reused Iter1373 read-only observations identify Client ID1/Server key1 at LIFE80; target2 Zemfira/key2 at LIFE44 with cursor12/talk; target3/key3 at LIFE99 existed but the sampled point missed. No attackable target, selected-player/action configuration, or live ordinary action is established. No input is safe. Iter1375’s actual viewer refused `attack` as unknown, a planned capability gap rather than a reproduced regression.

C083 acceptance remains unchanged; no gate satisfied; no product/test/docs change and no new runtime/query. Before any new start, the scheduled strategist review must assess evidence completeness, verification proportionality, repeated no-product fragmentation, and gameplay value. Favor a grounded gameplay-action contract; do not decode unselected branches or polish terminal output without a demonstrated dependency.
<!-- /re-report -->

<!-- re-start {"iteration": 1377, "iteration_id": "Iteration1377", "cycle_id": "RE-C083", "started_utc": "2026-10-28T23:34:00.674683+00:00"} -->

<!-- re-report {"iteration": 1377, "iteration_id": "Iteration1377", "cycle_id": "RE-C083", "outcome": "partial", "body_sha256": "234c28a30c595678d135b2aacd006cff9cdbcf1c06f3e099d0b3dabd3940d4c6"} -->
# Iteration1377 — joined C083 loaded-source feasibility

Outcome: PARTIAL. RE-C083 r2/G3/N3; start5/10, interval1/3; review due by1379.

Fresh screenshot-gated slot1 capture bound owner+0x434 slot0 to party Client ID1 Cergx and Server key1, LIFE80. Source Client action+0x24=0; owner+0x41c=0 and +0x424=[0,0,0,0]; Server key1 raw+0x1504=38, +0x2660=0x02020202, +0xF54=0. Client ID2 Zemfira/key2 LIFE44 and ID3 Ilon/key3 LIFE99 existed.

At the single reused hover point (672,405), owner+0x418 remained null, hit IDs empty, cursor raw1. No target/action input, calculator branch, LIFE change, or safe upper bound. Client2 action+0x24 was 0→5 baseline-to-hover; uninterpreted. The +0xA5C+8 CP1251 decode equals signed resource_key, so no resource name/row is claimed.

All screenshot gates passed. The disposable run completed with HKCU restored, work reset/hash-matched, no cleanup errors/artifacts, and post-cleanup `no_match`. Only three gated menu drags and a no-button hover; no memory write or save.

No product regression or C083 gate met; original acceptance unchanged. Attack capability and target/config/input/bound evidence gaps remain. No code/tests/docs changed. Next: bind one target from a supported same-session identity route, not coordinate variants; decode only its selected calculation branch and implement once a legal nonlethal route is proven.
<!-- /re-report -->

<!-- re-start {"iteration": 1378, "iteration_id": "Iteration1378", "cycle_id": "RE-C083", "started_utc": "2026-10-28T23:56:33.526769+00:00"} -->

<!-- re-report {"iteration": 1378, "iteration_id": "Iteration1378", "cycle_id": "RE-C083", "outcome": "partial", "body_sha256": "4d4b439cd6fff38a7248d5aec53b02fad3b370f354b1e429cd94c2ef8083102f"} -->
# Iteration1378 — C083 calculator receiver correction

Outcome: PARTIAL. RE-C083 r2/G3/N3; start6/10, interval2/3; scheduled review due by1379. This recovers the existing start; no new start, plan revision or acceptance change.

One grouped static trace corrected Iter1376’s receiver attribution. `FUN_1401bbcc` passes `DAT_14088e00` to `FUN_14055c58`; `FUN_1402fdc0` constructs that calculator object with vtable `0x140928c0`. Its `+0x14` selector is `FUN_14053e08`; its `+0x50` mask method is at `0x140557d0`. The Server type2 actor vtable `0x1408e4a8 + 0x14` resolves to cleanup routine `FUN_14018e3c`, not the calculator selector. The calculator still compares source `+0x1504` against `FUN_1400a014`, gates `param_1[2]` using the receiver’s mask, and selects `DAT_14088df8` rows via receiver `+0x14`; the no-row numeric fallback `0x40` remains. `FUN_14053e08` resolves the source key, requires type2, and reads actor `+0x109c` as the row lookup key. The actual RL_5 value and selected row remain unobserved.

Ghidra `FuncAt` at `0x140557d0` returned no function. The existing full Server disassembly has code at the vtable target and its return paths; this is an analyzer function-boundary limitation, not absence of code. No runtime capture or input was repeated: retained Iter1377 evidence binds selected source ID1/key1 at LIFE80, but not a legal target, selected row, actual branch or target-specific nonlethal bound. The prior point miss remains point-specific.

No product regression or C083 acceptance gate was established. The viewer’s attack capability remains a planned gap. No product code, tests or docs changed; no gameplay input, memory write or save. Early review is not triggered: this correction refines, rather than materially invalidates, the route; no C083 outcome or repeated equivalent failure with no useful in-plan alternative is established. At the scheduled review boundary by1379, the reviewer must assess evidence completeness, verification proportionality, repeated fragmentation/no-product starts, and gameplay value. Original C083 acceptance remains unchanged; the whole project remains incomplete.
<!-- /re-report -->

<!-- re-start {"iteration": 1379, "iteration_id": "Iteration1379", "cycle_id": "RE-C083", "started_utc": "2026-10-29T00:29:20.920701+00:00"} -->

<!-- re-report {"iteration": 1379, "iteration_id": "Iteration1379", "cycle_id": "RE-C083", "outcome": "partial", "body_sha256": "583a06fbcda99286986b79160391886b800365ac6b814b1dd7ef25612f44029b"} -->
# Iteration1379 — C083 joined acceptance crosswalk

Outcome: PARTIAL. RE-C083 r2/G3/N3; start7/10, interval3/3; scheduled review due now.

Joined the retained native/static evidence against all three unchanged acceptance items. No legal current target, loaded selected row (`DAT_14088df8`), selected calculation branch or target-specific nonlethal upper bound is established. Iter1373’s only associated target was Client ID2/Server key2 at LIFE44 with cursor12/talk; its ID3 sample missed only at one point. Iter1377 bound selected source ID1/key1 at LIFE80, but its hover produced no association; neither capture includes source+0x109c or a live action. Iter1378’s corrected receiver trace is static; the row remains unknown.

The existing consumer’s Iter1375 `attack` refusal is a planned capability gap, not a reproduced regression. Post-attack movement/current-camera Zemfira entry-close and attack-boundary refusal/single-application fault remain unexercised dependent acceptance gaps. Iter1377’s resource-name decode and Iter1378’s Ghidra no-function result are observer/query limitations, not game behavior.

No product/test/doc change or action. No early-review trigger; scheduled review is due now. Next: verified `re-strategist` @slow must assess evidence completeness, verification proportionality, fragmentation/no-product starts, and gameplay value of the next direction. Measured usage/time unavailable.
<!-- /re-report -->

<!-- re-start {"iteration": 1380, "iteration_id": "Iteration1380", "cycle_id": "RE-C083", "started_utc": "2026-10-29T00:47:43.470523+00:00"} -->

<!-- re-report {"iteration": 1380, "iteration_id": "Iteration1380", "cycle_id": "RE-C083", "outcome": "partial", "body_sha256": "1884fc1a15bc6232a389cf6e9757f1efcb77f3d60a249488a38ee9316f323323"} -->
Iteration1380 PARTIAL — RE-C083 r3/G3/N3, interval 1/3, start 8/10.

Joined evidence: a guarded slot1 baseline bound selected Client ID1 (`Cergx`) to Server type2 key1, LIFE80; source `+0x109c=3` resolves an occupied `DAT_14088df8` row3, type21. A second gated run captured baseline and one foreground-verified, pointer-only hover in the same PID. The point `(706,407)` came from the preceding run's screenshot, not this run's baseline; this run's characters were clustered differently. Native hit pointer `0x1098a770` matched the selected source ID1/key1, not a distinct target. Cursor current/pending remained raw1; action dwords were zero. No button or action was sent. This is a stale point-selection/harness limitation and a point-specific source hit, not a global target miss or legal-target result.

The conditional row+0x68 pointer was null; its static fallback bytes decode as `wpn_gun`, with normalizer config0. That is not current action evidence: `FUN_1401bbcc` first treats source `+0x2660` as a signed target index, and the sampled raw4293656572 fails its negative check, so this dispatcher would return before its later branch. In the valid-target path, `FUN_14055c58` returns a tuple whose fourth value is clamped to at least1; `FUN_1401ccac` subtracts that value from LIFE only when output flag0x400 is set. No upper bound or actual LIFE transition was established. The queried `FUN_1404f42c`/`FUN_14034228` row-string/effect path is conditional and not reached by the sampled invalid-target state.

Classification: no product regression reproduced. The existing viewer's missing attack command remains a planned product-capability gap. Evidence gaps: distinct native target and actor+0x2660 binding, legal admission, selected result inputs, target-specific nonlethal maximum, and the unchanged attack→movement→Zemfira/fault acceptance. No product/tests/docs changed.

Verification: both disposable observer runs and the target build completed; screenshot gates passed, pointer helper sends no button, ReadProcessMemory only, baseline hashes matched, disposable tree reset, HKCU restored, no game artifacts/external writes. All six bounded Ghidra queries passed positive-control, query, cleanup, and unchanged-project checks. Earlier builder setup errors were corrected; no checker failure is treated as product evidence.

Next: Iter1381, one joined same-process capture that chooses exactly one hover point from that process's fresh gated baseline (not a prior-run coordinate), captures target hit, source+0x2660 and current action/admission, then follows only the selected calculator/LIFE path. No retry or attack without a proven target-specific nonlethal bound. Review remains due after start1382 (10/10).
<!-- /re-report -->

<!-- re-start {"iteration": 1381, "iteration_id": "Iteration1381", "cycle_id": "RE-C083", "started_utc": "2026-10-29T01:34:22.259099+00:00"} -->

<!-- re-report {"iteration": 1381, "iteration_id": "Iteration1381", "cycle_id": "RE-C083", "outcome": "partial", "body_sha256": "b9288dd3222818c047442dcacbc7f2ff8ea088f1e007f6e173c1f3c064035a66"} -->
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
<!-- /re-report -->

<!-- re-start {"iteration": 1382, "iteration_id": "Iteration1382", "cycle_id": "RE-C083", "started_utc": "2026-10-29T02:04:04.700506+00:00"} -->

<!-- re-report {"iteration": 1382, "iteration_id": "Iteration1382", "cycle_id": "RE-C083", "outcome": "partial", "body_sha256": "4e2fa44e698dd98b84180bd1c04192e57238b92503da93d9cd231f7493233ef9"} -->
# Iteration1382 — C083 grouped dispatch-trace stage

Outcome: PARTIAL. Final start10/10, interval3/3. Original C083 acceptance remains unchanged and unmet. No product source, tests, or documentation changed.

## Acceptance crosswalk

1. **Native-backed nonlethal LIFE consequence in the existing RL_5 viewer — UNMET.** No new input, attack, result, LIFE transition, target-specific upper bound, or viewer change occurred. The missing attack command remains a planned capability gap, not a reproduced regression.
2. **Same-session settled walk and current-camera Zemfira entry/close after the attack — UNMET.** The attack prerequisite remains unmet; no separate movement/dialogue defect was reproduced.
3. **Invalid/stale refusal and single-application fault coverage — UNMET.** No supported attack boundary exists. No unrelated refusal matrix or test floor was added.

## Grouped static trace

Five bounded read-only Ghidra queries ran in disposable copies with passing positive-control, query-verifier, cleanup, and unchanged-project-hash checks.

- `FUN_14017aa4` (entry `14017aa4`, body through `140182bd`) has one DATA entry reference at `0x1408e4b0` and no direct callers. A `GlobalDataRefs` query for `0x1408e4b0` returned zero decoded references; a query for the adjacent table base `0x1408e4a4` also returned zero. The zero is a directional matcher result: the address is the value stored in a slot, not the operand of a decoded instruction.
- `VtableSlotDump` at table base `0x1408e4a4` reads slot `+0x0c` bytes `a4 7a 01 14`, resolving the target `0x14017aa4`. That slot confirms the stored-function relationship without resolving ordinary dispatch: nothing in these results identifies which register holds the table, where the table base is loaded, which receiver loads it, or whether a live object dispatches through this slot.
- The handler dumps the full selected-handler path: admission/type flags, producer/global dispatch, row-bitmap checks, two distance computations, a distance comparison, then the writer call `CALL 0x1401d690` at `14017e47` in the comparison-taken arm. Static ordering only; no execution, no target identity, no branch outcome, and no selected result.
- The writer caller `FUN_14019b84` has exactly one direct caller, `FUN_1401c0f8` at `1401c1cc`. Its dumped body confirms the writer call site `1401a08c` and no decomposable ordinary entry point was established. Decompile output was empty for that function with this query; only string/instruction information was recorded.
- Class names were not recovered. There is no target-specific nonlethal upper bound, no active calculator result, and no LIFE application evidence from this trace.

No action was delivered because no ordinary input path and no target-specific safe upper bound were proven.

## Limits

- No runtime launch, input, hover, memory write, memory capture, gameplay action, product edit, test/doc change, or new requirement/test floor occurred in this iteration.
- Upstream `find` judgment failures remain external infrastructure limits; local exact reads and bounded Ghidra queries replaced the affected work. No negative conclusion depends on `find`.
- The mandatory boundary review follows immediately because start10/10 is consumed.
<!-- /re-report -->
