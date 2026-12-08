<!-- re-reports {"cycle_id":"RE-C313","revision":1,"review_baseline":2181,"N":3} -->

# Active autonomous RE iteration reports

RE-C313 r1/G2/N3 — Calculated Journey left-click live-row refusal recovery;
cycle/review baseline 2181, first start 2182, review by 2184 before 2185.
C312 start/report preserved under `reviews/archive/RE-C312/`.

<!-- re-start {"iteration": 2182, "iteration_id": "Iteration2182", "cycle_id": "RE-C313", "started_utc": "2026-11-20T06:36:42.537269+00:00"} -->

<!-- re-report {"iteration": 2182, "iteration_id": "Iteration2182", "cycle_id": "RE-C313", "outcome": "completed", "body_sha256": "43e5b99a0a69542cad376499c216cda98453f266ab171364c1002e2e32c58782"} -->
# Iteration2182 — Left-click marker survives an initial live-row refusal

`journey_marker_click` now catches the first `speaker_rows()`/`exit_rows()` read reached directly from its image-hit branch. It reports a named refusal stating that the current map and selection are unchanged, before publishing any choice, approach, motion or redraw. Planner/arrival reads, stale/ambiguous marker checks and right-click select-only behavior are untouched.

The old actor path let the injected speaker-row `OSError` escape as a Tk callback error while leaving the prior status (`c313-prefix.json` SHA `1da8657f…`). After the repair the same priest hit refused visibly with no callback error and retained the frame, 28 hit rows, actor selection/backing choice, level `l1_2`, XY, view/motion and checked progress; the same click then reached page5224 and offered568 closed with progress preserved. On the same held panel an initial exit-row refusal on the rendered `tg_exit_L1_1.scr` marker likewise retained frame/hits/exit selection/backing choice and progress; the identical click advanced positively and made exactly one handoff to `l1_1`, where guardian2237/2238 closed with `CryindgGuard_povtor=3.0`, bracelet1019/1 and diary482.

Artifact `c313-marker-recovery.json` SHA `749e3cd5…`; run OK47.499s. PORT_ONLY; generated gated Tk events, one route/fixture. Optimization UNMEASURED.
<!-- /re-report -->
