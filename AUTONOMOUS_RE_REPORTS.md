<!-- re-reports {"cycle_id":"RE-C319","revision":1,"review_baseline":2192,"N":3} -->

# Active autonomous RE iteration reports

RE-C319 r1/G5/N3 — Calculated Journey save/resume after Kotar before first exit.
Baseline and review baseline 2192; first start 2193, review by 2195 before 2196.
C318 r1 and its completed start/report (late begin disclosed) are preserved verbatim in `reviews/archive/RE-C318/`.

<!-- re-start {"iteration": 2193, "iteration_id": "Iteration2193", "cycle_id": "RE-C319", "started_utc": "2026-11-20T11:27:39.820673+00:00"} -->

<!-- re-report {"iteration": 2193, "iteration_id": "Iteration2193", "cycle_id": "RE-C319", "outcome": "completed", "body_sha256": "ac3bf8905cef3fa2a4c288738d32d863ac7f0bb2b89e69832c542d0408fbe583"} -->
# Iteration2193 — Save after Kotar, resume, and take the first exit

The shared calculated panel now dispatches the schema15 farewell walk profile: **Save journey** uses `walk_save_position` for earned `l1_3` target284,68; **Load journey** and panel startup use `walk_load_position`; and the graphical `--resume-checkpoint` gate plus resume-detection include `FAREWELL_WALK_PROFILE`. Existing profiles, open-page refusal and C318 moving-load behavior are unchanged.

Before the repair, saving the earned moved `l1_3` position3342,643 fell through to the `l1_2` writer and refused without a file (`c319-prefix.json` SHA `9a6515f3…`). After the repair it wrote a 2183-byte schema15 farewell document at3342,643 (SHA `77c0223a…`). After Restart to3354,643/unearned, a real photo-constructor refusal during Load left the receiver, frame and file unchanged; the same-path retry restored the saved XY and earned owner/diary/bracelet. A fresh `input_play.main --play l1_3 --resume-checkpoint <same file>` flow opened the normal panel at saved3342,643 with owner, diary root482 and bracelet1019×1; the actual packaged Take reached `L1_2_e_L1_3`, and the real Priest marker played5224→568 with progress and a single bracelet before and after.

Artifacts `c319-save-load.json` SHA `e4b49b5c…` and `c319-graphical-resume.json` SHA `e82d29d5…`; runs13.3 s/25.6 s. PORT_ONLY; generated gated Tk events. Optimization UNMEASURED.
<!-- /re-report -->
