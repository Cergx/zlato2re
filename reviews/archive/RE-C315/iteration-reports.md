<!-- re-reports {"cycle_id":"RE-C315","revision":1,"review_baseline":2184,"N":3} -->

# Active autonomous RE iteration reports

RE-C315 r1/G4/N3 — Calculated Journey stopped ground goal lifetime at explicit Take.
Baseline and review baseline 2184; first start 2185, review by 2187 before 2188.
C314 final r2 and both iteration reports are preserved in `reviews/archive/RE-C314/`.

<!-- re-start {"iteration": 2185, "iteration_id": "Iteration2185", "cycle_id": "RE-C315", "started_utc": "2026-11-20T08:41:10.598694+00:00"} -->

<!-- re-report {"iteration": 2185, "iteration_id": "Iteration2185", "cycle_id": "RE-C315", "outcome": "completed", "body_sha256": "123aedd0177d5c8433668d0b532a917d051ea462a29b26fa2d1715849af6e018"} -->
# Iteration2185 — A refused Take keeps the stopped source ground goal

`journey_take_exit_choice` now snapshots the panel and window `ground_goal` before clearing them and restores both on any Take refusal, together with the existing session/selector restoration. The successful path still clears the source goal before destination preparation and remains unchanged.

Before the repair, a real stopped `l1_3` ground goal at cell277,71 (endpoint3330,643, yellow marker13 pixels) survived the destination-photo refusal only in the stale source frame; both backing goal projections were `None`, and a known source Step (3342→3354,643) plus ordinary refresh painted no marker (`c315-prefix.json` SHA `9daf0ae2…`). After the repair the same fault retained the stopped token with no pending timer, the exact goal/selection, source frame and earned progress; the Step redraw retained the same goal patch at image x666,y128 with yellow13, while its background hash changed with the movement. Retrying the same Take without reselection published one `l1_2` handoff with no source goal and the live Priest marker; offered5224→568 closed with checked owner/overrides/ordered requests/diary/rows and bracelet1019/1 carried from the earned state.

Artifact `c315-stopped-goal.json` SHA `7f27aec6…`; fixed UI attempt1 wall31.6 s, prefix15.5 s. PORT_ONLY; generated gated Tk events, one route/fixture; the source redraw used a direct Player Step plus the ordinary refresh hook. Optimization UNMEASURED.
<!-- /re-report -->
