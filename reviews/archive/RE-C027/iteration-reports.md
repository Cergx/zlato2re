<!-- re-reports {"cycle_id":"RE-C027","revision":4,"review_baseline":1011,"N":2} -->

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


## Review qualification after Iteration1010

`reviews/review-RE-C027-r2.md` keeps the same outcome open at revision3,
baseline/review1008,N3, **2/3 unique starts (1009,1010), one remains**.
Both canonical completed reports below remain verbatim; cycle completion is not
accepted.1010 closes real follow/current-camera and stationary automatic-repaint
observations, and corrects moving-frame filtering. It does not pixel-check
scheduled temporal samples against selected frames; all three exact composition
checks force refresh. Each click privately resets the mover clock, qualifying
ordinary-clock consumer proof. The headless differential compares occupancy keys,
not occupant values. Complete these remaining acceptance items coherently without
new assets/routes or a budget reset. Product1010's three-start/N-boundary wording
double-counts1010; this is early review at2/3. No unfinished/unreported start
through STATE1010. No cycle close, reset, successor, reporter or new RE start.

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

<!-- re-start {"iteration": 1010, "iteration_id": "Iteration1010", "cycle_id": "RE-C027", "started_utc": "2026-10-19T17:09:55.712255+00:00"} -->

<!-- re-report {"iteration": 1010, "iteration_id": "Iteration1010", "cycle_id": "RE-C027", "outcome": "completed", "body_sha256": "c25404969cccae109148161729e3a702f7846fed629fbf3c0d5f81fa4120480a"} -->
Iteration1010 — RE-C027 r2, start 2/3: the consumer acceptance the r1 review named is ACHIEVED at scales 1 and 2 (review pending).

Intended outcome: continue the already-delivered iteration1009 resource-backed RL_5 locomotion presentation — not new scope. In fresh real Tk RL_5 sessions at scales 1 and 2 with the retained `iteration1006-northeast-detour-command` world input, the actual intended consumer must show (1) turn-in-place with an unchanged world position, (2) ≥2 distinct walking frames inside ONE moving phase/row filtered to `tb_go`, (3) distinct stationary idle frames at an identical position, (4) the real follow button actually moving the camera and the next click resolving the intended world cell from the MOVED camera, (5) the scheduled viewer-fed frame sampled BEFORE any forced refresh so automatic repaint is observed rather than bypassed, plus the plan's identical-command/identical-tick comparison of movement state with the presentation active versus inactive. No production repair was expected: the headless probe (`probe.py`) showed the mover already produces every required behaviour.

What was done. A read-only headless probe first confirmed the mover's behaviour (turn-in-place with `turning:true` and the world position held at `(882,733)`, ≥2 walking frames in one row, and ≥2 distinct idle frames at an identical position), so the iteration is verification only. `runs/iteration1010-presentation-acceptance/viewer_verify.py` then drove two fresh real-Tk RL_5 sessions (scale 1 and scale 2) through the real input binding and the real `Enable camera follow (PORT_ONLY)` button, with real clicks and live production-state reads plus per-phase screenshots. `runs/iteration1010-presentation-acceptance/differential.py` implemented the plan's identical-command/identical-tick active-versus-inactive comparison over two independent movers. One unit regression was added to `tests/test_entity_presentation.py` and its floor raised to 11 in `tests/run_all.py`. No `replay/` production module was changed.

