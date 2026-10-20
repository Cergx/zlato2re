<!-- re-reports {"cycle_id":"RE-C032","revision":3,"review_baseline":1045,"N":3} -->

# Active autonomous RE iteration reports

RE-C032 r3,G2; original baseline1038,review1045,N3 NEW starts,0/3;
cycle7/10 unique starts1039–1045, all seven final PARTIAL reports, no unfinished IDs.
Firstunused1046; only three cycle starts remain, authorized after revision application.
R2 reviewed PARTIAL; same cycle stays open, no report reset/rename/reporter.
Decision:revise_approach. Default verifies/applies ready in-cycle receipt
`reviews/transitions/RE-C032-r2-to-r3.json` with verify-revision/revise, NOT activate.
Review:`reviews/review-RE-C032-r2.md`; r2 plan/pre-r3 reports VERBATIM under
`reviews/archive/RE-C032/`, revision2-closure.json declares cycle_closed:false.

Outcome unchanged: native-backed bounded southward INDIRECT RL_5 detour through
the actual movement/input/display consumer, scales1/2, settled arrival and
subsequent-command continuity. Native capture/direct south return is insufficient.
1039 native route mismatch;1040 same-sample mismatch;1041 branch unknown;
1042 offline guard;1043 drift abort before down;1044 occupancy/ranking replay;
1045 source-order finding, no correction implemented/validated. No new production
movement, native southern arrival or actual consumer acceptance. Preserve failures.
Next interval combines at most one bounded cursor correction with second exact-frame
revalidation, guarded native contract, supported integration and actual scales1/2
acceptance; no guard-only campaign, blind repeat or weakening of fail-closed gates.
C031 stays closed partial10/10, reporting acknowledged, no rarity line.
No start while pending review/application or live safety gates remain unsettled.

Append canonical start/report markers below through `tools/re_workflow.py`.

<!-- re-start {"iteration": 1039, "iteration_id": "Iteration1039", "cycle_id": "RE-C032", "started_utc": "2026-10-20T14:01:10.971220+00:00"} -->

<!-- re-report {"iteration": 1039, "iteration_id": "Iteration1039", "cycle_id": "RE-C032", "outcome": "partial", "body_sha256": "77fce9eccce13179557c335d33f39177d5145e9ab1e84f316c3ff84f998f2f21"} -->
# Iteration1039 — RE-C032 r1 (G2, 1/4) — live route mismatch

**Outcome: partial.** Offline replay applied the southward predicate (`target.y > start.y`) to 1324 retained exact-frame rows: 466 selections, 10 distinct targets. This is not a new native result. In one disposable native run, all scene/slot/focus/module identity gates passed. The exact command-time frame selected start `[73,81]` → target `[65,82]`; the port expected `[[69,83],[66,83],[65,82],[65,82]]`, while the sampled native route was `[[70,83],[66,83],[65,82],[65,82]]`. The first waypoint diverged. One bounded mouse down/up occurred before the runner rejected the mismatch; the first post-up sample showed entity 1 at `[71,82]`, action 5, route active. No settled arrival or subsequent-command continuity was captured.

The runner reported cleanup true; process enumeration found no GoldenLand/DXWnd process; disposable reset restored baseline hashes with no external writes. Protected-input fingerprints matched before/after. No production change. Product evidence: `evidence/product-iteration-1039.json`. Next: investigate the first-waypoint divergence from the captured request/frame before any equivalent repeat; preserve this failure and continue C032 toward integration and real Tk scales 1/2. Usage/time: unavailable.
<!-- /re-report -->

<!-- re-start {"iteration": 1040, "iteration_id": "Iteration1040", "cycle_id": "RE-C032", "started_utc": "2026-10-20T14:18:00.699957+00:00"} -->

<!-- re-report {"iteration": 1040, "iteration_id": "Iteration1040", "cycle_id": "RE-C032", "outcome": "partial", "body_sha256": "6a892b3b7c6131867f3a3831aed5ad846efbf4cf04a362964e861b97095c72ad"} -->
# Iteration1040 — RE-C032 r1 (G2, 2/4) — route divergence isolated

