<!-- re-reports {"cycle_id":"RE-C316","revision":1,"review_baseline":2185,"N":3} -->

# Active autonomous RE iteration reports

RE-C316 r1/G2/N3 — Calculated Journey ground-retarget initial timer recovery.
Baseline and review baseline 2185; first start 2186, review by 2188 before 2189.
C315 final r1 and the 2185 start/report are preserved in `reviews/archive/RE-C315/`.

<!-- re-start {"iteration": 2186, "iteration_id": "Iteration2186", "cycle_id": "RE-C316", "started_utc": "2026-11-20T08:58:07.365904+00:00"} -->

<!-- re-report {"iteration": 2186, "iteration_id": "Iteration2186", "cycle_id": "RE-C316", "outcome": "completed", "body_sha256": "fc1d29a46f971ace813f261eee4093a11c9a30a3a646995b3b64ac0c6b15abb7"} -->
# Iteration2186 — Refused ground retarget keeps A's marker and live timer

When an initial ground-retarget timer registration refuses, `journey_publish_motion` now restores both `ground_goal` slots to the pre-publication A goal, restores the A motion token, and repaints the retained A frame. No candidate timer exists; actor/exit scheduling, C309 re-arm, zero-step and travel semantics are untouched.

The matched old build showed the split: A was MOVING at index1 with live `after#2`, but after B's initial registration refusal the goal was B cell319,64 and the frame painted B (yellow13) while A's patch was gone (yellow0) — `c316-prefix.json` SHA `acba1139…`. After the repair the same synchronous B click retained A's token/after#2, A goal and frame (A yellow13 at x778,y123; B yellow0), with no callback escape. A then advanced on its own schedule to index2, making the former `after#2` unpending. Retrying the identical B click from A's presented `3870,583` retired A (its then-live `after#3` unpending), started B from that position and advanced it once to `3834,583` cell319,64; the final frame showed only B's marker (yellow13, A yellow0). The ordinary Priest marker then opened5224 and offered568 closed with checked owner/overrides/ordered requests/diary/rows and bracelet1019/1 preserved.

Artifact `c316-retarget.json` SHA `6730aa2e…`; fixed run OK attempt1 wall39.8 s, prefix run 12–14 s. PORT_ONLY; generated gated Tk events with the fault click delivered `when=now`. Optimization UNMEASURED.
<!-- /re-report -->
