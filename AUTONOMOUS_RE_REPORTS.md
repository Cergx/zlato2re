<!-- re-reports {"cycle_id":"RE-C026","revision":1,"review_baseline":1003,"N":4} -->

# Active autonomous RE iteration reports

RE-C026 r1, G2, baseline/review baseline1003, N=4; **0/4 starts consumed**.
Target: one native-backed non-southwest indirect RL_5 detour through matched
bounded world inputs, actual calculated movement and subsequent viewer command.
No new directional result, natural admission or native camera parity is claimed.

RE-C025 genuinely completed early in Iteration1003, final r1, **1/3 starts**;
no unfinished iteration and no N-exhaustion claim. Its verbatim final plan and
complete reports, accounting and hashes were verified before this reset:
`reviews/archive/RE-C025/task-plan-r1.md`, `iteration-reports.md`, `closure.json`.
Review: `reviews/review-RE-C025.md`. The closure/review explicitly retain the
old stale0/3 prose header, failed local attempts, wrong product scale2 screenshot
hash and absent attempt4 failure JSON; successful consumer evidence is independent.

Actual added behavior: default-off PORT_ONLY calculated-entity camera follow,
manual disable/reacquire and world-correct post-view clicks in the real Tk
viewer at scales1/2. The long first route was a producer ablation; the second
real route used restored production follow. Captured admission/fixed occupancy,
proxy art/HUD and bounded southwest/axis indirect support remain; no native
camera behavior, expanded terrain or whole-game progression was recovered.

Transition: `reviews/transitions/RE-C025.json`. No new RE in the C025 transition
invocation. Default must independently verify/activate, align factual STATE
high-water1003 and sole NEXT, then dispatch one closed-C025 task-role reporter.
No completed Russian result is claimed here. Default owns pending/reporting status.

Append canonical start/report markers below through `tools/re_workflow.py`.

<!-- re-start {"iteration": 1004, "iteration_id": "Iteration1004", "cycle_id": "RE-C026", "started_utc": "2026-10-17T22:38:29.067555+00:00"} -->

<!-- re-report {"iteration": 1004, "iteration_id": "Iteration1004", "cycle_id": "RE-C026", "outcome": "research-only", "body_sha256": "e012593c9af21ea554c106d816a8331f9040944f8d6df67da05df9dc62c60930"} -->
RE-C026 r1 / Iteration1004 — research-only, partial result. Intended: obtain a native-backed non-southwest RL_5 detour and integrate it through the real mover. Ordinary native movement reached staging (73,71). From exact command-time frame fbefd95..., the selector chose target (62,72); NativeRouteWorld predicted [[63,73],[62,72],[62,72]], matching the accepted native route element-for-element after tuple/list normalization. Native post-command samples show movement in flight, not settled arrival. A later fixed-normalization run failed before the detour because the staging target was not accepted; entity 2 occupied the same staging footprint in another equivalent run. Stopped retrying the fixed cell. No production behavior or actual Tk consumer change. Evidence: evidence/product-iteration-1004.json and the linked runs/iteration1004-* paths. Next: choose a new exact-frame safe stage, capture settled arrival, then integrate supported behavior inside C026. Usage/time unavailable.
<!-- /re-report -->

<!-- re-start {"iteration": 1005, "iteration_id": "Iteration1005", "cycle_id": "RE-C026", "started_utc": "2026-10-18T01:06:50.249715+00:00"} -->

<!-- re-report {"iteration": 1005, "iteration_id": "Iteration1005", "cycle_id": "RE-C026", "outcome": "interrupted", "body_sha256": "945da68768c03558570e0a2152d9bf722e2f03507561125528edb6244ab8b02c"} -->
RE-C026 r1 / Iteration1005 — interrupted, no runtime launched. An explicit operator stop was present in runs/opencode-control/STOP (requested 2026-10-18T01:06:38Z) when this invocation read it, so the native experiment was not started. Durable work completed before the stop: a bounded one-shot observer (runs/iteration1005-nonsouthwest-arrival/observe.py) that drops the twice-rejected fixed staging cell and instead picks a non-southwest indirect target from the exact command-time terrain/occupancy frame at the natural slot1 start (73,81), requiring a blocked direct ray, an available bounded occupied route, and a multi-bend (>=4 route cells) preference; its transform-only validation passed without launching a process. The selector was then replayed offline over the retained Iteration1004 capture (1324 samples, 69 error-free frames): it produced candidates on 1010 rows and chose (73,81) -> (75,76) with NativeRouteWorld route [[73,77],[74,76],[75,76],[75,76]] on frame 89acbd09.... The same replay corrects the Iteration1004 record: that run's native_route_match=false was only the tuple-vs-list comparator — its recorded native route [[63,73],[62,72],[62,72]] is exactly equal to the same-frame expectation, so native route agreement for that frame is confirmed. No settled arrival was captured, no native route was observed, no production or Tk behavior changed, and no process or instrumentation cleanup was needed (process enumeration found none). Evidence: evidence/product-iteration-1005.json. Next: after an explicit operator resume, run the already-staged observer against a fresh exact-frame target, capture settled native arrival, then integrate only the supported bounded subset through GroundMovement and the real RL_5 viewer.
<!-- /re-report -->