**Outcome: partial.** An offline replay (`runs/iteration1040-route-divergence/diagnose.py`) hash-validated the captured occupancy frames and compared `NativeRouteWorld.plan` with the first sampled initialized native route. For Iteration1039, entity1 remained at `[73,81]`; the sample frame predicted `[[69,83],[66,83],[65,82],[65,82]]`, while the native buffer held `[[70,83],[66,83],[65,82],[65,82]]`. The same replay method matched the retained Iteration1006 north/east native control exactly. Iteration1039's selector frame preceded pre-down by 134.52 ms; 10 raw occupancy cells changed before the first route sample, including party movement. This exposes stale-frame risk but does not explain the first waypoint: same-sample-frame replay still diverges. The planner's exact input-consumption instant and directional search/compression cause remain unresolved.

No game runtime or input in Iteration1040; no production change. Evidence: `evidence/product-iteration-1040.json`; replay output: `runs/iteration1040-route-divergence/analysis.json`. Next: trace the bounded southward search/compression dependency against the positive control; validate the selected target from the final pre-down frame and abort before input if stale. No guard removal or target whitelist. Usage/time: unavailable.
<!-- /re-report -->

<!-- re-start {"iteration": 1041, "iteration_id": "Iteration1041", "cycle_id": "RE-C032", "started_utc": "2026-10-20T14:29:38.276024+00:00"} -->

<!-- re-report {"iteration": 1041, "iteration_id": "Iteration1041", "cycle_id": "RE-C032", "outcome": "partial", "body_sha256": "b4fa3a576260beab4865d66d9b075b42aeca60e6110b63323b7cf846f9705f25"} -->
Intended: trace Iteration1039's southward first-waypoint mismatch through the native parent/search call site and set a safe pre-down selector gate, without equivalent native input. Capstone decoding of configured authoritative Server.dll shows the parent at 0x14011B70 selecting between two candidate-validation paths: a loop calling 0x14014D70, followed on exhaustion by a loop calling 0x14012D4C; [EBX+0x4C] can enter the second path directly. Captures do not include this branch state, so neither path is attributed to the southward mismatch. The retained Iteration1006 same-frame route remains an exact positive control. `fn_bounds.py` did not validate the EBX-frame helper bounds; no whole-function semantics are claimed. Safe next input gate: rerun the existing selector on the final pre-down world frame after cursor settling and send no input if frame identity, eligibility, or selected target changed. No game/input or production code in Iteration1041. Evidence: `evidence/product-iteration-1041.json`; analysis: `runs/iteration1041-route-call-analysis/analysis.json`. Outcome: PARTIAL; cause and port integration remain open.
<!-- /re-report -->

<!-- re-start {"iteration": 1042, "iteration_id": "Iteration1042", "cycle_id": "RE-C032", "started_utc": "2026-10-20T14:37:29.513869+00:00"} -->

<!-- re-report {"iteration": 1042, "iteration_id": "Iteration1042", "cycle_id": "RE-C032", "outcome": "partial", "body_sha256": "690c2790469c2f893f95fb5ea36fbaaf7ab1701b806bf07830ccf83a01b020fb"} -->
Intended: add final-pre-down selector validation before any equivalent native movement input. Updated the reusable exact-frame observer in `runs/iteration1005-nonsouthwest-arrival/observe.py`: the final `-down` capture now reruns the selector before `button(True)`, rejects a missing candidate, changed target, changed actor start cell, or frame-ID mismatch, and refreshes the route expectation from the final frame. Updated the validation path's live-mode prefix and STOP-marker check. `python runs/iteration1005-nonsouthwest-arrival/observe.py --run-dir=runs/iteration1042-route-selector-guard --validate-only` passed unchanged-candidate control and four fail-closed controls; output confirms no game process launched. No native input or production movement change. Evidence: `evidence/product-iteration-1042.json`; runner output: `runs/iteration1042-route-selector-guard/runner-console.log`. Outcome: PARTIAL; the southward selector has not yet used this gate, and arrival, continuity, integration and Tk scales1/2 acceptance remain open. Usage/time: unavailable.
<!-- /re-report -->

