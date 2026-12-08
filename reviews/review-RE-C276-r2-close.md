# RE-C276 r2 final review — PARTIAL at 2099

Two COMPLETED starts/reports, 2098–2099; final interval 1/3, cycle 2/10. Close PARTIAL, not COMPLETED: the original acceptance and r2 producer requirements include atomic initial publication and actual scene binding, which remain unimplemented. No failed/interrupted starts. R1 remains an in-cycle revision, not a separate closed cycle.

## Behavior and evidence

1. Incremental PORT_ONLY ground movement is substantially supported. Retained stages and PNGs show MOVING at 3342/index1 and 3330/index2 on goal3306, and a separate route reaches its checked endpoint. The source-ground mapping and step events are retained. The r1 report's goal3318 and its claimed old-route active Stop/retarget were corrected by r1 review; do not rewrite that report.
2. Stop at actual3330/index2 and an independently retargeted old MOVING route from3318 are supported by the retained stages and test assertions, with beyond-due checks. Outside, blocked and ambiguous retarget and conflicting actions are exercised in the held run; not every full immediate receiver pair is retained. No native timing claim.
3. Held earned Kotar, exits, priest/guardian, actual Inventory/Journal, motion Restart and fresh offered play are reported in the run; close has a surviving-loop wait. Actual empty choice-frame and marker-collection identities are retained. This does not promote C275's earlier PARTIAL verdict.
4. Later walk_run and one-shot compose failures restore last presented3354/index1 and permit identical destination retry. The injected compose fault is before marker/selector publication, not a later partial-commit fault. The test checks index/XY/status and retry, not a full immediate presentation receiver equality after the compose fault. Product recovery's second prepare may itself fail and is suppressed; no general persistent-failure recovery is demonstrated.

## Material remaining product gaps

`replay/input_play.py:6026–6044` installs the MOVING token and ground goal, calls `prepare_journey_panel`, then schedules the callback; an initial preparation exception can leave MOVING with no owned callback and a published goal. This is source-inspected, not a runtime-observed failure. `journey_motion_tick` binds level and Player but not actual `walk_scene` identity (`:5938`), contrary to r2's explicit requirement. `prepare_journey_panel` publishes markers and refreshes selectors before photo/choices completion (`:5281–5328`), and the tick's best-effort reprepare is not atomic if that recovery also fails. Thus original4 and r2 coherent-publication requirement are incomplete despite the useful one-shot recovery. The run does not establish these faults happened in ordinary play.

## Successor and constraints

C277 is a distinct playable behavior: cancellable incremental approach to a selected current-scene actor followed by the actual offered dialogue. Current `journey_go_actor_choice` synchronously calls `session.walk_go` then `walk_open` (`:5752–5825`); use the existing actor planner/nearest/open and shared Player rather than inventing a new path authority. The C276 publication/scene-binding defects must be repaired if that shared scheduler is reused, as implementation prerequisites, not relabelled as C276 acceptance or a proof-only successor. If no valid actor approach is supported, retain the bounded refusal; no geometry/admission exception. Native navigation/occupancy/landing/timing/animation/physical input and source-exit approach remain unknown; project_complete:false.

Parent's changed scenario 71.353s and affected C273/C271/C272 74.048s are test durations, not tick/paint performance; optimization UNMEASURED. Reviewer read source, test and evidence, checked stage SHA d85b480e86ed2144762d12b0e41429491034a177dfe0cc626689c40f5b4d1ba5, inspected both intermediate images and stage events; no runtime/tests/builds/agents. No user prerequisite; UA-C023-ATTACH optional/deferred, UA-OMO-VERSION fulfilled.

Parent verifies bridge execution and transition, aligns factual STATE, activates, then dispatches one C276 reporter with fresh parent-clock recorded_utc. Preserve both original report bodies and r1 archives. Keep only one NEXT, C277 r1/G2/N4 baseline/review_baseline2099, next2100/review by2103 before2104; no retrospective promotion. STOP/mode/owner/roles unchanged.
