<!-- re-reports {"cycle_id":"RE-C277","revision":1,"review_baseline":2099,"N":4,"latest_review":"reviews/review-RE-C276-r2-close.md"} -->

# Active autonomous RE iteration reports

RE-C277 r1/G2/N4 — incremental selected-actor approach and offered dialogue.
Baseline/review_baseline2099; next2100; review by2103 before2104.
No starts yet. Parent verifies the C276 review bridge and transition, aligns
STATE and activates; one verified C276 reporter must finish before C277 work.

C276 CLOSED PARTIAL finalr2: both COMPLETED2098–2099 starts and reports are
preserved verbatim in reviews/archive/RE-C276/. Incremental ground movement,
active Stop/retarget and one-shot later recovery work PORT_ONLY. Initial
publication/actual scene binding and general presentation consistency remain
incomplete; source-visible risks are not observed corruption. C275 unchanged.
See reviews/review-RE-C276-r2-close.md and reporter-inputs.json in the archive.
No native parity or whole-project completion; optimization UNMEASURED.

<!-- re-start {"iteration": 2100, "iteration_id": "Iteration2100", "cycle_id": "RE-C277", "started_utc": "2026-11-17T15:53:14.770288+00:00"} -->

<!-- re-report {"iteration": 2100, "iteration_id": "Iteration2100", "cycle_id": "RE-C277", "outcome": "completed", "body_sha256": "c1acf956eceb15595724819c0dd837e9d1d843c26dc806ab5b6616778f9d4603"} -->
# Iteration2100 — cancellable actor approach into offered dialogue

Actor markers and selected-actor Go now publish the shared motion token using the existing exact `walk_plan(person_id)` instead of synchronously calling `walk_go` and immediately opening. Publication records the plan, actual scene id and Player identity, schedules the owned callback before announcing MOVING, and on initial presentation failure restores the prior token/presentation with no MOVING route, no callback and unchanged XY. Actor approaches execute bounded chunks (at most six callbacks over the route) and validate the current nearest person and authored position at the final chunk before `walk_open`; a mismatch refuses without opening.

In the held journey the l1_2 priest approach showed actual positions3726,487 (index4) and3678,487 (index8). Stop retired it at3678; 1.4s beyond the due time produced no movement and no page. A ground click then retired that actor token (`STOPPED`, reason `retargeted`) and completed without opening it; a selected-actor Go then retired an active ground route from3678 and started the actor plan. The final approach opened the actual page5224 only after nearest identity validation, and its offered reply was consumed. The same held panel retained Kotar owner1019+812/diary482, both pointer exits, guardian2237/2238 with scalar3, Inventory/Journal and Restart/fresh offered12711; restart and close motion cancellation stayed STOPPED.

A one-shot initial `compose` failure was restored before raise: no MOVING token/callback was published, XY stayed unchanged for1.4s, and the unchanged click then started the route; the token's `scene_id` equals the actual `walk_scene`. Existing walk and presentation failure edges restored3354/index1 and retried to3342 exactly once.

Stages: `runs/c255-acq-20261117T154806Z-11984-127800/exit-marker-shots/stages.json` SHA256 `487346f844e8c89a11e59e03e506395ac5c998719580e119afc45e3fa57fa70c`; pixels01,01a,01a2,01b,02,02b,02c,02d,03–05. Changed held journey OK113.773s; affected C273/C271/C272 OK163.455s. PORT_ONLY chunked actor approach; native admission/timing/proximity/masks/landing/physical input parity unknown. Full suite not rerun. UNMEASURED.
<!-- /re-report -->