<!-- re-start {"iteration": 1043, "iteration_id": "Iteration1043", "cycle_id": "RE-C032", "started_utc": "2026-10-20T14:56:07.766172+00:00"} -->

<!-- re-report {"iteration": 1043, "iteration_id": "Iteration1043", "cycle_id": "RE-C032", "outcome": "partial", "body_sha256": "8ab6bae9f60625dfe73a3ede1f9bf32cf2cc6be520faccce475ff4389d8820e2"} -->
# Iteration1043 — RE-C032 r2 (G2, 1/3) — pre-down selector drift blocked input

**Outcome: partial.** Adapted the current1005 observer in a fresh path and exercised its actual southward selector through positioning and final-down hooks offline. Positive and no-input actor-rejection controls passed. In one newly gated disposable RL_5 attempt, positioning selected entity1 from `[73,81]` to `[76,85]` on frame `6e0d6bc…`; before button-down, the captured frame changed to `adefd7b…`. A hash-linked offline replay through the same selector reconstructed final target `[77,85]` (12 candidates), not `[76,85]`; eight occupancy cells differed between those frames. The guard aborted before mouse-down, so no command, route, traversal or arrival was observed. This establishes a target change across the actual input gate, not the cause of prior route mismatch or atomic planner inputs.

Cleanup passed: owned processes terminated, disposable reset returned to baseline hashes, no external writes were recorded, HKCU restoration and protected-root fingerprints passed. No production movement change. Offline validation and captured-row replay: `runs/iteration1043-southward-contract/observe_south.py --validate-only` and `runs/iteration1043-southward-native/target-change-analysis.json`; product evidence `evidence/product-iteration-1043.json`. Next: diagnose this pre-down selector divergence from captured inputs without another blind click, then continue the bounded native contract and intended-consumer acceptance. Usage/time: unavailable.
<!-- /re-report -->

<!-- re-start {"iteration": 1044, "iteration_id": "Iteration1044", "cycle_id": "RE-C032", "started_utc": "2026-10-20T15:17:12.256732+00:00"} -->

<!-- re-report {"iteration": 1044, "iteration_id": "Iteration1044", "cycle_id": "RE-C032", "outcome": "partial", "body_sha256": "bf741a83c9cd9899879770c8fdc9db7d0a0dcc4412ad9a12bef610e445d07970"} -->
# Iteration1044 — RE-C032 r2 (G2, 2/3) — selector target drift explained by ranking inputs

**Outcome: partial.** Replayed the actual southward selector against the captured positioning and final-down rows, traced every accepted candidate, and compared its complete ranking. The actor identity/start, footprint, camera and viewport inputs were unchanged. Eight occupancy cells tagged entity2/3 differed; the selector candidate set fell from19 to12 (seven removed, none added). Target `[76,85]` remained eligible, but its calculated route changed from four cells to three. The selector ranks four-cell routes before shorter-distance candidates, so `[76,85]` moved behind `[77,85]` (four cells, Manhattan8 vs7) and the selected target changed. This explains the captured selector drift under the port algorithm; it does not explain why native occupancy changed during cursor positioning or establish native planner atomicity.

The retained Iteration1006 original-selector replay independently reproduced its recorded `[76,77]` target and route exactly. No game process or native input was used. No production behavior changed; there is still no native route/movement result for Iteration1043. Evidence: `runs/iteration1044-selector-drift-analysis/analysis.json`; source controls and positive control outputs under `runs/iteration1044-selector-drift-validation/` and `runs/iteration1044-selector-positive-control/`. Next: identify a bounded, command-time-consistent way to keep cursor target and selector frame aligned, then continue toward the native route contract. Usage/time: unavailable.
<!-- /re-report -->