<!-- re-start {"iteration": 1006, "iteration_id": "Iteration1006", "cycle_id": "RE-C026", "started_utc": "2026-10-18T13:10:23.697214+00:00"} -->

<!-- re-report {"iteration": 1006, "iteration_id": "Iteration1006", "cycle_id": "RE-C026", "outcome": "partial", "body_sha256": "3cfff6efb6cbb9524feb16741f28fa355feb3c6fcb16f2fe11416a13bdda4686"} -->
RE-C026 r1 / Iteration1006 -- partial, one native milestone achieved (plan step 2).
Intended: run the Iteration1005 staged exact-frame natural-start observer, review the
before-command screenshot gate, let the live selector re-pick the target from the exact
command-time occupancy/terrain frame, and require both native route-buffer agreement with
the same-frame NativeRouteWorld expectation and a settled native arrival in the requested
target cell. No viewer/production integration.

Actual: one bounded disposable slot1 RL_5 run, read-only sampling only, no debugger,
breakpoint, patch or injected call. The gate frame (screenshots/before-command.png,
sha256 2a651615ae2d913b32773057a8a1280c7557bb32f3e65507528ed002bc840416) was reviewed as a
loaded gameplay scene (party portraits, minimap, terrain, three actors, HUD) and only then
released through runs/iteration1006-nonsouthwest-arrival/allow-ground-input. The live
selector then chose from its own command-time frame
(6b6a7f7859fa22a0a43e764138e3f8d2e3bb6b607f3b645636a7dbd2224da5a4, natural start 73,81,
20 candidates, direct ray blocked): target (76,77), calculated route
[[74,78],[75,77],[76,77],[76,77]], client cell centre (742,403).

Native result: the single bounded ground command was accepted (destination 0,0 -> 76,77,
cursor-world gate converged) and the native route buffer read back from the process equals
that same-frame expectation element-wise -- [[74,78],[75,77],[76,77],[76,77]],
initialized 1, remaining_index 2, current_cell [74,78], native_route_match true. The
read-only sampler (2102 samples, 0 errors) recorded contiguous intermediate cells
(73,81)->(73,80)->(74,79)->(74,78)->(74,77)->(75,77)->(76,77) over 0.65 s with
path_remaining 2->2->2->1->1->0 and a distinct velocity vector per route leg, then a
settled end state in the requested cell: current_cell and destination (76,77), action 0,
velocity (0,0), path_remaining 0, position (915,697) from (882,733). Controlled actor
identity held throughout (entity_id 1, vtable 0x1408e4a8, selected_entity_id 1, camera
fields 176,294,44,73 unchanged pre/post/arrival, viewport 0,0,1024,720).

Verification: observe.py --validate-only passed again before the run; the run finished as
COMPLETED_SLOT1MOVE with cleanup_ok true (disposable reset passed, baseline hashes matched,
external_writes false, no owned orphan process, HKCU restored, input integrity true for
authoritative_zlato2/authoritative_dxwnd/legacy_zlato2, no debugger state to restore). The
reproducible analysis runs/iteration1006-nonsouthwest-arrival/analyze_trajectory.py derives
trajectory-analysis.json and passes all five falsifiable checks, including that the
selector frame hash really occurs in this run's sampler rows, that the distinct-cell steps
are adjacent with non-increasing path_remaining once commanded, and that no consecutive
moving sample jumps more than one cell (0.556 cells maximum, so no teleport). Only the two
expected run-local artifacts were preserved (dxwnd.gui.log, dxwnd.ini).

Limits (why this is partial, not the cycle outcome): the real Tk RL_5 viewer was not
launched and no route/segment family was integrated into GroundMovement, so the plan's
"usable through the actual viewer" completion is not met and no post-route command
continuity was measured. Native support here covers one target family on one scene/frame
(slot1 RL_5, 73,81 -> 76,77) with camera fields unchanged; exact per-leg velocity/turn
arithmetic is not claimed. The before-command and arrival frames differ in tint and in
apparent actor screen positions and were used only as a human gate -- no pixel-level or
camera-projection claim is made; memory-level fields remain authoritative. The observation
harness stays under the git-ignored runs/ tree and depends on the retained
movement759/iteration671 runner chain.

Accounting: RE-C026 r1, N=4, 3/4 starts consumed (Iteration1006 started durably before
work). Exactly one report. No pending review: the result was achieved in-plan and one start
remains for the integration milestone; the abandoned fixed staging cell (73,71) stays
abandoned.

Next single step (STATE Current NEXT): integrate only the established route/segment subset
through the existing GroundMovement/NativeRouteWorld interfaces and admit the captured
scenario with an explicit label, then exercise the actual viewer at scales 1 and 2 with
post-route command continuity and the deliberate ablation, unknown/blocked directions
fail-closed; no hardcoded waypoint list, no target exception, no new actor/world model.
See evidence/product-iteration-1006.json and runs/iteration1006-nonsouthwest-arrival/.
<!-- /re-report -->
