<!-- re-reports {"cycle_id":"RE-C350","revision":1,"review_baseline":2235,"N":3} -->

# Active autonomous RE iteration reports

RE-C350 r1/G5/N3 — Load or resume the earned schema23 cave visit in calculated Tk Journey, then play the cave/road return and Commander continuation.
Cycle and review baseline 2235; next 2236; review by 2238, before 2239.
Closed C349 reports: `reviews/archive/RE-C349/iteration-reports.md`.

<!-- re-start {"iteration": 2236, "iteration_id": "Iteration2236", "cycle_id": "RE-C350", "started_utc": "2026-11-21T15:20:43.700878+00:00"} -->

<!-- re-report {"iteration": 2236, "iteration_id": "Iteration2236", "cycle_id": "RE-C350", "outcome": "completed", "body_sha256": "b58d9cab8cf416ecfa12cf45dc575ddd8cae72c53d3a75367ee063a915052753"} -->
## RE-C350 r1 / Iteration 2236 — COMPLETED (PORT_ONLY)

### Product change

- `replay/input_play.py` now routes `PALACE_CAVE_WALK_PROFILE` through production argv/resume detection, the calculated Journey launcher, an `l21_2` panel context, and held `Load` to `walk_load_palace_cave_position`.
- Added a gated real-Tk acceptance test using `--play l1_3 --resume-checkpoint` and the actual Journey controls.

### Observed graphical acceptance

- Production argv resumed the earned schema23 document at cave XY `3906,2914`; the panel showed the cave map, `EXIT L10_5`, walker and exact `L06=41`/Colonel2/P5511 plus ordered StageEnable/StageComplete, owner `532×1+812×995`, P543 `MON_1_0_1=5`.
- Moving to `3906,2926`, malformed entry and reordered-request Load attempts refused without replacing the live panel; the unchanged valid file then loaded back to `3906,2914`.
- Real exit controls took `tg_exit_L10_5.scr` then `tg_exit_L10_1.scr`; the panel selected `L10.P540_Turbernian_Commander`, reached page `7649` offered `7650/7651`, and chose `7651`. Final `L12=1`, `L13=1`, `L06=41`; P251 requests, owner and P543 ledger retained; no duplicate request/payment.
- Window-targeted captures show the actual cave, restored, Commander-offer and closed panels. Foreground was activated only under the idle/STOP gate and restored.

### Verification

- C350 real-Tk test: OK 18.519s.
- Existing C334 real-Tk round trip: OK 11.872s.
- `TestJourneyLaunchRefusal`: 19 tests OK 318.392s (10 skipped, Tk env).
- Viewer consumer/walk/dialogue: 18 tests OK 20.643s (6 skipped).
- C349 schema23 CLI checkpoint: OK 15.130s.
- Evidence validator: 0 failures.

### Limits

`PORT_ONLY`. No native/graphical parity, second phase, generalized checkpoint/area admission, Vega/Konal, item exchange, amulet or installed quest/journal. Optimization UNMEASURED.

### Artifacts

- `runs/iteration2236-c350/c350-tk.json` sha256 `b1ebf211d53cf0e11917f803e881e678a5f3a9eed56ac6271c1459ea8ad62a01`
- `runs/iteration2236-c350/01-cave-resumed.png` sha256 `6ac46f5789500f64549550b58ce31cf78519bc5760c54a335eab38490db048be`
- `runs/iteration2236-c350/02-valid-restored.png` sha256 `0655c26dd3e3e64b36d301f6616e8b42fc0c7965547dfd42cebe064cd2317a9e`
- `runs/iteration2236-c350/03-commander-offer.png` sha256 `7568563e195edeb8126493671c274aea5133085bd14ee8b5791df787aff47356`
- `runs/iteration2236-c350/04-commander-close.png` sha256 `fa2da155f9192c9f4b28949f2852863fd191f6f3faf0a24059d6e46668fac785`
<!-- /re-report -->