<!-- re-start {"iteration": 1045, "iteration_id": "Iteration1045", "cycle_id": "RE-C032", "started_utc": "2026-10-20T15:22:20.936986+00:00"} -->

<!-- re-report {"iteration": 1045, "iteration_id": "Iteration1045", "cycle_id": "RE-C032", "outcome": "partial", "body_sha256": "bb3bbe828380076955e33233b3d9dc1b3d06e197ef0bb930c570ff3ebc9b223b"} -->
# Iteration1045 — RE-C032 r2 (G2, 3/3) — final gate requires cursor alignment

**Outcome: partial.** Inspected the actual generated sender. It fixes the selector's initial target through the bounded cursor-position loop, checks `cursor_world // (12,9) == target`, then captures one final `-down` row and calls `button(True)` immediately. The current adapter recomputes the exact-frame selector inside that final capture and aborts on target/start/frame drift. There is no retarget-and-recheck step between the final row and button-down; changing only `q.adaptive_target` at that point would leave the cursor on the old target. Therefore no correction or native input was attempted. This preserves fail-closed behavior; a future correction requires an explicit bounded sender rewrite that moves to the new candidate and revalidates cursor cell, actor start and exact final frame before the sole down event.

No game process, input, route result, production change or new native claim. Source-order evidence: `runs/iteration1045-selector-alignment/sender-order-analysis.json`; sender `runs/movement756-ground-only/observe.py:47-64`; adapter gate `runs/iteration1005-nonsouthwest-arrival/observe.py:238-275`. The r2 interval is now3/3 and the mandatory strategist review is due. Next: request and apply the review decision, then continue the same authorized cycle under its executable decision. Usage/time: unavailable.
<!-- /re-report -->

<!-- re-start {"iteration": 1046, "iteration_id": "Iteration1046", "cycle_id": "RE-C032", "started_utc": "2026-10-20T15:40:24.724751+00:00"} -->

<!-- re-report {"iteration": 1046, "iteration_id": "Iteration1046", "cycle_id": "RE-C032", "outcome": "partial", "body_sha256": "324e8379db52e9283cd228f1f548dfafc55648b2fdbc46fcf69499f299bee039"} -->
# Iteration1046 — RE-C032 r3 (G2, 1/3) — one guarded southward detour settled

**Outcome: partial.** Added a run-local, in-memory sender rewrite allowing at most one final-pre-down cursor correction. Actual transformed-sender offline controls passed: stable and one-correction cases each inserted exactly one down/up; second drift, no candidate, wrong cursor cell, changed actor start, invalid identity and invalid frame inserted zero downs. A first fresh runtime gate timed out before ground input and cleaned up. A second distinct run passed the fresh screenshot, Server.dll identity, slot1, focus, baseline, STOP/owner and protected-path gates, then issued exactly one selector-driven command from entity1 cell `[73,81]` to `[59,83]` (one down/up). Both exact-frame selections chose `[59,83]` from frame `8b1e29bf…`; the final cursor cell matched. The captured native route buffer `[60,81]→[59,82]→[59,83]→[59,83]` matched the independent exact-frame calculated route; selector eligibility required the direct route to be blocked. Read-only samples show westward traversal through the route cells and settled arrival at `[59,83]`, action0, zero velocity, no remaining path, stable float `[714.5848,750.1968]`, heading4. Cleanup verified owned-process termination, HKCU restoration, disposable baseline hashes, zero owned orphans and unchanged authoritative/legacy fingerprints.

No production route integration or actual Tk consumer acceptance. The native run exercised the stable gate; the one-correction branch is synthetic-only. Continue with bounded source-backed integration, then actual scale1/2 consumer acceptance.
<!-- /re-report -->

<!-- re-start {"iteration": 1047, "iteration_id": "Iteration1047", "cycle_id": "RE-C032", "started_utc": "2026-10-20T16:21:48.489422+00:00"} -->

