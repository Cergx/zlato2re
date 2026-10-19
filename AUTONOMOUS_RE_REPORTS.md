<!-- re-reports {"cycle_id":"RE-C027","revision":2,"review_baseline":1008,"N":3} -->

# Active autonomous RE iteration reports

RE-C027 r1, G6, baseline/review baseline1008, N=3; **0/3 starts consumed**.
Target: resource-backed idle/walk/facing presentation driven by the actual RL_5
controlled mover through the real viewer at scales1/2. Visual admission and
unproven mapping/phase/clock choices remain explicitly PORT_ONLY. No C027
implementation, natural actor identity or native-animation parity is claimed.

RE-C026 genuinely completed1004–1008, final r2, **5/5 starts**. Canonical
outcomes:1004 research-only,1005 interrupted,1006 partial,1007 completed,
1008 completed; no unfinished iteration. Its final r2 plan and full reports
were archived byte-for-byte and verified before this reset:
`reviews/archive/RE-C026/task-plan-r2.md`, `iteration-reports.md`, `closure.json`.
Review: `reviews/review-RE-C026.md`. R1 supersession remains historical, not a
separate cycle close. Stale archived0/4/pre1008 4/5 prose and all failed/stopped
attempts are retained and qualified by the closure/review.

Actual delivered C026 behavior: admitted native-backed NE indirect route and
settled arrival through the calculated mover/viewer, composed with a supported
north extension that moves PORT_ONLY follow; subsequent moved-camera command
arrives world-correctly at scales1/2, with wrong-target/restore ablation.
One captured scene/frame/fixed occupancy and proxy art/HUD remain; no native
camera/animation parity, natural admission or new world domain.

Transition: `reviews/transitions/RE-C026.json`. Default must independently verify,
align STATE high-water1008 and sole NEXT, activate, then dispatch one closed-C026
results reporter. No reporter completion or C027 start is claimed here.
Pending/ack status belongs to default. No new RE in the transition invocation.

Append canonical start/report markers below through `tools/re_workflow.py`.

## Review qualification after Iteration1009

`reviews/review-RE-C027-r1.md` keeps RE-C027 open at revision2, same N3 and
baseline/review1008, **1/3 starts consumed (1009), two remain**. The canonical
iteration report below is preserved verbatim; its claim of cycle achievement
is not accepted. Production resource-backed integration and five composition
checks per scale are supported. Neither run enables follow or changes camera;
scale1 restored samples contain one walking frame then idle; turn-in-place,
stationary multi-frame display, automatic repaint and matched-input active/
inactive movement acceptance remain incomplete. Original header prose above
describes the pre1009 activation, not current accounting or implementation.
No cycle close, report reset, successor, reporter or new RE start here.


<!-- re-start {"iteration": 1009, "iteration_id": "Iteration1009", "cycle_id": "RE-C027", "started_utc": "2026-10-19T10:39:56.559269+00:00"} -->

<!-- re-report {"iteration": 1009, "iteration_id": "Iteration1009", "cycle_id": "RE-C027", "outcome": "completed", "body_sha256": "285d032d5fb2b24c385a403e822ed2fd5ce52df475ad76c1558c137dfacd36a8"} -->
Iteration1009 — RE-C027 r1, start 1/3: the cycle outcome is ACHIEVED (review pending).

Intended outcome: replace the RL_5 controlled entity's static hero-generator cutout
with resource-backed locomotion presentation driven by its actual calculated movement
phase and facing, and exercise the actual intended consumer at scales 1 and 2 -
a real ground command must visibly select walking frames/facing, arrival must return
to idle, and a changed-direction command must update presentation while movement and
follow/current-camera input stay unchanged.