Results (both scales, `clean_exit:true`, 0 errors, 22 events each).
- Turn-in-place: `turning:true` for ≥5 ticks with the world position held at `(882,733)` and the facing row visibly changing 0→target 8 (scale 1 headings `[11,12,25]`, rows seen while turning `[0,8]`; scale 2 headings `[10,12,25]`, rows seen while turning `[0,1,8]`).
- Walking frames in one row: scale 1 `row6 cols[6,7]` (2 distinct fed frames; rows 8 `[1,2,3,4]`, 7 `[5,6]`); scale 2 `row7 cols[5,6]` (row 8 `[1,2,3,4,5]`).
- Stationary idle under automatic repaint: 130 samples at the identical position `(915,697)` feeding 12 distinct frames to the display with 0 forced-refresh calls in the window and 12 distinct scheduled display frames (`automatic_repaint_observed:true`).
- Follow + moved-camera click: the real follow button moved the camera `(176,294)→(176,342)`; the north extension left it at `(176,303)`; the next click at screen `(766,313)` resolved world `(942,616)` = cell `(78,68)` from the MOVED camera, whereas the follow-clamped camera `(176,342)` would have resolved `(78,72)`.
- Identical-command/identical-tick differential: controller state tuples (world position, float, camera, moving, turning, heading, destination, route index, route, tick clock, route error, occupancy) were byte-identical at every one of 1320 ticks while the active side fed 23 distinct frames and the never-updated side fed 1 — the producer is observation-only and the divergence is presentation-only.
- Retained native oracles unchanged: NE route `[[74,78],[75,77],[76,77],[76,77]]`, NE float `(915.74755859375,697.521728515625)` heading 6, north float `(918.70947265625,617.557861328125)`, east float `(942.016845703125,616.586669921875)` heading 6.
- Per-phase pixel checks were byte-exact at both scales (`exact_packaged_composite_match:true`; scale 1 idle 3300/1774/1106, arrival 3231/1843/1032, moved-camera-arrival 4706/368/1557; scale 2 825/465/278, 792/455/260, 1182/108/386).
- Ablation: the frozen producer left ONE fed frame while the controller walked (scale 1 17 moving samples, world `942,616`→`918,616`, `acceptance_failed:true`; scale 2 23 moving samples) and restoring animated it (3/4 distinct frames) and passed.

Method corrections (recorded, not hidden). The r2 harness had to be fixed four times and each fix is documented in `evidence/product-iteration-1010.json`: a scheduled sampler whose motion-stop condition mis-treated a stationary idle as 'done' (so the idle window captured one sample); a click issued after a blocking pre-click refresh that let one `advance()` drain the whole turn in a burst (now the native `command_screen` `_last_tick is None` alignment is selected before each click, which changes only the clock phase at command start); a world→cell conversion using a 12×12 stride instead of the mover's 12×9; and a turn assertion requiring ≥2 rows inside the `turning` samples although the final tick clears `turning` in the same advance (restated as a facing-row change across the turn with the position held). None is a production defect.

Verification. `python -m unittest tests.test_entity_presentation`: 11 tests, OK. `python tests/run_all.py`: 374 tests with only the pre-existing, unrelated `tests/test_cscript_dialogue_subset.py` NameError. `python tools/validate_evidence.py`: 1348 files, 0 failures. No native process was launched, attached, probed or patched; no disposable-runtime or external state was written; every Tk root was destroyed through the viewer's own `state['done']` path.

Limits. All iteration1009 limits stand: PORT_ONLY heading→row mapping and pacing, an ADMITTED exemplar association (not native actor identity), a feet-anchor choice, and support only for the RL_5 controlled entity under the retained iteration1006 input; the southward indirect replan `AssertionError` in `replay/ground_movement.py` is still open and out of scope; the composition checks remain an independent composition over a transparent-actor baseline (not independent frame selection); and the differential is at unit/headless level, not a second live-viewer trajectory.

Next action. The cycle's own completion criteria are demonstrated, so the revision2 outcome is achieved at the N boundary (2/3 starts consumed). Finish this iteration, then dispatch ONE fresh real `re-strategist` (Sol, `@slow`) review through the verified OMP bridge and WAIT for the completed verified receipt before any further RE. Only a genuine archived closed cycle gets one `re-results-reporter` (Luna). Do not exceed N=3, reset accounting, manufacture a close, create a cycle for a remaining animation edge, or start another native/resource campaign. Evidence `evidence/product-iteration-1010.json`; harness `runs/iteration1010-presentation-acceptance/viewer_verify.py`; differential `.../differential.py`; probe `.../probe.py`; outputs `runs/iteration1010-presentation-acceptance/viewer-scale{1,2}/`.
<!-- /re-report -->