<!-- re-report {"iteration": 1047, "iteration_id": "Iteration1047", "cycle_id": "RE-C032", "outcome": "partial", "body_sha256": "c97812bda1cdc4f6268163aebb490129ea121a91edf1d1e7bbf0eb2078507c97"} -->
# Iteration1047 — RE-C032 r3 (G2, 2/3) — bounded southwest route integrated

**Outcome: partial.** Admitted the exact Iteration1046 command-time raw occupancy frame as `iteration1046-southwest-detour-command`; decoded actor footprints match all 18 occupied cells. The existing native planner now admits only the captured west/south indirect slice in addition to north/west and north/east; every compressed waypoint must remain inside one backed slice. Direct routes remain supported in all quadrants; unsupported indirect directions still fail closed. Updated the real viewer label/status and limits docs.

The focused route/caller test and full `test_ground_movement.py` passed (26 tests). A real Tk scale1 session used the actual `<Button-1>` binding from matched start `[73,81]` to `[59,83]`; calculated route matched `[[60,81],[59,82],[59,83],[59,83]]`, and scheduled movement settled at world `[714,750]`, float `[714.5847778320312,750.19677734375]`, heading4, idle. 36 ticks, changed desktop screenshot, zero Tk callback errors. A first negative test incorrectly treated a clear south/east direct ray as unsupported; corrected it to an occupied-target rejection and added a direct planner rejection control.

Scale2, follow/manual camera transition, subsequent changed-camera command, and ablation/restoration acceptance remain open. No native runtime was used. See the run result, screenshots and updated scenario evidence.

The full runner covered390 tests and reported only two unrelated failing files: `test_cscript_dialogue_subset.py` has two `NameError` failures for `_calculated_retained_kotar_repeat`; `test_kotar_reply_focus_preflight.py` has two pinned-source mismatches for untouched `automation/lifecycle.py`.
<!-- /re-report -->

<!-- re-start {"iteration": 1048, "iteration_id": "Iteration1048", "cycle_id": "RE-C032", "started_utc": "2026-10-20T16:39:22.845750+00:00"} -->

<!-- re-report {"iteration": 1048, "iteration_id": "Iteration1048", "cycle_id": "RE-C032", "outcome": "completed", "body_sha256": "a166c8d82bd712e9f3f4676b7be72d20724bdf05617e6ce34a8a489346b60fe0"} -->
# Iteration1048 — RE-C032 r3 (G2, 3/3) — south/west consumer acceptance

**Outcome: completed.** The exact Iteration1046 native-derived snapshot was exercised through the real RL_5 Tk `<Button-1>` binding at scales1 and2. Both runs followed `[73,81]→[59,83]`, matched route `[[60,81],[59,82],[59,83],[59,83]]`, and settled at world `[714,750]`, float `[714.5847778320312,750.19677734375]`, heading4. No production code changed.

At both scales the actual follow control changed camera `[176,294]→[176,342]`; the same screen point resolved to `[58,83]` under the changed camera and `[58,78]` under the stale camera. The subsequent real click settled at `[58,83]` (world `[702,751]`, calculated float `[702.9699096679688,751.1646728515625]`). Active-movement unsupported/HUD clicks preserved the complete sampled mover state; manual pan disabled follow without moving the actor. Scheduled-display pixel reconstruction had zero mismatches. Direction-only in-memory ablation rejected the same `[59,83]` click without movement at both scales; restored scale1/2 runs passed. All four final sessions exited cleanly with zero callback errors; screenshot and source hashes are pinned in `viewer-result.json`.

No native game ran; these are PORT_ONLY consumer results tied to the retained native-derived route. The native one-correction branch remains unverified. This completes the active plan's scale/follow/rejection/ablation acceptance, not the broader RE project. The 10th cycle start now requires mandatory strategist review and application of its decision. Usage/time unavailable.
<!-- /re-report -->