What was done. `replay/entity_presentation.py` is a new PORT_ONLY producer over the one
admitted packaged family `persons\l0.p1035_siger` (`animation\tb_stay.csx`, 5 rows x 12
columns; `animation\tb_go.csx`, 9 rows x 12 columns; plus the `.pad` action records),
decoded through the existing sheet decoder and `pad_record` geometry - no second decoder.
`replay/input_play.py` drives it from the existing `movement_tick` -> `compose_world_view`
-> HUD/status path: the direction row follows the mover's reported heading, the walking
sheet is selected while moving, arrival returns to idle, and frames advance from the
mover's own processed clock. The visuals only observe; nothing writes back, and no
routing, occupancy, camera, tick or click-resolution code changed. RL_5 no longer uses
the character-generator bitmap (that proxy remains in the other modes). Absent or invalid
admitted inputs raise at viewer start instead of substituting unrelated art.

Evidence. Two fresh real-Tk RL_5 sessions (scale 1 and scale 2) with the retained
`iteration1006-northeast-detour-command` snapshot: 18 events each, clean_exit true,
0 errors. Scale 1 / scale 2 phases: idle `tb_stay` row0 col4 cell4 / row0 col1 cell1;
mid-walk `tb_go` row7 col1 cell85 world (899,701) / row8 col2 cell98 world (892,709);
arrival idle `tb_stay row3 col0 cell36` world (915,697); changed-direction north
`tb_go row0 col1 cell1` / `row0 col2 cell2` world (917,662) / (916,667) - a different
direction row while still walking; north-arrival idle `tb_stay row0 col0 cell0` world
(918,617). The retained native route `[[74,78],[75,77],[76,77],[76,77]]` and the native
arrival floats are unchanged. At every one of the five phases at both scales the
displayed entity was compared pixel-exactly against an independent reconstruction from
production state (`exact=True`, 825..4436 matched pixels, marker colours and HUD band
excluded). The observing ablation froze the producer: the frame fed to the display stayed
ONE frame while the controller walked (moving samples 5 / 4, world 918,617 -> 942,616) and
the acceptance FAILED; restoring it animated the entity (2 / 3 distinct frames) and the
acceptance PASSED. Composition cost was measured only (17.236/18.484 ms with vs
17.395/19.900 ms without; `cached_frame_crop_ms` 0.0 at reporting resolution; one-time
admission 50.7/52.7 ms) - no speedup is claimed.

Gates. `tests/test_entity_presentation.py` 10/10 with its floor (10) registered in
`tests/run_all.py`; suite 373 tests with only the pre-existing, unrelated
`tests/test_cscript_dialogue_subset.py` NameError; `tools/validate_evidence.py` 1347
evidence files, 0 failures.

Honest limits. All of this is PORT_ONLY presentation: row-major direction rows, PAD
`duration_ms` as the pace (per-frame vs whole-animation reading UNVERIFIED), a feet
anchor, and an admitted - not recovered native - association between the family and the
selected mover. Two acceptance mechanisms were falsified and are recorded rather than
removed: the entity is alpha-composited, so a semi-transparent pixel legitimately blends
with the terrain (whole-frame pixel signatures and "packaged colors only" are invalid
tests), and the Tk viewer repaints only on change, so a raw widget read is stale unless
the viewer's own refresh runs first (`EntityPresentation.frame()` also requires
`update()` first). One observed hazard remains open and was NOT fixed: a southward
*indirect* replan command trips a bare assertion in `ground_movement`'s segment selection
that escapes `advance()` and silently stops the Tk tick
(`runs/iteration1009-presentation/observed-mover-assertion.txt`); this iteration used
corroborated direct rays only.

Accounting and next. This is the first of N=3 unique substantive starts, and the plan
triggers review at achieved outcome, so review is now pending: one fresh `re-strategist`
(Sol) must review this achieved outcome and be verified before any further substantive
RE start. Do not begin another iteration, do not exceed N=3, do not reset accounting, and
do not create a cycle for a remaining animation edge. Only if that review genuinely
closes/archives RE-C027 and activates a successor plan is the `re-results-reporter` (Luna)
invoked once on the archived closed cycle. Evidence:
`evidence/product-iteration-1009.json`; harness `runs/iteration1009-presentation/viewer_verify.py`;
outputs `runs/iteration1009-presentation/viewer-scale{1,2}/`.
<!-- /re-report -->