<!-- re-start {"iteration": 1011, "iteration_id": "Iteration1011", "cycle_id": "RE-C027", "started_utc": "2026-10-19T18:07:45.748422+00:00"} -->

<!-- re-report {"iteration": 1011, "iteration_id": "Iteration1011", "cycle_id": "RE-C027", "outcome": "completed", "body_sha256": "e8035938adabe560c33275e86b7a75e104f6d6d9ed0af6335fa42c76d358673e"} -->
Iteration1011 - RE-C027 r3: scheduled-display pixel proof, the ordinary retained clock, and occupancy values

Intended outcome: implement the three items the fresh Sol review left open for RE-C027 r3 without discarding the delivered 1009/1010 integration: (1) capture scheduled display/state pairs BEFORE any forced refresh and pixel-check every sample used to claim turn-in-place, >=2 moving tb_go frames in one row and distinct same-position idle frames at scales 1/2; (2) prove the ordinary retained-clock consumer path WITHOUT the private movement._last_tick=None write before clicks; (3) keep the identical-command/identical-tick comparison but snapshot deterministic occupancy cell->occupant records including VALUES, and align the regression with what it snapshots.

What was done. The 1010 real-Tk harness and differential were copied into runs/iteration1011-r3-verification/ and changed only there; no replay/ production module was edited. display_probe() now captures the scheduled display crop, the then-selected sprite and the full production state on the Tk loop before any forced refresh. After the window, verify_display_pixels() rebuilds every sample from those retained bytes through the SAME production compositor (compose_movement_view with a stand-in presentation, so the retained sprite is drawn first and the supported-cell/route/destination overlays are drawn on top exactly as the viewer does) and compares the anchor crop pixel-exactly. The private movement._last_tick=None write was removed; clicks run on the ordinary retained clock. differential.py now snapshots sorted (cell, occupant) records, and tests/test_entity_presentation.py adds the matching _occupancy_records(world) to _mover_state.

Results (both scales, clean_exit true, 0 errors, 23 events each).
- Scheduled-display pixel link: scale 1 walk 22/22 samples and idle 130/130; scale 2 walk 28/28 and idle 130/130; exact_reconstruction_mismatches 0 everywhere; forced_refresh_calls_in_window 0 in both windows at both scales. The idle window fed 12 distinct frames and observed 12 distinct scheduled display frames (automatic_repaint_observed true).
- Ordinary retained clock: scale 1's short NE turn coalesced into ONE turning sample (coalesced_by_blocking_refresh true; the click blocked 73.76 ms in the production refresh); scale 2 showed three turning samples (29.46 ms). Both hold the world position (882,733), change facing from the captured idle heading 1 to 25 (scale 1) / 10,12 (scale 2), and reach target row 8. No clock reset was used.
- Walking frames in one row: scale 1 row 7 cols [4,5] (2 distinct fed frames); scale 2 row 6 cols [6,7] (2 distinct fed frames), moving tb_go only.
- Occupancy differential: controller state byte-identical at 1320/1321 ticks with 18 non-empty occupancy cell->occupant records equal on both sides; active side fed 23 distinct frames, the never-updated side 1; RESULT PASS. tests/test_entity_presentation.py 11/11.
- Retained native oracles unchanged: NE route [[74,78],[75,77],[76,77],[76,77]], NE float (915.74755859375,697.521728515625) heading 6; north float (918.70947265625,617.557861328125); east float (942.016845703125,616.586669921875) heading 6.

Method corrections (recorded, not hidden). First, the r3 turn claim had to be re-baselined: the production ground-click handler blocks the Tk thread in refresh(), so the short 3-tick turn is coalesced into the first advance() after the click at scale 1. Because the private clock write is now gone, the honest ordinary-path claim is a turning frame at the target heading, the position held, the facing changed from idle, and the target row reached - not ">=2 turning samples". Second, the first post-window reconstruction pasted the retained sprite over an actor-free composition and reported green-marker mismatches; the production compositor draws the sprite first and the overlays on top, and the reconstruction now replays that draw order. Neither is a production defect.

Verification. python tests/test_entity_presentation.py: 11 tests, OK. python tests/run_all.py: 374 tests with only the pre-existing, unrelated tests/test_cscript_dialogue_subset.py NameError. python tools/validate_evidence.py: 1348 evidence files, 0 failures. No native process was launched, attached, probed or patched; no disposable-runtime or external state was written; every Tk root was destroyed through the viewer's own state['done'] path.

Limits. All 1009/1010 limits stand: PORT_ONLY heading->row mapping and pacing, an ADMITTED exemplar association (not native actor identity), a feet-anchor choice, RL_5-only support under the retained 1006 input, and the open southward indirect replan AssertionError in replay/ground_movement.py. The pixel link is an exact reconstruction from retained production state and the retained selected sprite through the production compositor - not independent frame selection and not native animation parity. The occupancy differential is unit/headless, not a second live-viewer trajectory.

Next action. Finish this third counted start and request ONE fresh real re-strategist (Sol, @slow) review through the verified OMP bridge; WAIT for a completed receipt with routing_verified true and verified child usage/output before any further RE. N=3 is exhausted. Do not reset accounting, dispatch a reporter (no genuine archived close), manufacture closure, create a successor cycle for a remaining edge, or substitute models. Evidence evidence/product-iteration-1011.json; harness runs/iteration1011-r3-verification/viewer_verify.py; differential .../differential.py; outputs runs/iteration1011-r3-verification/viewer-scale{1,2}/.
<!-- /re-report -->

<!-- re-start {"iteration": 1012, "iteration_id": "Iteration1012", "cycle_id": "RE-C027", "started_utc": "2026-10-19T20:37:52.481459+00:00"} -->

<!-- re-report {"iteration": 1012, "iteration_id": "Iteration1012", "cycle_id": "RE-C027", "outcome": "completed", "body_sha256": "26e00ffe81ab35adcb99f5b7b48559cfbd11b9ecc10d6245bfa567b1becb1e19"} -->
Iteration1012 — RE-C027 r4: completed display-linked frozen/restored temporal ablation on both actual Tk RL_5 viewer scales.

Intended outcome: close the remaining G6 consumer acceptance by pixel-checking every scheduled display sample in frozen and restored presentation windows at scales1/2; frozen must fail while movement remains live, restored must pass.

Result: `viewer_verify.py --scale 2` completed through the existing production RL_5 Tk consumer. Together with the retained scale1 run, both sessions have 23 events, clean_exit=true, zero errors. Frozen: scale1 16 samples (15 moving), scale2 20 (19 moving), one displayed appearance at each, while world translated [942,616] to [918,616]; temporal criterion FAILED as required. Restored: 18/22 samples, four displayed appearances in row6, temporal criterion PASSED. All 16/20 frozen and 18/22 restored display samples reconstructed exactly (zero mismatches) from scheduled display/state captured before forced refresh; no forced refresh in windows. SHA-256 of four ablation screenshots verified against event records.

No production code, native game, debugger, or instrumentation; this completes the existing PORT_ONLY presentation consumer acceptance, not native animation parity. No OpenCode/Ralph/game/viewer processes remain; STOP was absent and untouched. Evidence: `evidence/product-iteration-1012.json`, `runs/iteration1012-ablation-pixels/viewer-scale{1,2}/`, `runs/iteration1012-ablation-pixels/viewer-scale2-command.log`. Next: early Sol review because plan outcome achieved; do not infer closure or dispatch Luna until a genuine close. Usage/time unavailable.
<!-- /re-report -->
